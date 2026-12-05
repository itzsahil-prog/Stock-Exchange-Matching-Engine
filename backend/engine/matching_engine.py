"""
Main matching engine coordinating multiple order books.
"""
from typing import Optional, Dict
from datetime import datetime
import itertools

from .order import Order, OrderSide, OrderType, OrderStatus, STPMode, MatchResult
from .orderbook import OrderBook


class MatchingEngine:
    """
    Multi-symbol matching engine managing order books for multiple trading pairs.
    
    Features:
    - Thread-safe order processing (single-threaded by design for determinism)
    - Multiple symbol support
    - Order ID generation
    - Statistics aggregation
    """
    
    def __init__(self, symbols: list[str] = None):
        """
        Initialize matching engine.
        
        Args:
            symbols: List of trading pair symbols (e.g., ['BTC-USD', 'ETH-USD'])
        """
        # Order books by symbol
        self.books: Dict[str, OrderBook] = {}
        
        # Initialize books for provided symbols
        if symbols:
            for symbol in symbols:
                self.books[symbol] = OrderBook(symbol)
        
        # Global order ID generator
        self.order_id_sequence = itertools.count(1)
        
        # Engine statistics
        self.total_orders = 0
        self.total_trades = 0
        self.start_time = datetime.utcnow()
    
    def add_symbol(self, symbol: str) -> None:
        """
        Add a new trading pair.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTC-USD')
        """
        if symbol not in self.books:
            self.books[symbol] = OrderBook(symbol)
    
    def remove_symbol(self, symbol: str) -> bool:
        """
        Remove a trading pair.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            True if removed, False if not found
        """
        if symbol in self.books:
            del self.books[symbol]
            return True
        return False
    
    def submit_order(
        self,
        symbol: str,
        side: OrderSide,
        order_type: OrderType,
        quantity: int,
        price: Optional[int],
        user_id: str,
        stp_mode: STPMode = STPMode.NONE
    ) -> MatchResult:
        """
        Submit a new order to the matching engine.
        
        Args:
            symbol: Trading pair symbol
            side: Buy or sell
            order_type: Market or limit
            quantity: Order quantity
            price: Price in cents (None for market orders)
            user_id: User identifier
            stp_mode: Self-trade prevention mode
            
        Returns:
            MatchResult with trades and order status
            
        Raises:
            ValueError: If symbol doesn't exist or invalid parameters
        """
        # Validate symbol
        if symbol not in self.books:
            raise ValueError(f"Unknown symbol: {symbol}")
        
        # Validate parameters
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        if order_type == OrderType.LIMIT and (price is None or price <= 0):
            raise ValueError("Limit orders require positive price")
        
        if order_type == OrderType.MARKET and price is not None:
            # Market orders should not have price
            price = None
        
        # Create order
        order = Order(
            order_id=next(self.order_id_sequence),
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            stp_mode=stp_mode
        )
        
        # Submit to order book
        book = self.books[symbol]
        result = book.submit_order(order)
        
        # Update statistics
        self.total_orders += 1
        self.total_trades += len(result.trades)
        
        return result
    
    def cancel_order(self, symbol: str, order_id: int) -> Optional[Order]:
        """
        Cancel an existing order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
            
        Returns:
            Cancelled order if found, None otherwise
        """
        if symbol not in self.books:
            return None
        
        return self.books[symbol].cancel_order(order_id)
    
    def get_order(self, symbol: str, order_id: int) -> Optional[Order]:
        """
        Get order details.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Order if found, None otherwise
        """
        if symbol not in self.books:
            return None
        
        return self.books[symbol].get_order(order_id)
    
    def get_orderbook(self, symbol: str, depth: int = 10) -> Optional[dict]:
        """
        Get L2 order book depth.
        
        Args:
            symbol: Trading pair symbol
            depth: Number of price levels per side
            
        Returns:
            Order book depth or None if symbol doesn't exist
        """
        if symbol not in self.books:
            return None
        
        return self.books[symbol].get_depth(depth)
    
    def get_spread(self, symbol: str) -> Optional[dict]:
        """
        Get bid-ask spread.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Spread information or None if symbol doesn't exist
        """
        if symbol not in self.books:
            return None
        
        return self.books[symbol].get_spread()
    
    def get_symbol_stats(self, symbol: str) -> Optional[dict]:
        """
        Get statistics for a specific symbol.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Symbol statistics or None if symbol doesn't exist
        """
        if symbol not in self.books:
            return None
        
        return self.books[symbol].get_stats()
    
    def get_engine_stats(self) -> dict:
        """
        Get overall engine statistics.
        
        Returns:
            Dict with engine-wide statistics
        """
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        
        return {
            "total_symbols": len(self.books),
            "total_orders": self.total_orders,
            "total_trades": self.total_trades,
            "uptime_seconds": uptime,
            "orders_per_second": self.total_orders / uptime if uptime > 0 else 0,
            "symbols": list(self.books.keys())
        }
    
    def get_all_symbols(self) -> list[str]:
        """Get list of all trading pair symbols"""
        return list(self.books.keys())
    
    def clear_symbol(self, symbol: str) -> bool:
        """
        Clear all orders from a symbol's order book.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            True if cleared, False if symbol doesn't exist
        """
        if symbol not in self.books:
            return False
        
        self.books[symbol].clear()
        return True
    
    def reset(self) -> None:
        """Reset entire engine (clear all books and statistics)"""
        for book in self.books.values():
            book.clear()
        
        self.total_orders = 0
        self.total_trades = 0
        self.start_time = datetime.utcnow()


class ReferenceEngine:
    """
    Simple brute-force matching engine for correctness validation.
    
    This engine uses a naive O(N) approach but is obviously correct.
    Used to verify the optimized heap-based engine produces identical results.
    """
    
    def __init__(self):
        self.orders: list[Order] = []
        self.trades: list = []
        self.order_id_sequence = itertools.count(1)
    
    def submit_order(
        self,
        side: OrderSide,
        order_type: OrderType,
        quantity: int,
        price: Optional[int],
        user_id: str = "test"
    ) -> tuple[Order, list]:
        """Submit order and return (order, trades)"""
        order = Order(
            order_id=next(self.order_id_sequence),
            symbol="TEST",
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            user_id=user_id,
            timestamp=datetime.utcnow()
        )
        
        trades = []
        
        # Try to match with existing orders
        while order.remaining_quantity > 0:
            matched = False
            
            for resting in self.orders[:]:
                if not resting.active:
                    continue
                
                # Check if opposite sides
                if resting.side == order.side:
                    continue
                
                # Check if prices cross
                if not self._prices_cross(order, resting):
                    continue
                
                # Execute trade
                trade_qty = min(order.remaining_quantity, resting.remaining_quantity)
                trade_price = resting.price
                
                order.fill(trade_qty)
                resting.fill(trade_qty)
                
                trades.append({
                    "price": trade_price,
                    "quantity": trade_qty
                })
                
                if not resting.active:
                    self.orders.remove(resting)
                
                matched = True
                break
            
            if not matched:
                break
        
        # Add to book if limit order with remaining quantity
        if order.remaining_quantity > 0 and not order.is_market_order():
            self.orders.append(order)
        
        return order, trades
    
    def _prices_cross(self, incoming: Order, resting: Order) -> bool:
        """Check if prices cross"""
        if incoming.is_market_order():
            return True
        
        if incoming.is_buy():
            return incoming.price >= resting.price
        else:
            return incoming.price <= resting.price
    
    def get_orders(self) -> list[Order]:
        """Get all active orders"""
        return [o for o in self.orders if o.active]
