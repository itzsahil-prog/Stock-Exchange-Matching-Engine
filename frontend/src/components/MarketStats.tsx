'use client';

import { useMarketStore } from '@/store/useMarketStore';
import { TrendingUp, TrendingDown, Activity, DollarSign } from 'lucide-react';

interface MarketStatsProps {
  symbol: string;
}

export default function MarketStats({ symbol }: MarketStatsProps) {
  const { stats } = useMarketStore();
  const symbolStats = stats[symbol];

  if (!symbolStats) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
        <h2 className="text-xl font-bold mb-4 text-white">Market Statistics</h2>
        <p className="text-slate-400">Loading...</p>
      </div>
    );
  }

  const { total_trades, total_volume, last_price, spread } = symbolStats;

  return (
    <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
      <h2 className="text-xl font-bold mb-4 text-white">Market Statistics</h2>
      
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* Last Price */}
        <div className="bg-slate-700/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <DollarSign className="w-4 h-4 text-blue-400" />
            <span className="text-xs text-slate-400">Last Price</span>
          </div>
          <div className="text-2xl font-bold text-white">
            ${last_price ? last_price.toFixed(2) : '-'}
          </div>
        </div>

        {/* Total Trades */}
        <div className="bg-slate-700/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <Activity className="w-4 h-4 text-green-400" />
            <span className="text-xs text-slate-400">Trades</span>
          </div>
          <div className="text-2xl font-bold text-white">
            {total_trades.toLocaleString()}
          </div>
        </div>

        {/* Total Volume */}
        <div className="bg-slate-700/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp className="w-4 h-4 text-purple-400" />
            <span className="text-xs text-slate-400">Volume</span>
          </div>
          <div className="text-2xl font-bold text-white">
            {total_volume.toLocaleString()}
          </div>
        </div>

        {/* Spread */}
        <div className="bg-slate-700/50 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <TrendingDown className="w-4 h-4 text-orange-400" />
            <span className="text-xs text-slate-400">Spread</span>
          </div>
          <div className="text-2xl font-bold text-white">
            {spread ? `$${spread.spread.toFixed(2)}` : '-'}
          </div>
          {spread && spread.spread_bps !== null && (
            <div className="text-xs text-slate-400 mt-1">
              {spread.spread_bps} bps
            </div>
          )}
        </div>
      </div>

      {/* Bid/Ask */}
      {spread && (
        <div className="mt-4 grid grid-cols-2 gap-4">
          <div className="bg-green-900/20 border border-green-700/50 rounded-lg p-3">
            <div className="text-xs text-green-400 mb-1">Best Bid</div>
            <div className="text-xl font-bold text-green-300">
              ${spread.bid.toFixed(2)}
            </div>
          </div>
          <div className="bg-red-900/20 border border-red-700/50 rounded-lg p-3">
            <div className="text-xs text-red-400 mb-1">Best Ask</div>
            <div className="text-xl font-bold text-red-300">
              ${spread.ask.toFixed(2)}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
