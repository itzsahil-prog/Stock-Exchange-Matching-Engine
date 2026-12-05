"""
Unit tests for the matching engine.
"""
import pytest
from datetime import datetime

from engine.matching_engine import MatchingEngine, ReferenceEngine
from engine.order import OrderSide, OrderType, OrderStatus


class TestOrderBook:
    """Test order book operations"""
    
    def setup_method(self):
        """Setup test engine"""
        self.engine = MatchingEngine(symbols=["TEST"])
    
    def test_simple_limit_order(self):
        """Test adding a limit order to empty book"""
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,  # $100.00
            user_id="user1"
        )
        
        assert result.order.order_id == 1
        assert result.order.status == OrderStatus.NEW
        assert result.order.remaining_quantity == 100
        assert len(result.trades) == 0
        assert result.resting
    
    def test_immediate_match(self):
        """Test immediate match between buy and sell"""
        # Place resting buy order
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,
            user_id="user1"
        )
        
        # Place matching sell order
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,
            user_id="user2"
        )
        
        assert len(result.trades) == 1
        assert result.trades[0].quantity == 100
        assert result.trades[0].price == 10000  # Resting order price
        assert result.order.status == OrderStatus.FILLED
        assert result.fully_filled
    
    def test_partial_fill(self):
        """Test partial order fill"""
        # Place resting buy order
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10000,
            user_id="user1"
        )
        
        # Place larger sell order
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,
            user_id="user2"
        )
        
        assert len(result.trades) == 1
        assert result.trades[0].quantity == 50
        assert result.order.filled_quantity == 50
        assert result.order.remaining_quantity == 50
        assert result.order.status == OrderStatus.PARTIAL
        assert result.resting
    
    def test_market_order_buy(self):
        """Test market buy order"""
        # Place resting sell orders
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10000,
            user_id="user1"
        )
        
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10100,
            user_id="user1"
        )
        
        # Place market buy order
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=75,
            price=None,
            user_id="user2"
        )
        
        assert len(result.trades) == 2
        assert result.trades[0].price == 10000  # First level
        assert result.trades[1].price == 10100  # Second level
        assert result.order.filled_quantity == 75
        assert result.order.status == OrderStatus.FILLED
    
    def test_market_order_unfilled_dropped(self):
        """Test that unfilled market order quantity is dropped"""
        # Place small resting sell order
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10000,
            user_id="user1"
        )
        
        # Place larger market buy order
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=100,
            price=None,
            user_id="user2"
        )
        
        assert result.order.filled_quantity == 50
        assert result.order.status == OrderStatus.CANCELLED  # Remainder dropped
        assert not result.resting
    
    def test_price_time_priority(self):
        """Test FIFO at same price level"""
        # Place two buy orders at same price
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10000,
            user_id="user1"
        )
        
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10000,
            user_id="user2"
        )
        
        # Place sell order
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=10000,
            user_id="user3"
        )
        
        # Should match with first buy order (order_id=1)
        assert result.trades[0].buy_order_id == 1
    
    def test_order_cancellation(self):
        """Test order cancellation"""
        # Place order
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,
            user_id="user1"
        )
        
        order_id = result.order.order_id
        
        # Cancel it
        cancelled = self.engine.cancel_order("TEST", order_id)
        
        assert cancelled is not None
        assert cancelled.status == OrderStatus.CANCELLED
        assert not cancelled.active
        
        # Try to get it
        order = self.engine.get_order("TEST", order_id)
        assert order is None  # Should be removed from index
    
    def test_price_crossing(self):
        """Test that orders match when prices cross"""
        # Place buy at $100
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,
            user_id="user1"
        )
        
        # Place sell at $99 (crosses)
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=9900,
            user_id="user2"
        )
        
        assert len(result.trades) == 1
        assert result.trades[0].price == 10000  # Resting order price
    
    def test_no_crossing(self):
        """Test that orders don't match when prices don't cross"""
        # Place buy at $100
        self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10000,
            user_id="user1"
        )
        
        # Place sell at $101 (doesn't cross)
        result = self.engine.submit_order(
            symbol="TEST",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=10100,
            user_id="user2"
        )
        
        assert len(result.trades) == 0
        assert result.resting
    
    def test_orderbook_depth(self):
        """Test L2 order book depth generation"""
        # Place multiple orders
        self.engine.submit_order("TEST", OrderSide.BUY, OrderType.LIMIT, 100, 10000, "user1")
        self.engine.submit_order("TEST", OrderSide.BUY, OrderType.LIMIT, 50, 10000, "user2")
        self.engine.submit_order("TEST", OrderSide.BUY, OrderType.LIMIT, 75, 9900, "user3")
        
        self.engine.submit_order("TEST", OrderSide.SELL, OrderType.LIMIT, 100, 10100, "user4")
        self.engine.submit_order("TEST", OrderSide.SELL, OrderType.LIMIT, 50, 10200, "user5")
        
        depth = self.engine.get_orderbook("TEST", depth=10)
        
        assert len(depth['bids']) == 2
        assert len(depth['asks']) == 2
        
        # Best bid at $100
        assert depth['bids'][0]['price'] == 100.0
        assert depth['bids'][0]['quantity'] == 150  # Aggregated
        assert depth['bids'][0]['orders'] == 2
        
        # Best ask at $101
        assert depth['asks'][0]['price'] == 101.0
        assert depth['asks'][0]['quantity'] == 100


class TestCorrectnessValidation:
    """Test matching engine correctness against reference implementation"""
    
    def test_simple_sequence(self):
        """Test a simple order sequence"""
        engine = MatchingEngine(symbols=["TEST"])
        ref = ReferenceEngine()
        
        orders = [
            (OrderSide.BUY, OrderType.LIMIT, 100, 10000),
            (OrderSide.SELL, OrderType.LIMIT, 50, 10000),
            (OrderSide.BUY, OrderType.LIMIT, 50, 10100),
        ]
        
        for side, otype, qty, price in orders:
            # Test engine
            result = engine.submit_order("TEST", side, otype, qty, price, "user1")
            
            # Reference engine
            ref_order, ref_trades = ref.submit_order(side, otype, qty, price)
            
            # Compare results
            assert result.order.filled_quantity == ref_order.filled_quantity
            assert result.order.remaining_quantity == ref_order.remaining_quantity
            assert len(result.trades) == len(ref_trades)
    
    def test_market_orders(self):
        """Test market order execution"""
        engine = MatchingEngine(symbols=["TEST"])
        ref = ReferenceEngine()
        
        # Setup resting orders
        setup = [
            (OrderSide.SELL, OrderType.LIMIT, 50, 10000),
            (OrderSide.SELL, OrderType.LIMIT, 50, 10100),
        ]
        
        for side, otype, qty, price in setup:
            engine.submit_order("TEST", side, otype, qty, price, "user1")
            ref.submit_order(side, otype, qty, price)
        
        # Submit market buy
        result = engine.submit_order("TEST", OrderSide.BUY, OrderType.MARKET, 75, None, "user2")
        ref_order, ref_trades = ref.submit_order(OrderSide.BUY, OrderType.MARKET, 75, None)
        
        assert result.order.filled_quantity == ref_order.filled_quantity
        assert len(result.trades) == len(ref_trades)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
