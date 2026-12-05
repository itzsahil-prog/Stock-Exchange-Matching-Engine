'use client';

import { useMarketStore } from '@/store/useMarketStore';

interface TradeHistoryProps {
  symbol: string;
}

export default function TradeHistory({ symbol }: TradeHistoryProps) {
  const { trades } = useMarketStore();
  const symbolTrades = trades[symbol] || [];

  return (
    <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
      <h2 className="text-xl font-bold mb-4 text-white">Recent Trades</h2>
      
      {/* Headers */}
      <div className="grid grid-cols-3 gap-2 text-xs font-semibold text-slate-400 mb-2 pb-2 border-b border-slate-700">
        <div>Price</div>
        <div className="text-right">Quantity</div>
        <div className="text-right">Time</div>
      </div>

      {/* Trades List */}
      <div className="space-y-1 max-h-[600px] overflow-y-auto">
        {symbolTrades.length === 0 ? (
          <p className="text-slate-400 text-sm">No trades yet</p>
        ) : (
          symbolTrades.map((trade) => {
            const time = new Date(trade.timestamp);
            return (
              <div
                key={trade.trade_id}
                className="grid grid-cols-3 gap-2 text-sm py-1 px-2 rounded hover:bg-slate-700/50 transition"
              >
                <div className="font-mono text-white">
                  ${trade.price.toFixed(2)}
                </div>
                <div className="text-right text-slate-300 font-mono">
                  {trade.quantity}
                </div>
                <div className="text-right text-slate-400 text-xs">
                  {time.toLocaleTimeString()}
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
