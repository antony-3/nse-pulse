def calculate_stock_metrics(company: dict, fin: dict, price_row: dict) -> dict:
    price = float(price_row.get("current_price", 0))
    prev_close = float(price_row.get("previous_close") or price)
    shares = int(company.get("shares_outstanding", 0))
    
    # Annualize profit if the report is Half-Year (HY)
    raw_profit = float(fin.get("net_profit", 0))
    net_profit = raw_profit * 2 if fin.get("is_half_year") else raw_profit
    
    equity = float(fin.get("shareholder_equity", 0))
    debt = float(fin.get("total_debt", 0))
    dividend = float(fin.get("annual_dividend", 0))

    # Core Valuations
    market_cap = price * shares
    eps = (net_profit / shares) if shares > 0 else 0.0
    pe_ratio = round(price / eps, 2) if eps > 0 else None
    pb_ratio = round(market_cap / equity, 2) if equity > 0 else None
    roe = round((net_profit / equity) * 100, 2) if equity > 0 else 0.0
    debt_to_equity = round(debt / equity, 2) if equity > 0 else 0.0
    
    # Dividend & Kenyan Tax Calculations (5% local withholding tax)
    div_yield = round((dividend / price) * 100, 2) if price > 0 else 0.0
    net_div = round(dividend * 0.95, 2)
    daily_change_pct = round(((price - prev_close) / prev_close) * 100, 2) if prev_close > 0 else 0.0

    # Composite Score (Balances high ROE, high Dividend Yield, and low P/E)
    pe_score = max(0, 25 - (pe_ratio or 25)) * 1.5
    composite_score = round(roe + (div_yield * 2) + pe_score, 1)

    return {
        "ticker": company["ticker"],
        "name": company["name"],
        "sector": company["sector"],
        "market": company["market"],
        "currency": "KES" if company["market"] == "NSE" else "USD",
        "price": round(price, 2),
        "daily_change_pct": daily_change_pct,
        "market_cap": round(market_cap, 0),
        "eps": round(eps, 2),
        "pe_ratio": pe_ratio,
        "pb_ratio": pb_ratio,
        "roe": roe,
        "debt_to_equity": debt_to_equity,
        "dividend_yield": div_yield,
        "net_dividend": net_div,
        "period_label": fin.get("period_label", "FY2025"),
        "is_half_year": fin.get("is_half_year", False),
        "composite_score": composite_score,
    }
