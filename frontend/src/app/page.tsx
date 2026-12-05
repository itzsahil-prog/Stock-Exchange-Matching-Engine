'use client';

import { useEffect, useState } from 'react';
import OrderBook from '@/components/OrderBook';
import OrderForm from '@/components/OrderForm';
import TradeHistory from '@/components/TradeHistory';
import MarketStats from '@/components/MarketStats';
import DepthChart from '@/components/DepthChart';
import { useMarketStore } from '@/store/useMarketStore';
import { connectWebSocket, disconnectWebSocket } from '@/lib/websocket';

export default function Home() {
  const { selectedSymbol, setSelectedSymbol, symbols } = useMarketStore();
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    // Connect to WebSocket
    connectWebSocket();
    setConnected(true);

    return () => {
      disconnectWebSocket();
    };
  }, []);

  useEffect(() => {
    // Subscribe to selected symbol
    if (connected && selectedSymbol) {
      const socket = (window as any).exchangeSocket;
      if (socket) {
        socket.emit('subscribe', { symbol: selectedSymbol });
      }
    }
  }, [connected, selectedSymbol]);

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <header className="bg-slate-900 border-b border-slate-700 shadow-lg">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
                Enhanced Exchange
              </h1>
              <p className="text-slate-400 text-sm mt-1">
                High-Performance Matching Engine
              </p>
            </div>
            
            <div className="flex items-center gap-4">
              {/* Symbol Selector */}
              <select
                value={selectedSymbol}
                onChange={(e) => setSelectedSymbol(e.target.value)}
                className="bg-slate-800 text-white px-4 py-2 rounded-lg border border-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                {symbols.map((symbol) => (
                  <option key={symbol} value={symbol}>
                    {symbol}
                  </option>
                ))}
              </select>
              
              {/* Connection Status */}
              <div className="flex items-center gap-2">
                <div
                  className={`w-2 h-2 rounded-full ${
                    connected ? 'bg-green-500' : 'bg-red-500'
                  } animate-pulse`}
                />
                <span className="text-sm text-slate-400">
                  {connected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-6">
        <div className="grid grid-cols-12 gap-6">
          {/* Left Column - Order Book */}
          <div className="col-span-12 lg:col-span-3">
            <OrderBook symbol={selectedSymbol} />
          </div>

          {/* Middle Column - Chart and Form */}
          <div className="col-span-12 lg:col-span-6 space-y-6">
            {/* Market Stats */}
            <MarketStats symbol={selectedSymbol} />
            
            {/* Depth Chart */}
            <DepthChart symbol={selectedSymbol} />
            
            {/* Order Form */}
            <OrderForm symbol={selectedSymbol} />
          </div>

          {/* Right Column - Trade History */}
          <div className="col-span-12 lg:col-span-3">
            <TradeHistory symbol={selectedSymbol} />
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-slate-900 border-t border-slate-700 mt-12">
        <div className="container mx-auto px-4 py-6">
          <div className="text-center text-slate-400 text-sm">
            <p>Enhanced Stock Exchange Matching Engine</p>
            <p className="mt-1">
              Built with Python, FastAPI, React &amp; WebSockets
            </p>
          </div>
        </div>
      </footer>
    </main>
  );
}
