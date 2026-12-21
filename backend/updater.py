import os
import ssl
import json
import base64
import certifi
import httpx
from datetime import datetime, timezone
from dotenv import load_dotenv
from nse_scraper import EXTERNAL_HEADERS, sync_nse_market_pricelist

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}

def _supabase_config():
    url = os.getenv("SUPABASE_URL", "").rstrip("/")
    key = os.getenv("SUPABASE_KEY", "")
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }
    return url, headers

def _client():
    return httpx.AsyncClient(
        timeout=25.0,
        headers={"User-Agent": "NSE-Stock-Ranker-Backend/1.0"},
        follow_redirects=True,
    )

async def fetch_global_stock_data(ticker: str) -> dict:
    host = "https://yahoo.com"
    path = f"/v10/finance/quoteSummary/{ticker}?modules=price,defaultKeyStatistics,financialData"
    async with _client() as client:
        resp = await client.get(host + path, headers=EXTERNAL_HEADERS)
        if resp.status_code != 200:
            raise ValueError(f"Could not find global ticker '{ticker}'")
        data = resp.json()["quoteSummary"]["result"][0]

    price_info = data.get("price", {})
    stats = data.get("defaultKeyStatistics", {})
    fin = data.get("financialData", {})

    current_price = price_info.get("regularMarketPrice", {}).get("raw", 0)
    prev_close = price_info.get("regularMarketPreviousClose", {}).get("raw", current_price)
    shares = stats.get("sharesOutstanding", {}).get("raw", 1)
    net_profit = stats.get("netIncomeToCommon", {}).get("raw", 0)
    book_value_ps = stats.get("bookValue", {}).get("raw", 0)
    equity = book_value_ps * shares if book_value_ps else 1

    return {
        "ticker": ticker.upper(),
        "name": price_info.get("shortName") or ticker.upper(),
        "sector": "Global Tech / Equity",
        "market": "GLOBAL",
        "shares_outstanding": int(shares),
        "current_price": float(current_price),
        "previous_close": float(prev_close),
        "net_profit": float(net_profit),
        "shareholder_equity": float(equity),
        "total_debt": float(fin.get("totalDebt", {}).get("raw", 0)),
        "annual_dividend": float(stats.get("lastDividendValue", {}).get("raw", 0)),
    }

async def sync_all_daily_prices():
    supabase_url, headers = _supabase_config()
    async with _client() as client:
        nse_count = await sync_nse_market_pricelist(client, supabase_url, headers)
        res = await client.get(f"{supabase_url}/rest/v1/companies?market=eq.GLOBAL&select=*", headers=headers)
        global_count = 0
        if res.status_code == 200 and isinstance(res.json(), list):
            for comp in res.json():
                try:
                    g = await fetch_global_stock_data(comp["ticker"])
                    await client.patch(
                        f"{supabase_url}/rest/v1/daily_prices?company_id=eq.{comp['id']}",
                        headers=headers,
                        json={
                            "current_price": g["current_price"],
                            "previous_close": g["previous_close"],
                            "updated_at": datetime.now(timezone.utc).isoformat(),
                        },
                    )
                    global_count += 1
                except Exception:
                    continue
    return {"nse_synced": nse_count, "global_synced": global_count}

async def extract_nse_pdf_financials(ticker: str, pdf_url: str) -> dict:
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    if not gemini_key:
        raise ValueError("GEMINI_API_KEY is missing in .env")

    async with _client() as client:
        pdf_resp = await client.get(pdf_url, headers=EXTERNAL_HEADERS)
        pdf_resp.raise_for_status()
        pdf_b64 = base64.b64encode(pdf_resp.content).decode("utf-8")

        prompt = (
            f"Extract financial results for {ticker} from this NSE report. "
            "Convert all numbers into exact full KES (multiply thousands by 1,000 or millions by 1,000,000). "
            "Return ONLY raw JSON with keys: period_label (e.g. 'HY2026' or 'FY2026'), is_half_year (boolean), "
            "net_profit (number), shareholder_equity (number), total_debt (number), annual_dividend (number)."
        )

        gemini_host = "https://googleapis.com"
        gemini_path = f"/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "application/pdf", "data": pdf_b64}}]}],
            "generationConfig": {"response_mime_type": "application/json"},
        }
        ai_resp = await client.post(gemini_host + gemini_path, json=payload)
        ai_resp.raise_for_status()
        return json.loads(ai_resp.json()["candidates"][0]["content"]["parts"][0]["text"])





