'use client';

import { useState } from 'react';
import { submitOrder } from '@/lib/api';

interface OrderFormProps {
  symbol: string;
}

export default function OrderForm({ symbol }: OrderFormProps) {
  const [side, setSide] = useState<'buy' | 'sell'>('buy');
  const [type, setType] = useState<'limit' | 'market'>('limit');
  const [quantity, setQuantity] = useState('');
  const [price, setPrice] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const orderData = {
        symbol,
        side,
        type,
        quantity: parseInt(quantity),
        price: type === 'limit' ? parseFloat(price) : undefined,
        user_id: 'web-user',
      };

      const response = await submitOrder(orderData);
      
      let message = `Order #${response.order_id} ${response.status}`;
      if (response.trades.length > 0) {
        message += ` - Filled ${response.filled_quantity} @ $${response.average_price?.toFixed(2)}`;
      } else if (response.remaining_quantity > 0) {
        message += ` - Resting in book`;
      }
      
      setResult(message);
      
      // Clear form on success
      setQuantity('');
      if (type === 'limit') setPrice('');
    } catch (error: any) {
      setResult(`Error: ${error.response?.data?.detail || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-800 rounded-lg p-6 shadow-xl border border-slate-700">
      <h2 className="text-xl font-bold mb-4 text-white">Place Order</h2>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Side Selection */}
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => setSide('buy')}
            className={`py-3 rounded-lg font-semibold transition ${
              side === 'buy'
                ? 'bg-buy-green text-white'
                : 'bg-slate-700 text-slate-400 hover:bg-slate-600'
            }`}
          >
            BUY
          </button>
          <button
            type="button"
            onClick={() => setSide('sell')}
            className={`py-3 rounded-lg font-semibold transition ${
              side === 'sell'
                ? 'bg-sell-red text-white'
                : 'bg-slate-700 text-slate-400 hover:bg-slate-600'
            }`}
          >
            SELL
          </button>
        </div>

        {/* Type Selection */}
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => setType('limit')}
            className={`py-2 rounded-lg text-sm transition ${
              type === 'limit'
                ? 'bg-blue-600 text-white'
                : 'bg-slate-700 text-slate-400 hover:bg-slate-600'
            }`}
          >
            Limit
          </button>
          <button
            type="button"
            onClick={() => setType('market')}
            className={`py-2 rounded-lg text-sm transition ${
              type === 'market'
                ? 'bg-blue-600 text-white'
                : 'bg-slate-700 text-slate-400 hover:bg-slate-600'
            }`}
          >
            Market
          </button>
        </div>

        {/* Price Input (Limit Only) */}
        {type === 'limit' && (
          <div>
            <label className="block text-sm text-slate-400 mb-2">
              Price ($)
            </label>
            <input
              type="number"
              step="0.01"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              className="w-full bg-slate-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="0.00"
              required
            />
          </div>
        )}

        {/* Quantity Input */}
        <div>
          <label className="block text-sm text-slate-400 mb-2">
            Quantity
          </label>
          <input
            type="number"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            className="w-full bg-slate-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="0"
            required
            min="1"
          />
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={loading}
          className={`w-full py-3 rounded-lg font-semibold transition ${
            side === 'buy'
              ? 'bg-buy-green hover:bg-green-600'
              : 'bg-sell-red hover:bg-red-600'
          } text-white disabled:opacity-50 disabled:cursor-not-allowed`}
        >
          {loading ? 'Submitting...' : `${side.toUpperCase()} ${symbol}`}
        </button>

        {/* Result Message */}
        {result && (
          <div className={`p-3 rounded-lg text-sm ${
            result.includes('Error')
              ? 'bg-red-900/50 text-red-200'
              : 'bg-green-900/50 text-green-200'
          }`}>
            {result}
          </div>
        )}
      </form>
    </div>
  );
}
