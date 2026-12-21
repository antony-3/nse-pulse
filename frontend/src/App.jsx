import { useState, useEffect } from "react";
import StockDrawer from "./components/StockDrawer";
import AddStockTab from "./components/AddStockTab";
import LearnTab from "./components/LearnTab";


const API_BASE = "";
const CATEGORIES = [
  { id: "overall", label: "🏆 Overall" },
  { id: "pe", label: "💰 Best P/E" },
  { id: "pb", label: "📚 Best P/B" },
  { id: "roe", label: "📈 Top ROE" },
  { id: "dividend", label: "💵 Dividends" },
];

export default function App() {
  const [tab, setTab] = useState("rankings");
  const [category, setCategory] = useState("overall");
  const [sector, setSector] = useState("ALL");
  const [stocks, setStocks] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    setLoading(true);
    fetch(`${API_BASE}/api/rankings?category=${category}&sector=${sector}`)
      .then((res) => res.json())
      .then((data) => setStocks(data.stocks || []))
      .finally(() => setLoading(false));
  }, [category, sector, refreshKey]);

  const handleSyncAll = async () => {
    setSyncing(true);
    try {
      await fetch(`${API_BASE}/api/sync/prices`, { method: "POST" });
      setRefreshKey((k) => k + 1);
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 pb-24 max-w-md mx-auto border-x border-slate-800">
      <header className="sticky top-0 z-20 bg-slate-950/90 backdrop-blur border-b border-slate-800 px-4 py-3">
        <div className="flex items-center justify-between gap-2">
          <div>
            <h1 className="text-lg font-bold text-emerald-400">NSE Pulse</h1>
            <p className="text-xs text-slate-400">
              {stocks.length} Listed Counters
            </p>
          </div>
          <div className="flex items-center gap-1.5">
            <button
              onClick={handleSyncAll}
              disabled={syncing}
              className="bg-emerald-500/15 border border-emerald-500/40 text-emerald-300 text-xs px-2.5 py-1.5 rounded-lg font-medium whitespace-nowrap"
            >
              {syncing ? "Syncing..." : "↻ Sync NSE"}
            </button>
            <select
              value={sector}
              onChange={(e) => setSector(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-xs rounded-lg px-2 py-1.5 max-w-[125px]"
            >
              <option value="ALL">All Sectors</option>
              <option value="Banking">Banking</option>
              <option value="Telecoms">Telecoms</option>
              <option value="Manufacturing">Manufacturing</option>
              <option value="Energy">Energy</option>
              <option value="Insurance">Insurance</option>
              <option value="Investment">Investment</option>
              <option value="Commercial">Commercial</option>
              <option value="Agricultural">Agricultural</option>
              <option value="Construction">Construction</option>
              <option value="Automobiles">Automobiles</option>
              <option value="Global Tech / Equity">Global</option>
            </select>
          </div>
        </div>

        {tab === "rankings" && (
          <div className="flex gap-2 overflow-x-auto pt-3 pb-1">
            {CATEGORIES.map((cat) => (
              <button
                key={cat.id}
                onClick={() => setCategory(cat.id)}
                className={`whitespace-nowrap px-3 py-1.5 rounded-full text-xs font-medium ${
                  category === cat.id
                    ? "bg-emerald-500 text-slate-950 font-semibold"
                    : "bg-slate-900 text-slate-300 border border-slate-800"
                }`}
              >
                {cat.label}
              </button>
            ))}
          </div>
        )}
      </header>

      {tab === "rankings" && (
        <main className="p-4 space-y-3">
          {loading ? (
            <p className="text-center text-slate-400 py-10 text-sm">
              Calculating metrics...
            </p>
          ) : (
            stocks.map((stock, idx) => (
              <div
                key={stock.ticker}
                onClick={() => setSelected(stock)}
                className="bg-slate-900/90 border border-slate-800 rounded-2xl p-4 cursor-pointer active:scale-[0.99] transition"
              >
                <div className="flex justify-between items-start">
                  <div className="flex items-center gap-2.5">
                    <span className="w-6 h-6 rounded-full bg-slate-800 text-xs font-bold flex items-center justify-center text-emerald-400">
                      {idx + 1}
                    </span>
                    <div>
                      <h2 className="font-bold text-base">{stock.ticker}</h2>
                      <p className="text-xs text-slate-400 truncate max-w-[160px]">
                        {stock.name}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="font-bold text-base">
                      {stock.currency} {stock.price.toFixed(2)}
                    </div>
                    <div
                      className={`text-xs ${
                        stock.daily_change_pct >= 0
                          ? "text-emerald-400"
                          : "text-rose-400"
                      }`}
                    >
                      {stock.daily_change_pct >= 0 ? "+" : ""}
                      {stock.daily_change_pct}%
                    </div>
                  </div>
                </div>
                <div className="grid grid-cols-4 gap-1.5 mt-3 pt-3 border-t border-slate-800/80 text-center text-xs">
                  <div className="bg-slate-950 rounded-lg py-1.5">
                    P/E <b>{stock.pe_ratio ?? "N/A"}</b>
                  </div>
                  <div className="bg-slate-950 rounded-lg py-1.5">
                    P/B <b>{stock.pb_ratio ?? "N/A"}</b>
                  </div>
                  <div className="bg-slate-950 rounded-lg py-1.5 text-emerald-400">
                    ROE <b>{stock.roe}%</b>
                  </div>
                  <div className="bg-slate-950 rounded-lg py-1.5 text-amber-300">
                    Div <b>{stock.dividend_yield}%</b>
                  </div>
                </div>
              </div>
            ))
          )}
        </main>
      )}

      {tab === "add" && (
        <AddStockTab
          apiBase={API_BASE}
          onAdded={() => {
            setRefreshKey((k) => k + 1);
            setTab("rankings");
          }}
        />
      )}

      {tab === "learn" && (<LearnTab/>)}

      <StockDrawer stock={selected} onClose={() => setSelected(null)} />

      <nav className="fixed bottom-0 left-1/2 -translate-x-1/2 w-full max-w-md bg-slate-950/95 border-t border-slate-800 grid grid-cols-3 py-3 text-xs">
        <button
          onClick={() => setTab("rankings")}
          className={
            tab === "rankings" ? "text-emerald-400 font-semibold" : "text-slate-400"
          }
        >
          📊 Rankings
        </button>
        <button
          onClick={() => setTab("add")}
          className={
            tab === "add" ? "text-emerald-400 font-semibold" : "text-slate-400"
          }
        >
          ➕ Add Stock
        </button>
        <button
          onClick={() => setTab("learn")}
          className={
            tab === "learn" ? "text-emerald-400 font-semibold" : "text-slate-400"
          }
        >
          🎓 Learn Metrics
        </button>
      </nav>
    </div>
  );
}
