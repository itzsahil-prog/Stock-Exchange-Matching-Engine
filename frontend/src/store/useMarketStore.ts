import { create } from 'zustand';

interface PriceLevel {
  price: number;
  quantity: number;
  orders: number;
}

interface Trade {
  trade_id: number;
  symbol: string;
  price: number;
  quantity: number;
  timestamp: string;
}

interface OrderBook {
  symbol: string;
  bids: PriceLevel[];
  asks: PriceLevel[];
  last_price: number | null;
  timestamp: string;
}

interface MarketStats {
  symbol: string;
  total_trades: number;
  total_volume: number;
  last_price: number | null;
  bid_levels: number;
  ask_levels: number;
  total_orders: number;
  spread: {
    bid: number;
    ask: number;
    spread: number;
    spread_bps: number | null;
  } | null;
}

interface MarketState {
  // Symbol management
  symbols: string[];
  selectedSymbol: string;
  setSelectedSymbol: (symbol: string) => void;
  
  // Order book
  orderBooks: Record<string, OrderBook>;
  updateOrderBook: (symbol: string, orderBook: OrderBook) => void;
  
  // Trades
  trades: Record<string, Trade[]>;
  addTrade: (symbol: string, trade: Trade) => void;
  
  // Statistics
  stats: Record<string, MarketStats>;
  updateStats: (symbol: string, stats: MarketStats) => void;
  
  // Connection status
  connected: boolean;
  setConnected: (connected: boolean) => void;
}

export const useMarketStore = create<MarketState>((set) => ({
  // Initial state
  symbols: ['BTC-USD', 'ETH-USD', 'SOL-USD', 'AAPL', 'GOOGL'],
  selectedSymbol: 'BTC-USD',
  orderBooks: {},
  trades: {},
  stats: {},
  connected: false,
  
  // Actions
  setSelectedSymbol: (symbol) => set({ selectedSymbol: symbol }),
  
  updateOrderBook: (symbol, orderBook) =>
    set((state) => ({
      orderBooks: {
        ...state.orderBooks,
        [symbol]: orderBook,
      },
    })),
  
  addTrade: (symbol, trade) =>
    set((state) => {
      const symbolTrades = state.trades[symbol] || [];
      return {
        trades: {
          ...state.trades,
          [symbol]: [trade, ...symbolTrades].slice(0, 100), // Keep last 100 trades
        },
      };
    }),
  
  updateStats: (symbol, stats) =>
    set((state) => ({
      stats: {
        ...state.stats,
        [symbol]: stats,
      },
    })),
  
  setConnected: (connected) => set({ connected }),
}));
