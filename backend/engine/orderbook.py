"""
High-performance order book implementation using heaps.

Price-time priority (FIFO):
- Best price first
- At same price, oldest order first (FIFO)

Complexity:
- Insert: O(log N)
- Match: O(1) per fill
- Cancel: O(1) lazy deletion
- Get depth: O(K) where K = depth levels
"""
import heapq
import itertools
from typing import Optional
from collections import deque
from datetime import datetime

from .order import Order, OrderSide, OrderType, Trade, MatchResult, PriceLevel, STPMode


class OrderBook:
    """
    Double-sided order book with price-time priority.
    
    Bids (buy orders): Max heap by price, then FIFO
    Asks (sell orders): Min heap by price, then FIFO
    """
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        
        # Heaps for each side
        # Format: (price_key, sequence, order)
        # - Bids: negative price for max heap behavior
        # - Asks: positive price for min heap behavior
        self.bids: list[tuple[int, int, Order]] = []
        self.asks: list[tuple[int, int, Order]] = []
        
        # Order lookup index for O(1) cancellation
        self.orders: dict[int, Order] = {}
        
        # Sequence counter for FIFO at same price
        self.sequence = itertools.count()
        
        # Trade ID generator
        self.trade_sequence = itertools.count(1)
        
        # Statistics
        self.total_trades = 0
        self.total_volume = 0
        self.last_price: Optional[int] = None
    
    def submit_order(self, order: Order) -> MatchResult:
        """
        Submit a new order to the book.
        
        Process:
        1. Try to match against opposite side
        2. If limit order with remaining quantity, add to book
        3. If market order with remaining quantity, reject remainder
        
        Args:
            order: Order to submit
            
        Returns:
            MatchResult with trades and final order state
        """
        result = MatchResult(order=order)
        
        # Determine which side to match against
        is_buy = order.is_buy()
        opposite_book = self.asks if is_buy else self.bids
        
        # Match while prices cross and quantity remains
        while order.remaining_quantity > 0 and opposite_book:
            # Peek at best price
            best_entry = opposite_book[0]
            best_order = best_entry[2]
            
            # Skip cancelled orders (lazy deletion)
            if not best_order.active:
                heapq.heappop(opposite_book)
                continue
            
            # Check if prices cross
            if not self._prices_cross(order, best_order):
                break
            
            # Check self-trade prevention
            if order.user_id == best_order.user_id and order.stp_mode != STPMode.NONE:
                stp_cancelled = self._handle_self_trade(order, best_order, result)
                if stp_cancelled:
                    continue
                break
            
            # Execute trade at resting order's price (price-time priority)
            trade_qty = min(order.remaining_quantity, best_order.remaining_quantity)
            trade_price = best_order.price  # Always use resting order's price
            
            # Create trade record
            trade = Trade(
                trade_id=next(self.trade_sequence),
                symbol=self.symbol,
                buy_order_id=order.order_id if is_buy else best_order.order_id,
                sell_order_id=best_order.order_id if is_buy else order.order_id,
                price=trade_price,
                quantity=trade_qty,
                timestamp=datetime.utcnow(),
                maker_order_id=best_order.order_id,
                taker_order_id=order.order_id
            )
            
            # Update order quantities
            order.fill(trade_qty)
            best_order.fill(trade_qty)
            
            # Remove fully filled resting order
            if best_order.remaining_quantity <= 0:
                heapq.heappop(opposite_book)
                del self.orders[best_order.order_id]
            
            # Update statistics
            self.total_trades += 1
            self.total_volume += trade_qty
            self.last_price = trade_price
            
            result.trades.append(trade)
        
        # Add remaining limit order to book
        if order.remaining_quantity > 0 and not order.is_market_order():
            # Only limit orders rest in the book
            self._add_to_book(order)
        elif order.is_market_order() and order.remaining_quantity > 0:
            # Market order remainder is dropped (not added to book)
            order.cancel()
        
        return result
    
    def cancel_order(self, order_id: int) -> Optional[Order]:
        """
        Cancel an order using lazy deletion.
        
        Instead of searching the heap, we mark the order as cancelled.
        It will be removed when reached during matching.
        
        Args:
            order_id: ID of order to cancel
            
        Returns:
            Cancelled order if found, None otherwise
        """
        order = self.orders.get(order_id)
        if not order or not order.active:
            return None
        
        order.cancel()
        del self.orders[order_id]
        return order
    
    def get_order(self, order_id: int) -> Optional[Order]:
        """Get order by ID"""
        return self.orders.get(order_id)
    
    def get_depth(self, levels: int = 10) -> dict:
        """
        Get L2 market depth (aggregated price levels).
        
        Args:
            levels: Number of price levels to return per side
            
        Returns:
            Dict with 'bids' and 'asks' price levels
        """
        return {
            "symbol": self.symbol,
            "bids": self._aggregate_side(self.bids, levels, is_bid=True),
            "asks": self._aggregate_side(self.asks, levels, is_bid=False),
            "last_price": self.last_price / 100 if self.last_price else None,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_spread(self) -> Optional[dict]:
        """Get bid-ask spread"""
        best_bid = self._get_best_price(self.bids, is_bid=True)
        best_ask = self._get_best_price(self.asks, is_bid=False)
        
        if best_bid is None or best_ask is None:
            return None
        
        return {
            "bid": best_bid / 100,
            "ask": best_ask / 100,
            "spread": (best_ask - best_bid) / 100,
            "spread_bps": int((best_ask - best_bid) / best_bid * 10000) if best_bid > 0 else None
        }
    
    def get_stats(self) -> dict:
        """Get order book statistics"""
        return {
            "symbol": self.symbol,
            "total_trades": self.total_trades,
            "total_volume": self.total_volume,
            "last_price": self.last_price / 100 if self.last_price else None,
            "bid_levels": len(set(e[0] for e in self.bids if e[2].active)),
            "ask_levels": len(set(e[0] for e in self.asks if e[2].active)),
            "total_orders": len(self.orders),
            "spread": self.get_spread()
        }
    
    def _add_to_book(self, order: Order) -> None:
        """
        Add order to the appropriate side of the book.
        
        Args:
            order: Order to add
        """
        seq = next(self.sequence)
        
        if order.is_buy():
            # Bids: negative price for max heap (highest price first)
            price_key = -order.price
            heapq.heappush(self.bids, (price_key, seq, order))
        else:
            # Asks: positive price for min heap (lowest price first)
            price_key = order.price
            heapq.heappush(self.asks, (price_key, seq, order))
        
        # Add to lookup index
        self.orders[order.order_id] = order
    
    def _prices_cross(self, incoming: Order, resting: Order) -> bool:
        """
        Check if incoming order price crosses with resting order.
        
        For buy orders: willing to pay >= asking price
        For sell orders: willing to accept <= bidding price
        Market orders always cross.
        
        Args:
            incoming: New order
            resting: Order already in book
            
        Returns:
            True if prices cross (trade should occur)
        """
        # Market orders always cross
        if incoming.is_market_order():
            return True
        
        if incoming.is_buy():
            # Buy crosses if bid >= ask
            return incoming.price >= resting.price
        else:
            # Sell crosses if ask <= bid
            return incoming.price <= resting.price
    
    def _handle_self_trade(self, incoming: Order, resting: Order, result: MatchResult) -> bool:
        """
        Handle self-trade prevention.
        
        Args:
            incoming: New order
            resting: Order in book
            result: Match result to update
            
        Returns:
            True if resting order was cancelled and should be skipped
        """
        if incoming.stp_mode == STPMode.CANCEL_RESTING:
            # Cancel the resting order
            resting.cancel()
            del self.orders[resting.order_id]
            result.cancelled_orders.append(resting.order_id)
            return True
        
        elif incoming.stp_mode == STPMode.CANCEL_INCOMING:
            # Cancel the incoming order
            incoming.cancel()
            return False
        
        elif incoming.stp_mode == STPMode.CANCEL_BOTH:
            # Cancel both orders
            resting.cancel()
            incoming.cancel()
            del self.orders[resting.order_id]
            result.cancelled_orders.append(resting.order_id)
            return False
        
        return False
    
    def _aggregate_side(self, heap: list, levels: int, is_bid: bool) -> list[dict]:
        """
        Aggregate orders into price levels for L2 depth.
        
        Args:
            heap: Order heap (bids or asks)
            levels: Number of levels to return
            is_bid: True for bids, False for asks
            
        Returns:
            List of price levels with aggregated quantities
        """
        price_levels = {}
        
        for price_key, seq, order in heap:
            if not order.active:
                continue
            
            # Convert price key back to actual price
            price = -price_key if is_bid else price_key
            
            if price not in price_levels:
                price_levels[price] = {"quantity": 0, "count": 0}
            
            price_levels[price]["quantity"] += order.remaining_quantity
            price_levels[price]["count"] += 1
        
        # Sort and limit to requested levels
        sorted_prices = sorted(price_levels.keys(), reverse=is_bid)[:levels]
        
        return [
            {
                "price": price / 100,
                "quantity": price_levels[price]["quantity"],
                "orders": price_levels[price]["count"]
            }
            for price in sorted_prices
        ]
    
    def _get_best_price(self, heap: list, is_bid: bool) -> Optional[int]:
        """Get best price from a side, skipping cancelled orders"""
        for price_key, seq, order in heap:
            if order.active:
                return -price_key if is_bid else price_key
        return None
    
    def clear(self) -> None:
        """Clear all orders from the book"""
        self.bids.clear()
        self.asks.clear()
        self.orders.clear()
        self.total_trades = 0
        self.total_volume = 0
        self.last_price = None
