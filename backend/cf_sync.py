import re
from datetime import datetime, timezone
from cf_http import cf_fetch

async def parse_and_update_prices(sb_url, headers, raw_text):
    st, rows = await cf_fetch(f"{sb_url}/rest/v1/companies?select=id,ticker", headers=headers)
    if st != 200 or not isinstance(rows, list):
        return {"error": "Could not load companies from Supabase"}

    id_map = {r["ticker"].upper(): r["id"] for r in rows if isinstance(r, dict)}
    updated = 0
    matched = []

    for line in raw_text.splitlines():
        tokens = re.findall(r"[A-Z]{2,5}|[0-9,]+(?:\.[0-9]+)?", line.upper())
        ticker = next((t for t in tokens if t in id_map), None)
        if not ticker:
            continue

        nums = []
        for t in tokens:
            if t not in id_map:
                try:
                    val = float(t.replace(",", ""))
                    if 0.05 <= val <= 10000:
                        nums.append(val)
                except ValueError:
                    pass

        if nums:
            price = nums[0]
            await cf_fetch(
                f"{sb_url}/rest/v1/daily_prices?on_conflict=company_id",
                method="POST",
                headers={**headers, "Prefer": "resolution=merge-duplicates,return=minimal"},
                body={
                    "company_id": id_map[ticker],
                    "current_price": price,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            updated += 1
            matched.append(f"{ticker}: {price}")

    return {"updated": updated, "sample": matched[:8]}
