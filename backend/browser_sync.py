import os
import re
import sys
import httpx
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

SB_URL = os.environ["SUPABASE_URL"].rstrip("/")
SB_KEY = os.environ["SUPABASE_KEY"]
HEADERS = {
    "apikey": SB_KEY,
    "Authorization": f"Bearer {SB_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
    "User-Agent": "NSE-Stock-Ranker-Bot/1.0",
}

def main():
    rows = httpx.get(f"{SB_URL}/rest/v1/companies?select=id,ticker", headers=HEADERS).json()
    id_map = {r["ticker"].upper(): r["id"] for r in rows if isinstance(r, dict)}

    sources = [
        "https://" + "live.mystocks.co.ke/m/pricelist",
        "https://" + "https://africanfinancials.com",
    ]

    extracted = []
    with sync_playwright() as p:
        launch_args = {"headless": True}
        if sys.platform == "darwin":
            launch_args["channel"] = "chrome"

        browser = p.chromium.launch(**launch_args)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        # Block heavy images/fonts/ads so the HTML table loads in <2 seconds
        page.route("**/*.{png,jpg,jpeg,gif,webp,css,woff,woff2}", lambda route: route.abort())

        for url in sources:
            try:
                page.goto(url, wait_until="commit", timeout=45000)
                page.wait_for_selector("table tr", timeout=20000)
                for tr in page.query_selector_all("table tr"):
                    cells = [td.inner_text().strip() for td in tr.query_selector_all("td")]
                    if len(cells) >= 2:
                        # Check cell 0 (MyStocks) or cell 1 (African Financials) for ticker
                        for idx in (0, 1):
                            if idx < len(cells):
                                cand = cells[idx].upper()
                                if re.match(r"^[A-Z0-9-]{2,8}$", cand) and cand not in ("KES", "NSE", "N/A") and not cand.startswith("^"):
                                    for val in cells[idx + 1 :]:
                                        try:
                                            price = float(val.replace(",", "").replace("KES", "").strip())
                                            if price > 0:
                                                extracted.append((cand, price))
                                                break
                                        except ValueError:
                                            continue
                                    break
                if len(extracted) >= 15:
                    print(f"Loaded {len(extracted)} rows from {url}")
                    break
            except Exception as e:
                print(f"Source {url} failed: {e}")
        browser.close()

    updated = 0
    for ticker, price in extracted:
        if ticker not in id_map:
            res = httpx.post(
                f"{SB_URL}/rest/v1/companies",
                headers=HEADERS,
                json={"ticker": ticker, "name": f"{ticker} (NSE)", "sector": "General", "market": "NSE", "shares_outstanding": 0},
            )
            if res.status_code in (200, 201) and isinstance(res.json(), list):
                id_map[ticker] = res.json()[0]["id"]

        cid = id_map.get(ticker)
        if cid:
            httpx.post(
                f"{SB_URL}/rest/v1/daily_prices?on_conflict=company_id",
                headers={**HEADERS, "Prefer": "resolution=merge-duplicates,return=minimal"},
                json={"company_id": cid, "current_price": price, "updated_at": datetime.now(timezone.utc).isoformat()},
            )
            updated += 1

    print(f"Successfully synced {updated} true NSE prices!")
    if updated == 0:
        sys.exit(1)

if __name__ == "__main__":
    main()

