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
        page.goto("https://" + "live.mystocks.co.ke/m/pricelist", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector("table tr", timeout=15000)

        for tr in page.query_selector_all("table tr"):
            cells = [td.inner_text().strip() for td in tr.query_selector_all("td")]
            if len(cells) >= 2:
                ticker = cells[0].upper()
                if re.match(r"^[A-Z0-9-]{2,8}$", ticker) and not ticker.startswith("^"):
                    try:
                        price = float(cells[1].replace(",", ""))
                        if price > 0:
                            extracted.append((ticker, price))
                    except ValueError:
                        continue
        browser.close()

    updated = 0
    sample = []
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
                json={
                    "company_id": cid,
                    "current_price": price,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            updated += 1
            sample.append(f"{ticker}: {price}")

    print(f"Successfully synced {updated} true NSE prices! Sample: {sample[:15]}")

if __name__ == "__main__":
    main()

