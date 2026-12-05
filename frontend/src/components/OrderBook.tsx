'use client';

import { useMarketStore } from '@/store/useMarketStore';

interface OrderBookProps {
  symbol: string;
}

export default function OrderBook({ symbol }: OrderBookProps) {
  const { orderBooks } = useMarketStore();
  const book = orderBooks[symbol];

  if (!book) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
        <h2 className="text-xl font-bold mb-4 text-white">Order Book</h2>
        <p className="text-slate-400">Loading...</p>
      </div>
    );
  }

  const { bids, asks, last_price } = book;

  return (
    <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
      <h2 className="text-xl font-bold mb-4 text-white">Order Book</h2>
      
      {/* Last Price */}
      {last_price && (
        <div className="mb-4 p-3 bg-slate-700 rounded-lg text-center">
          <div className="text-sm text-slate-400">Last Price</div>
          <div className="text-2xl font-bold text-white">
            ${last_price.toFixed(2)}
          </div>
        </div>
      )}

      {/* Headers */}
      <div className="grid grid-cols-3 gap-2 text-xs font-semibold text-slate-400 mb-2">
        <div className="text-left">Price</div>
        <div className="text-center">Size</div>
        <div className="text-right">Total</div>
      </div>

      {/* Asks (Sell Orders) */}
      <div className="space-y-1 mb-4">
        {asks.slice(0, 10).reverse().map((level, index) => (
          <div
            key={`ask-${index}`}
            className="grid grid-cols-3 gap-2 text-sm py-1 px-2 rounded hover:bg-slate-700/50 transition"
          >
            <div className="text-sell-red font-mono">
              {level.price.toFixed(2)}
            </div>
            <div className="text-center text-slate-300 font-mono">
              {level.quantity}
            </div>
            <div className="text-right text-slate-400 text-xs">
              {level.orders}
            </div>
          </div>
        ))}
      </div>

      {/* Spread */}
      {bids.length > 0 && asks.length > 0 && (
        <div className="my-2 py-2 border-y border-slate-700 text-center">
          <div className="text-xs text-slate-400">
            Spread: ${(asks[0].price - bids[0].price).toFixed(2)}
          </div>
        </div>
      )}

      {/* Bids (Buy Orders) */}
      <div className="space-y-1">
        {bids.slice(0, 10).map((level, index) => (
          <div
            key={`bid-${index}`}
            className="grid grid-cols-3 gap-2 text-sm py-1 px-2 rounded hover:bg-slate-700/50 transition"
          >
            <div className="text-buy-green font-mono">
              {level.price.toFixed(2)}
            </div>
            <div className="text-center text-slate-300 font-mono">
              {level.quantity}
            </div>
            <div className="text-right text-slate-400 text-xs">
              {level.orders}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
