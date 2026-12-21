import os, re, ssl, certifi, asyncio, httpx
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("SUPABASE_URL", "").rstrip("/")
KEY = os.getenv("SUPABASE_KEY", "")
HEADERS = {"apikey": KEY, "Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "Prefer": "return=representation"}
SSL_CTX = ssl.create_default_context(cafile=certifi.where())

# Sample batch of major NSE tickers across sectors (expandable via live scrape)
NSE_SEED = [
    ("ABSA", "Absa Bank Kenya", "Banking", 5431536000, 30.05, 20800000000, 82000000000, 1.75),
    ("SCBK", "Standard Chartered KE", "Banking", 377861629, 330.00, 19700000000, 68000000000, 29.00),
    ("NCBA", "NCBA Group", "Banking", 1647519532, 87.00, 21500000000, 96000000000, 4.75),
    ("SBIC", "Stanbic Holdings", "Banking", 395321638, 268.00, 13700000000, 71000000000, 15.35),
    ("IMH", "I&M Group", "Banking", 1653621476, 75.75, 15300000000, 91000000000, 2.55),
    ("DTK", "Diamond Trust Bank", "Banking", 279602220, 183.75, 8800000000, 84000000000, 6.00),
    ("KPLC", "Kenya Power", "Energy", 1951467045, 5.20, 30080000000, 87000000000, 0.70),
    ("TOTL", "TotalEnergies Kenya", "Energy", 175065000, 44.10, 3100000000, 32000000000, 1.92),
    ("BAT", "BAT Kenya", "Manufacturing", 100000000, 355.00, 4500000000, 16500000000, 50.00),
    ("CARB", "Carbacid Investments", "Manufacturing", 254851985, 21.50, 850000000, 4400000000, 1.70),
    ("JUB", "Jubilee Holdings", "Insurance", 72472950, 393.00, 4300000000, 52000000000, 14.30),
    ("BRIT", "Britam Holdings", "Insurance", 2523486816, 18.05, 3300000000, 26000000000, 0.00),
    ("CIC", "CIC Insurance", "Insurance", 2615578587, 4.48, 1500000000, 11000000000, 0.13),
    ("KNRE", "Kenya Re", "Insurance", 5599592540, 3.97, 4900000000, 47000000000, 0.15),
    ("CTUM", "Centum Investment", "Investment", 665441714, 17.00, 2600000000, 41000000000, 0.60),
    ("NMG", "Nation Media Group", "Commercial", 190295163, 13.90, 250000000, 7800000000, 0.00),
    ("KUKZ", "Kakuzi PLC", "Agricultural", 19599999, 433.25, 450000000, 5900000000, 24.00),
    ("SASN", "Sasini PLC", "Agricultural", 228055500, 22.00, 540000000, 14500000000, 1.00),
]

async def seed():
    transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0", verify=SSL_CTX)
    async with httpx.AsyncClient(timeout=20.0, transport=transport) as client:
        for ticker, name, sector, shares, price, profit, equity, div in NSE_SEED:
            r = await client.post(f"{URL}/rest/v1/companies", headers=HEADERS, json={
                "ticker": ticker, "name": name, "sector": sector, "market": "NSE", "shares_outstanding": shares
            })
            if r.status_code not in (200, 201):
                continue
            cid = r.json()[0]["id"]
            await client.post(f"{URL}/rest/v1/financials", headers=HEADERS, json={
                "company_id": cid, "period_label": "FY2025", "net_profit": profit,
                "shareholder_equity": equity, "annual_dividend": div
            })
            await client.post(f"{URL}/rest/v1/daily_prices", headers=HEADERS, json={
                "company_id": cid, "current_price": price, "previous_close": price
            })
            print(f"Seeded {ticker}")

asyncio.run(seed())
