import { io, Socket } from 'socket.io-client';
import { useMarketStore } from '@/store/useMarketStore';

let socket: Socket | null = null;

export const connectWebSocket = () => {
  const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'http://localhost:8000';
  
  socket = io(wsUrl, {
    transports: ['websocket', 'polling'],
    reconnection: true,
    reconnectionDelay: 1000,
    reconnectionAttempts: 5,
  });

  socket.on('connect', () => {
    console.log('WebSocket connected');
    useMarketStore.getState().setConnected(true);
  });

  socket.on('disconnect', () => {
    console.log('WebSocket disconnected');
    useMarketStore.getState().setConnected(false);
  });

  socket.on('orderbook_update', (data) => {
    const { symbol } = data;
    useMarketStore.getState().updateOrderBook(symbol, data);
  });

  socket.on('trade', (data) => {
    const { symbol } = data;
    useMarketStore.getState().addTrade(symbol, data);
  });

  socket.on('stats_update', (data) => {
    const { symbol } = data;
    useMarketStore.getState().updateStats(symbol, data);
  });

  socket.on('error', (error) => {
    console.error('WebSocket error:', error);
  });

  // Store socket globally
  if (typeof window !== 'undefined') {
    (window as any).exchangeSocket = socket;
  }

  return socket;
};

export const disconnectWebSocket = () => {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
};

export const subscribeToSymbol = (symbol: string) => {
  if (socket) {
    socket.emit('subscribe', { symbol });
  }
};

export const unsubscribeFromSymbol = (symbol: string) => {
  if (socket) {
    socket.emit('unsubscribe', { symbol });
  }
};
