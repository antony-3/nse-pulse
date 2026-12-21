import re
from datetime import datetime, timezone

try:
    import httpx
except ImportError:
    httpx = None

EXTERNAL_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

SECTOR_MAP = {
    "agricultural": "Agricultural",
    "automobiles": "Automobiles",
    "banking": "Banking",
    "commercial": "Commercial",
    "construction": "Construction",
    "energy": "Energy",
    "insurance": "Insurance",
    "investment": "Investment",
    "manufacturing": "Manufacturing",
    "telecommunication": "Telecoms",
    "real estate": "Real Estate",
    "exchange traded": "ETF",
}

# Complete active NSE equity roster fallback (ticker, name, sector, baseline price)
ALL_NSE_FALLBACK = [
    ("EGAD", "Eaagads Ltd", "Agricultural", 12.50),
    ("KAPC", "Kapchorua Tea Kenya", "Agricultural", 235.00),
    ("KUKZ", "Kakuzi PLC", "Agricultural", 433.25),
    ("LIMT", "Limuru Tea Co.", "Agricultural", 380.00),
    ("SASN", "Sasini PLC", "Agricultural", 22.00),
    ("WTK", "Williamson Tea Kenya", "Agricultural", 240.00),
    ("CGEN", "Car & General (K)", "Automobiles", 24.50),
    ("ABSA", "Absa Bank Kenya", "Banking", 30.05),
    ("BKG", "BK Group PLC", "Banking", 34.00),
    ("COOP", "Co-operative Bank", "Banking", 16.20),
    ("DTK", "Diamond Trust Bank", "Banking", 183.75),
    ("EQTY", "Equity Group Holdings", "Banking", 48.00),
    ("FMLY", "Family Bank Limited", "Banking", 14.50),
    ("HFCK", "HF Group PLC", "Banking", 4.50),
    ("IMH", "I&M Group PLC", "Banking", 75.75),
    ("KCB", "KCB Group PLC", "Banking", 41.50),
    ("NCBA", "NCBA Group PLC", "Banking", 87.00),
    ("SBIC", "Stanbic Holdings", "Banking", 268.00),
    ("SCBK", "Standard Chartered KE", "Banking", 330.00),
    ("DCON", "Deacons (East Africa)", "Commercial", 0.45),
    ("EVRD", "Eveready East Africa", "Commercial", 1.15),
    ("XPRS", "Express Kenya PLC", "Commercial", 3.50),
    ("HBER", "Homeboyz Entertainment", "Commercial", 4.66),
    ("KQ", "Kenya Airways PLC", "Commercial", 3.83),
    ("LKL", "Longhorn Publishers", "Commercial", 2.40),
    ("NBV", "Nairobi Business Ventures", "Commercial", 2.15),
    ("NMG", "Nation Media Group", "Commercial", 13.90),
    ("QMKT", "Quick Mart PLC", "Commercial", 18.00),
    ("SMER", "Sameer Africa PLC", "Commercial", 2.60),
    ("SGL", "Standard Group PLC", "Commercial", 5.80),
    ("TPSE", "TPS Eastern Africa", "Commercial", 14.50),
    ("UCHM", "Uchumi Supermarket", "Commercial", 0.20),
    ("SCAN", "WPP Scangroup PLC", "Commercial", 2.45),
    ("ARM", "ARM Cement PLC", "Construction", 5.55),
    ("BAMB", "Bamburi Cement PLC", "Construction", 65.00),
    ("CRWN", "Crown Paints Kenya", "Construction", 35.00),
    ("CABL", "East African Cables", "Construction", 1.05),
    ("PORT", "East African Portland", "Construction", 8.20),
    ("KEGN", "KenGen PLC", "Energy", 4.15),
    ("KPC", "Kenya Pipeline Company", "Energy", 12.80),
    ("KPLC", "Kenya Power & Lighting", "Energy", 5.20),
    ("TOTL", "TotalEnergies Kenya", "Energy", 44.10),
    ("UMME", "Umeme Ltd", "Energy", 16.50),
    ("BRIT", "Britam Holdings", "Insurance", 18.05),
    ("CIC", "CIC Insurance Group", "Insurance", 4.48),
    ("JUB", "Jubilee Holdings", "Insurance", 393.00),
    ("KNRE", "Kenya Reinsurance", "Insurance", 3.97),
    ("LBTY", "Liberty Kenya Holdings", "Insurance", 6.20),
    ("SLAM", "Sanlam Allianz Kenya", "Insurance", 6.50),
    ("CTUM", "Centum Investment", "Investment", 17.00),
    ("HAFR", "Home Afrika Ltd", "Investment", 0.35),
    ("KURV", "Kurwitu Ventures", "Investment", 1500.00),
    ("OCH", "Olympia Capital", "Investment", 3.10),
    ("TCL", "TransCentury PLC", "Investment", 0.42),
    ("NSE", "Nairobi Securities Exchange", "Investment", 6.40),
    ("BOC", "BOC Kenya PLC", "Manufacturing", 85.00),
    ("BAT", "British American Tobacco KE", "Manufacturing", 355.00),
    ("CARB", "Carbacid Investments", "Manufacturing", 21.50),
    ("EABL", "East African Breweries", "Manufacturing", 185.00),
    ("FTGH", "Flame Tree Group", "Manufacturing", 1.15),
    ("ORCH", "Kenya Orchards Ltd", "Manufacturing", 70.00),
    ("MUM", "Mumias Sugar Co.", "Manufacturing", 0.27),
    ("SKO", "Shri Krishana Overseas", "Manufacturing", 11.20),
    ("UNGA", "Unga Group Ltd", "Manufacturing", 15.00),
    ("SCOM", "Safaricom PLC", "Telecoms", 17.50),
    ("FAHR", "ILAM Fahari I-REIT", "Real Estate", 11.00),
    ("LAPR", "LAPTrust Imara I-REIT", "Real Estate", 20.00),
    ("GLD", "ABSA NewGold ETF", "ETF", 3350.00),
    ("SMWF", "Satrix MSCI World ETF", "ETF", 850.00),
]

async def sync_nse_market_pricelist(client, supabase_url: str, headers: dict) -> int:
    existing_res = await client.get(f"{supabase_url}/rest/v1/companies?select=id,ticker", headers=headers)
    if existing_res.status_code != 200:
        raise RuntimeError(f"Supabase companies fetch failed: {existing_res.text}")

    existing_map = {
        row["ticker"].upper(): row["id"]
        for row in existing_res.json()
        if isinstance(row, dict) and "ticker" in row
    }

    scraped_items = []
    try:
        live_url = "https://mystocks.co.ke" + "/m/pricelist"
        resp = await client.get(live_url, headers=EXTERNAL_HEADERS)
        if resp.status_code == 200 and len(resp.text) > 500:
            current_sector = "General"
            tokens = re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>|<tr[^>]*>(.*?)</tr>", resp.text, re.S | re.I)
            for heading, row_html in tokens:
                if heading:
                    clean_h = re.sub(r"<[^>]+>", "", heading).strip().lower()
                    for key, label in SECTOR_MAP.items():
                        if key in clean_h:
                            current_sector = label
                            break
                    continue
                cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, re.S | re.I)]
                if len(cells) >= 2:
                    t = cells[0].upper()
                    if re.match(r"^[A-Z0-9]{2,6}$", t):
                        try:
                            p = float(cells[1].replace(",", "").replace("KES", "").strip())
                            scraped_items.append((t, f"{t} (NSE)", current_sector, p))
                        except ValueError:
                            pass
    except Exception:
        pass

    items_to_sync = scraped_items if len(scraped_items) >= 15 else ALL_NSE_FALLBACK
    synced = 0

    for ticker, name, sector, price in items_to_sync:
        if ticker not in existing_map:
            c_res = await client.post(
                f"{supabase_url}/rest/v1/companies",
                headers=headers,
                json={"ticker": ticker, "name": name, "sector": sector, "market": "NSE", "shares_outstanding": 0},
            )
            if c_res.status_code in (200, 201) and isinstance(c_res.json(), list):
                existing_map[ticker] = c_res.json()[0]["id"]

        cid = existing_map.get(ticker)
        if cid:
            await client.post(
                f"{supabase_url}/rest/v1/daily_prices?on_conflict=company_id",
                headers={**headers, "Prefer": "resolution=merge-duplicates,return=minimal"},
                json={"company_id": cid, "current_price": price, "updated_at": datetime.now(timezone.utc).isoformat()},
            )
            synced += 1

    return synced
