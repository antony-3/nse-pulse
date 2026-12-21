import re
import json
from urllib.parse import urlparse, parse_qs
from datetime import datetime, timezone
from workers import WorkerEntrypoint, Response
from math_engine import calculate_stock_metrics
from cf_http import sb_headers, cf_fetch

JSON_HDR = {"Content-Type": "application/json"}

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        try:
            url = urlparse(request.url)
            if not url.path.startswith("/api/"):
                return await self.env.ASSETS.fetch(request)

            sb_url = str(getattr(self.env, "SUPABASE_URL", "")).rstrip("/")
            headers = sb_headers(str(getattr(self.env, "SUPABASE_KEY", "")))

            if url.path == "/api/rankings":
                qs = parse_qs(url.query)
                category = qs.get("category", ["overall"])[0]
                sector = qs.get("sector", ["ALL"])[0]
                status, rows = await cf_fetch(
                    f"{sb_url}/rest/v1/companies?select=*,financials(*),daily_prices(*)",
                    headers=headers,
                )
                if status != 200:
                    return Response(json.dumps({"detail": rows}), status=500, headers=JSON_HDR)

                results = []
                for row in rows:
                    prices = row.get("daily_prices")
                    if not prices:
                        continue
                    fins = row.get("financials") or []
                    latest_fin = (
                        sorted(fins, key=lambda x: x.get("updated_at") or "", reverse=True)[0]
                        if fins
                        else {"net_profit": 0, "shareholder_equity": 0, "total_debt": 0, "annual_dividend": 0, "period_label": "Pending"}
                    )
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

                return Response(json.dumps({"category": category, "count": len(results), "stocks": results}), headers=JSON_HDR)

            if url.path == "/api/sync/paste" and request.method == "POST":
                body = json.loads(await request.text())
                st, rows = await cf_fetch(f"{sb_url}/rest/v1/companies?select=id,ticker", headers=headers)
                id_map = {r["ticker"].upper(): r["id"] for r in rows if isinstance(r, dict)}
                updated = 0
                for line in body.get("text", "").splitlines():
                    tokens = re.findall(r"[A-Z]{2,5}|[0-9,]+(?:\.[0-9]+)?", line.upper())
                    ticker = next((t for t in tokens if t in id_map), None)
                    if not ticker:
                        continue
                    nums = [float(t.replace(",", "")) for t in tokens if t not in id_map and re.match(r"^[0-9,]+(?:\.[0-9]+)?$", t) and 0.05 <= float(t.replace(",", "")) <= 10000]
                    if nums:
                        await cf_fetch(
                            f"{sb_url}/rest/v1/daily_prices?on_conflict=company_id",
                            method="POST",
                            headers={**headers, "Prefer": "resolution=merge-duplicates,return=minimal"},
                            body={"company_id": id_map[ticker], "current_price": nums[0], "updated_at": datetime.now(timezone.utc).isoformat()},
                        )
                        updated += 1
                return Response(json.dumps({"updated": updated}), headers=JSON_HDR)

            if url.path == "/api/sync/prices" and request.method == "POST":
                return Response(json.dumps({"status": "ok", "message": "Use Bulk Paste in Add Stock tab"}), headers=JSON_HDR)

            return Response("Not found", status=404)
        except Exception as e:
            return Response(json.dumps({"error": f"{type(e).__name__}: {e}"}), status=500, headers=JSON_HDR)
