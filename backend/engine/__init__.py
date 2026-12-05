"""
Enhanced Stock Exchange Matching Engine

A high-performance order matching engine with:
- Price-time priority (FIFO) matching
- Heap-based order book O(log N) operations
- Multiple order types (market, limit)
- Real-time WebSocket streaming
- Self-trade prevention
"""

__version__ = "1.0.0"

from .order import Order, OrderSide, OrderType, OrderStatus, Trade, MatchResult
from .orderbook import OrderBook
from .matching_engine import MatchingEngine

__all__ = [
    "Order",
    "OrderSide",
    "OrderType",
    "OrderStatus",
    "Trade",
    "MatchResult",
    "OrderBook",
    "MatchingEngine",
]
