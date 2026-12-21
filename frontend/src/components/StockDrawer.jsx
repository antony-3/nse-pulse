export default function StockDrawer({ stock, onClose }) {
  if (!stock) return null;

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-30 bg-black/70 flex items-end justify-center"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-md bg-slate-900 border-t border-slate-700 rounded-t-3xl p-5 space-y-4"
      >
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-white">{stock.name}</h2>
            <p className="text-xs text-slate-400">
              {stock.ticker} • {stock.sector} • {stock.period_label}
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 text-sm px-2 py-1 rounded-lg hover:bg-slate-800"
          >
            ✕
          </button>
        </div>

        <div className="grid grid-cols-2 gap-3 text-xs">
          <div className="bg-slate-950 rounded-xl p-3">
            <div className="text-slate-400">Trading Price</div>
            <div className="text-base font-bold text-white mt-0.5">
              {stock.currency} {stock.price.toFixed(2)}
            </div>
          </div>
          <div className="bg-slate-950 rounded-xl p-3">
            <div className="text-slate-400">Net Dividend (After 5% Tax)</div>
            <div className="text-base font-bold text-amber-300 mt-0.5">
              {stock.currency} {stock.net_dividend.toFixed(2)}
            </div>
          </div>
          <div className="bg-slate-950 rounded-xl p-3">
            <div className="text-slate-400">EPS</div>
            <div className="text-base font-bold text-emerald-400 mt-0.5">
              {stock.currency} {stock.eps.toFixed(2)}
            </div>
          </div>
          <div className="bg-slate-950 rounded-xl p-3">
            <div className="text-slate-400">Debt-to-Equity</div>
            <div className="text-base font-bold text-white mt-0.5">
              {stock.debt_to_equity}x
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
