import os
import httpx
from typing import Optional
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from math_engine import calculate_stock_metrics

app = FastAPI(title="NSE Stock Ranker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def _get_supabase():
    url = os.getenv("SUPABASE_URL", "").rstrip("/")
    key = os.getenv("SUPABASE_KEY", "")
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
        "User-Agent": "NSE-Stock-Ranker-Backend/1.0",
    }
    return url, key, headers

@app.get("/api/rankings")
async def get_rankings(category: str = "overall", sector: str = "ALL"):
    supabase_url, supabase_key, headers = _get_supabase()
    if not supabase_url or not supabase_key:
        raise HTTPException(status_code=500, detail="Missing SUPABASE_URL or SUPABASE_KEY")

    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.get(
            f"{supabase_url}/rest/v1/companies?select=*,financials(*),daily_prices(*)",
            headers=headers,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=500, detail=resp.text)
        rows = resp.json()

    results = []
    for row in rows:
        prices = row.get("daily_prices")
        if not prices:
            continue
        fins = row.get("financials") or []
        latest_fin = sorted(fins, key=lambda x: x.get("updated_at") or "", reverse=True)[0] if fins else {
            "net_profit": 0, "shareholder_equity": 0, "total_debt": 0, "annual_dividend": 0, "period_label": "Pending"
        }
        latest_price = prices[0] if isinstance(prices, list) else prices
        stock_data = calculate_stock_metrics(row, latest_fin, latest_price)
        if sector != "ALL" and stock_data["sector"].lower() != sector.lower():
            continue
        results.append(stock_data)

    if category == "pe":
        results.sort(key=lambda x: x["pe_ratio"] if x["pe_ratio"] is not None else 9999)
    elif category == "pb":
        results.sort(key=lambda x: x["pb_ratio"] if x["pb_ratio"] is not None else 9999)
    elif category == "roe":
        results.sort(key=lambda x: x["roe"], reverse=True)
    elif category == "dividend":
        results.sort(key=lambda x: x["dividend_yield"], reverse=True)
    else:
        results.sort(key=lambda x: x["composite_score"], reverse=True)

    return {"category": category, "count": len(results), "stocks": results}
