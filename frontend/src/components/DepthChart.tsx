'use client';

import { useMarketStore } from '@/store/useMarketStore';
import { useMemo } from 'react';

interface DepthChartProps {
  symbol: string;
}

export default function DepthChart({ symbol }: DepthChartProps) {
  const { orderBooks } = useMarketStore();
  const book = orderBooks[symbol];

  const chartData = useMemo(() => {
    if (!book) return { bids: [], asks: [] };

    // Calculate cumulative volumes
    const bidData = [...book.bids]
      .map((level, idx, arr) => {
        const cumulative = arr
          .slice(0, idx + 1)
          .reduce((sum, l) => sum + l.quantity, 0);
        return { price: level.price, volume: cumulative };
      });

    const askData = [...book.asks]
      .map((level, idx, arr) => {
        const cumulative = arr
          .slice(0, idx + 1)
          .reduce((sum, l) => sum + l.quantity, 0);
        return { price: level.price, volume: cumulative };
      });

    return { bids: bidData, asks: askData };
  }, [book]);

  if (!book) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
        <h2 className="text-xl font-bold mb-4 text-white">Market Depth</h2>
        <p className="text-slate-400">Loading...</p>
      </div>
    );
  }

  const maxVolume = Math.max(
    ...chartData.bids.map((d) => d.volume),
    ...chartData.asks.map((d) => d.volume),
    1
  );

  return (
    <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
      <h2 className="text-xl font-bold mb-4 text-white">Market Depth</h2>
      
      <div className="relative h-64">
        {/* Y-axis labels */}
        <div className="absolute left-0 top-0 bottom-0 w-16 flex flex-col justify-between text-xs text-slate-400">
          <div>{maxVolume.toLocaleString()}</div>
          <div>{(maxVolume / 2).toLocaleString()}</div>
          <div>0</div>
        </div>

        {/* Chart area */}
        <div className="ml-16 h-full relative border-l border-b border-slate-700">
          {/* Bids (green) */}
          <svg className="absolute inset-0 w-1/2 h-full">
            <defs>
              <linearGradient id="bidGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="rgb(16, 185, 129)" stopOpacity="0.3" />
                <stop offset="100%" stopColor="rgb(16, 185, 129)" stopOpacity="0.05" />
              </linearGradient>
            </defs>
            <path
              d={
                chartData.bids.length > 0
                  ? `M 0,${256} ${chartData.bids
                      .map((d, i) => {
                        const x = ((i / chartData.bids.length) * 100);
                        const y = 256 - (d.volume / maxVolume) * 256;
                        return `L ${x}%,${y}`;
                      })
                      .join(' ')} L 100%,256 Z`
                  : ''
              }
              fill="url(#bidGradient)"
              stroke="rgb(16, 185, 129)"
              strokeWidth="2"
            />
          </svg>

          {/* Asks (red) */}
          <svg className="absolute inset-0 left-1/2 w-1/2 h-full">
            <defs>
              <linearGradient id="askGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="rgb(239, 68, 68)" stopOpacity="0.3" />
                <stop offset="100%" stopColor="rgb(239, 68, 68)" stopOpacity="0.05" />
              </linearGradient>
            </defs>
            <path
              d={
                chartData.asks.length > 0
                  ? `M 0,${256} ${chartData.asks
                      .map((d, i) => {
                        const x = ((i / chartData.asks.length) * 100);
                        const y = 256 - (d.volume / maxVolume) * 256;
                        return `L ${x}%,${y}`;
                      })
                      .join(' ')} L 100%,256 Z`
                  : ''
              }
              fill="url(#askGradient)"
              stroke="rgb(239, 68, 68)"
              strokeWidth="2"
            />
          </svg>

          {/* Center line */}
          <div className="absolute left-1/2 top-0 bottom-0 w-px bg-slate-600" />
        </div>

        {/* X-axis labels */}
        <div className="ml-16 mt-2 flex justify-between text-xs text-slate-400">
          <span className="text-buy-green">Bids</span>
          <span className="text-sell-red">Asks</span>
        </div>
      </div>
    </div>
  );
}
