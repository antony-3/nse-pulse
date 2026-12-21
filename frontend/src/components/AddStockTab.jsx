import { useState } from "react";

export default function AddStockTab({ apiBase, onAdded }) {
  const [pasteText, setPasteText] = useState("");
  const [pasteStatus, setPasteStatus] = useState("");
  const [pasting, setPasting] = useState(false);

  const [market, setMarket] = useState("NSE");
  const [ticker, setTicker] = useState("");
  const [name, setName] = useState("");
  const [sector, setSector] = useState("Banking");
  const [price, setPrice] = useState("");
  const [shares, setShares] = useState("");
  const [profit, setProfit] = useState("");
  const [equity, setEquity] = useState("");
  const [dividend, setDividend] = useState("");
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  const handleBulkPaste = async (e) => {
    e.preventDefault();
    if (!pasteText.trim()) return;
    setPasting(true);
    setPasteStatus("");
    try {
      const res = await fetch(`${apiBase}/api/sync/paste`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: pasteText }),
      });
      const data = await res.json();
      if (data.error) {
        setPasteStatus(`Error: ${data.error}`);
      } else {
        setPasteStatus(
          `Updated ${data.updated} counters (${(data.sample || []).join(", ")})`
        );
        setPasteText("");
        setTimeout(() => onAdded(), 1200);
      }
    } catch {
      setPasteStatus("Failed to sync pasted prices.");
    } finally {
      setPasting(false);
    }
  };

  const handleAddSingle = async (e) => {
    e.preventDefault();
    if (!ticker.trim()) return;
    setSaving(true);
    setMsg("");
    try {
      const res = await fetch(`${apiBase}/api/stocks/track`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ticker: ticker.trim().toUpperCase(),
          market,
          name: name.trim() || ticker.trim().toUpperCase(),
          sector,
          current_price: Number(price) || 0,
          shares_outstanding: Number(shares) || 0,
          net_profit: Number(profit) || 0,
          shareholder_equity: Number(equity) || 0,
          annual_dividend: Number(dividend) || 0,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setMsg(data.detail || "Failed to add stock");
      } else {
        setMsg(`Added ${data.ticker}`);
        onAdded();
      }
    } catch {
      setMsg("Network error");
    } finally {
      setSaving(false);
    }
  };

  return (
    <main className="p-4 space-y-5 text-xs">
      {/* Bulk Paste Daily NSE Market Sheet */}
      <form
        onSubmit={handleBulkPaste}
        className="bg-slate-900 border border-slate-800 rounded-2xl p-4 space-y-3"
      >
        <div>
          <h2 className="font-bold text-base text-emerald-400">
            Bulk Paste NSE Market Sheet
          </h2>
          <p className="text-slate-400 mt-0.5 leading-relaxed">
            Copy the daily price table from myStocks or African Financials and paste it below. Every matched NSE ticker updates automatically.
          </p>
        </div>

        <textarea
          rows={6}
          value={pasteText}
          onChange={(e) => setPasteText(e.target.value)}
          placeholder={"Example:\nKCB   87.00   +0.50\nCOOP  36.00   +0.25\nSCOM  32.50   -0.10"}
          className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-slate-100 font-mono text-xs focus:outline-none focus:border-emerald-500"
        />

        <button
          type="submit"
          disabled={pasting || !pasteText.trim()}
          className="w-full bg-emerald-500 text-slate-950 font-bold py-2.5 rounded-xl disabled:opacity-50"
        >
          {pasting ? "Updating Prices..." : "Update All Prices"}
        </button>

        {pasteStatus && (
          <p className="text-emerald-300 bg-emerald-500/10 border border-emerald-500/20 rounded-xl p-2.5">
            {pasteStatus}
          </p>
        )}
      </form>

      {/* Add Individual Stock */}
      <form
        onSubmit={handleAddSingle}
        className="bg-slate-900 border border-slate-800 rounded-2xl p-4 space-y-3"
      >
        <h3 className="font-bold text-sm text-white">Add New Counter</h3>

        <div className="grid grid-cols-2 gap-2">
          <select
            value={market}
            onChange={(e) => setMarket(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2"
          >
            <option value="NSE">NSE (Kenya)</option>
            <option value="GLOBAL">Global (US/Intl)</option>
          </select>
          <input
            type="text"
            placeholder="Ticker (e.g. KCB)"
            value={ticker}
            onChange={(e) => setTicker(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 uppercase"
            required
          />
        </div>

        {market === "NSE" && (
          <>
            <div className="grid grid-cols-2 gap-2">
              <input
                type="text"
                placeholder="Company Name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2"
              />
              <select
                value={sector}
                onChange={(e) => setSector(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2"
              >
                <option value="Banking">Banking</option>
                <option value="Telecoms">Telecoms</option>
                <option value="Manufacturing">Manufacturing</option>
                <option value="Energy">Energy</option>
                <option value="Insurance">Insurance</option>
                <option value="Investment">Investment</option>
                <option value="Commercial">Commercial</option>
                <option value="Agricultural">Agricultural</option>
                <option value="Construction">Construction</option>
              </select>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <input
                type="number"
                step="any"
                placeholder="Share Price (KES)"
                value={price}
                onChange={(e) => setPrice(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2"
              />
              <input
                type="number"
                placeholder="Total Shares"
                value={shares}
                onChange={(e) => setShares(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2"
              />
            </div>
            <div className="grid grid-cols-3 gap-2">
              <input
                type="number"
                placeholder="Net Profit"
                value={profit}
                onChange={(e) => setProfit(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-2.5 py-2"
              />
              <input
                type="number"
                placeholder="Equity"
                value={equity}
                onChange={(e) => setEquity(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-2.5 py-2"
              />
              <input
                type="number"
                step="any"
                placeholder="Dividend"
                value={dividend}
                onChange={(e) => setDividend(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-2.5 py-2"
              />
            </div>
          </>
        )}

        <button
          type="submit"
          disabled={saving}
          className="w-full bg-slate-800 hover:bg-slate-700 text-white font-semibold py-2.5 rounded-xl"
        >
          {saving ? "Adding..." : "Save Stock"}
        </button>

        {msg && <p className="text-amber-300">{msg}</p>}
      </form>
    </main>
  );
}
