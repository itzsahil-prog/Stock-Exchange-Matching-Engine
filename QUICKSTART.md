# 🚀 Quick Start Guide

## Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (recommended)

## Option 1: Docker (Recommended - Easiest)

```bash
# Navigate to project directory
cd enhanced-exchange

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
```

**Access the application:**
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Option 2: Manual Setup

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Or (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL and Redis (using Docker)
docker-compose up -d postgres redis

# Start backend server
python main.py
```

Backend will be available at: http://localhost:8000

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Testing the Engine

### Run Unit Tests
```bash
cd backend
pytest tests/ -v
```

### Validate Correctness
```bash
cd backend
python tests/validate_correctness.py
```

This tests 200 random sequences of 300 orders against a reference engine.

### Run Benchmarks
```bash
cd backend
python benchmarks/benchmark_throughput.py
```

Expected performance:
- **1M+ orders/second** throughput
- **Sub-millisecond** P50 latency
- **< 5ms** P99 latency

## Using the Exchange

### Via Web UI
1. Open http://localhost:3000
2. Select a trading symbol (BTC-USD, ETH-USD, etc.)
3. View real-time order book
4. Place buy/sell orders using the form
5. Watch trades execute in real-time

### Via API

**Submit Order:**
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTC-USD",
    "side": "buy",
    "type": "limit",
    "quantity": 10,
    "price": 50000.00,
    "user_id": "user123"
  }'
```

**Get Order Book:**
```bash
curl http://localhost:8000/api/orderbook/BTC-USD?depth=10
```

**Get Market Stats:**
```bash
curl http://localhost:8000/api/stats/BTC-USD
```

**Cancel Order:**
```bash
curl -X DELETE http://localhost:8000/api/orders/BTC-USD/123
```

### Via WebSocket (JavaScript)

```javascript
import { io } from 'socket.io-client';

const socket = io('http://localhost:8000');

// Subscribe to symbol
socket.emit('subscribe', { symbol: 'BTC-USD' });

// Listen for order book updates
socket.on('orderbook_update', (data) => {
  console.log('Order book:', data);
});

// Listen for trades
socket.on('trade', (data) => {
  console.log('New trade:', data);
});

// Submit order via WebSocket
socket.emit('submit_order_ws', {
  symbol: 'BTC-USD',
  side: 'buy',
  type: 'limit',
  quantity: 10,
  price: 50000.00,
  user_id: 'user123'
});
```

## Features to Try

1. **Real-Time Market Data**: Watch the order book update live as the market maker places orders

2. **Order Matching**: Place crossing orders and see them match instantly

3. **Market vs Limit Orders**: 
   - Limit orders rest in the book
   - Market orders execute immediately at best available prices

4. **Price-Time Priority**: Orders at the same price fill in FIFO order

5. **Partial Fills**: Large orders match against multiple smaller orders

6. **Market Maker Bot**: Automatically provides liquidity with bid/ask spreads

## Configuration

Edit `backend/config.py` to customize:

```python
# Engine Settings
DEFAULT_SYMBOLS = ["BTC-USD", "ETH-USD", "SOL-USD"]
MAX_ORDER_BOOK_DEPTH = 20

# Market Maker
ENABLE_MARKET_MAKER = True
MARKET_MAKER_SPREAD_BPS = 10  # 0.1% spread
```

## Troubleshooting

### Backend won't start
- Check PostgreSQL and Redis are running: `docker-compose ps`
- Check port 8000 is not in use: `netstat -ano | findstr :8000` (Windows)

### Frontend won't connect
- Verify backend is running: http://localhost:8000/health
- Check CORS settings in `backend/config.py`

### No trades appearing
- Market maker enabled? Check `config.py`
- WebSocket connected? Check browser console for errors

### Database errors
- Reset database: `docker-compose down -v && docker-compose up -d`

## Stop Services

```bash
# Stop all Docker services
docker-compose down

# Stop and remove volumes (complete reset)
docker-compose down -v
```

## Next Steps

1. Read the [Architecture Documentation](docs/architecture.md)
2. Explore the [API Reference](http://localhost:8000/docs)
3. Run the [Benchmarks](backend/benchmarks/)
4. Customize for your use case

## Performance Tips

For maximum performance:
1. Disable DEBUG mode in production
2. Use connection pooling for PostgreSQL
3. Enable Redis persistence for reliability
4. Run behind nginx for load balancing
5. Scale horizontally with multiple instances

## Support

- 📖 Documentation: See `/docs` folder
- 🐛 Issues: Check logs with `docker-compose logs`
- 💡 Examples: See `/examples` folder (coming soon)

---

**Happy Trading! 🚀📈**
