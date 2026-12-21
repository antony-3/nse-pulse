import { useState } from "react";

const METRIC_GUIDES = [
  {
    symbol: "P/E",
    name: "Price-to-Earnings Ratio",
    formula: "Share Price ÷ Earnings Per Share (EPS)",
    meaning:
      "Shows how many shillings investors are willing to pay today for 1 shilling of a company's annual profit.",
    implication:
      "A low P/E (e.g., 4x–7x on NSE banks) often signals an undervalued stock or slow expected growth. A very high P/E (e.g., 20x+) means investors expect rapid future earnings growth—or the stock is overpriced.",
    kenyaTip:
      "Compare P/E within the same NSE sector. Banks usually trade at lower P/Es (4x–8x) than telecoms or brewers (12x–18x).",
  },
  {
    symbol: "P/B",
    name: "Price-to-Book Ratio",
    formula: "Market Cap ÷ Total Shareholder Equity",
    meaning:
      "Compares the stock market's price tag for the company against its net accounting assets (Assets minus Liabilities).",
    implication:
      "A P/B below 1.0x means you are buying the company for less than the net value of its balance sheet assets. Over time, profitable companies with low P/B tend to re-rate upward if earnings recover.",
    kenyaTip:
      "Especially useful for valuing NSE banks and insurers (like KCB, Equity, or Jubilee) whose balance sheets hold liquid financial assets.",
  },
  {
    symbol: "ROE",
    name: "Return on Equity",
    formula: "(Annual Net Profit ÷ Shareholder Equity) × 100",
    meaning:
      "Measures how efficiently management turns shareholders' money into actual profit each year.",
    implication:
      "Consistently high ROE (15%–25%+) compounds book value rapidly over time, driving long-term share price appreciation and rising dividends.",
    kenyaTip:
      "Always check Debt-to-Equity alongside ROE—a company can artificially inflate ROE by taking on heavy loans.",
  },
  {
    symbol: "Div Yield",
    name: "Dividend Yield (Gross & Net)",
    formula: "(Annual Dividend per Share ÷ Share Price) × 100",
    meaning:
      "Shows the annual cash return you earn purely from dividends relative to the price you pay per share.",
    implication:
      "High dividend yields cushion your portfolio when share prices are flat, while steady dividend growth signals strong cash flow.",
    kenyaTip:
      "In Kenya, dividends are subject to a 5% final withholding tax for local investors (15% for non-residents). Compare net dividend yield against CBK Treasury Bill rates.",
  },
  {
    symbol: "EPS",
    name: "Earnings Per Share",
    formula: "Net Profit After Tax ÷ Total Shares Outstanding",
    meaning:
      "Isolates how much total profit belongs to a single ordinary share.",
    implication:
      "Over 3–5 years, share prices almost always follow the direction of EPS. Rising EPS without issuing new shares is the strongest driver of long-term stock wealth.",
    kenyaTip:
      "When a company reports Half-Year (HY) results, EPS is doubled to estimate Trailing Twelve Months (TTM) performance.",
  },
  {
    symbol: "D/E",
    name: "Debt-to-Equity Ratio",
    formula: "Total Debt ÷ Shareholder Equity",
    meaning:
      "Measures how much the business relies on borrowed money versus shareholders' own capital.",
    implication:
      "During high interest rate periods in Kenya, companies with high D/E face heavy finance costs that eat into net profit and force dividend cuts.",
    kenyaTip:
      "Ignore high D/E on commercial banks—customer deposits count as liabilities, which is normal for banking.",
  },
];

export default function LearnTab() {
  const [simPrice, setSimPrice] = useState(20);
  const [simProfit, setSimProfit] = useState(50);
  const [simEquity, setSimEquity] = useState(200);
  const [openIndex, setOpenIndex] = useState(0);

  // Assume 10B shares for clean round simulator numbers
  const simShares = 10;
  const simEps = simProfit / simShares;
  const simPe = (simPrice / simEps).toFixed(1);
  const simPb = ((simPrice * simShares) / simEquity).toFixed(2);
  const simRoe = ((simProfit / simEquity) * 100).toFixed(1);

  return (
    <main className="p-4 space-y-4 text-xs">
      {/* Interactive Simulator */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 space-y-3">
        <div>
          <h2 className="font-bold text-base text-emerald-400">
            Interactive Ratio Simulator
          </h2>
          <p className="text-slate-400 mt-0.5">
            Adjust the sliders (assuming 10B shares) to see how price and financials move ratios.
          </p>
        </div>

        <label className="block">
          <div className="flex justify-between mb-1">
            <span>Share Price</span>
            <b className="text-white">KES {simPrice}</b>
          </div>
          <input
            type="range"
            min="5"
            max="200"
            value={simPrice}
            onChange={(e) => setSimPrice(+e.target.value)}
            className="w-full accent-emerald-400"
          />
        </label>

        <label className="block">
          <div className="flex justify-between mb-1">
            <span>Annual Net Profit</span>
            <b className="text-white">KES {simProfit}B</b>
          </div>
          <input
            type="range"
            min="5"
            max="100"
            value={simProfit}
            onChange={(e) => setSimProfit(+e.target.value)}
            className="w-full accent-emerald-400"
          />
        </label>

        <label className="block">
          <div className="flex justify-between mb-1">
            <span>Shareholder Equity</span>
            <b className="text-white">KES {simEquity}B</b>
          </div>
          <input
            type="range"
            min="50"
            max="400"
            value={simEquity}
            onChange={(e) => setSimEquity(+e.target.value)}
            className="w-full accent-emerald-400"
          />
        </label>

        <div className="grid grid-cols-3 gap-2 pt-2 text-center">
          <div className="bg-slate-950 p-2.5 rounded-xl border border-slate-800/80">
            <div className="text-[10px] text-slate-400">P/E Ratio</div>
            <div className="text-sm font-bold text-white mt-0.5">{simPe}x</div>
          </div>
          <div className="bg-slate-950 p-2.5 rounded-xl border border-slate-800/80">
            <div className="text-[10px] text-slate-400">P/B Ratio</div>
            <div className="text-sm font-bold text-amber-300 mt-0.5">{simPb}x</div>
          </div>
          <div className="bg-slate-950 p-2.5 rounded-xl border border-slate-800/80">
            <div className="text-[10px] text-slate-400">ROE</div>
            <div className="text-sm font-bold text-emerald-400 mt-0.5">{simRoe}%</div>
          </div>
        </div>
      </div>

      {/* Educational Metric Cards */}
      <div className="space-y-2.5">
        <h3 className="font-bold text-sm text-white px-1">
          How Each Metric Affects Stock Value
        </h3>

        {METRIC_GUIDES.map((m, idx) => {
          const isOpen = openIndex === idx;
          return (
            <div
              key={m.symbol}
              className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden"
            >
              <button
                type="button"
                onClick={() => setOpenIndex(isOpen ? -1 : idx)}
                className="w-full flex items-center justify-between p-4 text-left"
              >
                <div className="flex items-center gap-2.5">
                  <span className="px-2 py-1 rounded-lg bg-emerald-500/15 text-emerald-400 font-bold text-xs">
                    {m.symbol}
                  </span>
                  <span className="font-semibold text-sm text-white">
                    {m.name}
                  </span>
                </div>
                <span className="text-slate-400 text-sm">
                  {isOpen ? "−" : "+"}
                </span>
              </button>

              {isOpen && (
                <div className="px-4 pb-4 pt-1 space-y-2.5 border-t border-slate-800/70 text-slate-300 leading-relaxed">
                  <div className="bg-slate-950 px-3 py-2 rounded-xl font-mono text-[11px] text-emerald-300">
                    Formula: {m.formula}
                  </div>
                  <p>
                    <strong className="text-white">What it means:</strong>{" "}
                    {m.meaning}
                  </p>
                  <p>
                    <strong className="text-white">Long-term implication:</strong>{" "}
                    {m.implication}
                  </p>
                  <p className="text-amber-300/90 bg-amber-500/10 border border-amber-500/20 rounded-xl p-2.5">
                    <strong>NSE Context:</strong> {m.kenyaTip}
                  </p>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </main>
  );
}
