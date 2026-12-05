import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface OrderRequest {
  symbol: string;
  side: 'buy' | 'sell';
  type: 'market' | 'limit';
  quantity: number;
  price?: number;
  user_id?: string;
}

export interface OrderResponse {
  order_id: number;
  symbol: string;
  side: string;
  type: string;
  quantity: number;
  price: number | null;
  filled_quantity: number;
  remaining_quantity: number;
  status: string;
  timestamp: string;
  trades: Array<{
    trade_id: number;
    price: number;
    quantity: number;
    timestamp: string;
  }>;
  average_price: number | null;
}

export const submitOrder = async (order: OrderRequest): Promise<OrderResponse> => {
  const response = await api.post('/orders', order);
  return response.data;
};

export const cancelOrder = async (symbol: string, orderId: number) => {
  const response = await api.delete(`/orders/${symbol}/${orderId}`);
  return response.data;
};

export const getOrderBook = async (symbol: string, depth: number = 10) => {
  const response = await api.get(`/orderbook/${symbol}`, {
    params: { depth },
  });
  return response.data;
};

export const getStats = async (symbol: string) => {
  const response = await api.get(`/stats/${symbol}`);
  return response.data;
};

export const getSymbols = async () => {
  const response = await api.get('/symbols');
  return response.data;
};
