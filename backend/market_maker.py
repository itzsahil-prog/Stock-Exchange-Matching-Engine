"""
Automated market maker bot for providing liquidity.
"""
import asyncio
import random
from typing import List
from datetime import datetime
import logging

from engine.matching_engine import MatchingEngine
from engine.order import OrderSide, OrderType
from broadcast import BroadcastManager

logger = logging.getLogger(__name__)


class MarketMaker:
    """
    Automated market maker that provides liquidity by continuously placing
    buy and sell orders around a reference price.
    
    Features:
    - Maintains bid-ask spread
    - Random walk price movement
    - Configurable order sizes and spreads
    - Prevents self-trading
    """
    
    def __init__(
        self,
        engine: MatchingEngine,
        broadcast: BroadcastManager,
        symbols: List[str],
        spread_bps: int = 10,
        interval: float = 1.0
    ):
        """
        Initialize market maker.
        
        Args:
            engine: Matching engine instance
            broadcast: Broadcast manager for updates
            symbols: List of symbols to provide liquidity for
            spread_bps: Spread in basis points (default: 10 = 0.1%)
            interval: Time between order placements in seconds
        """
        self.engine = engine
        self.broadcast = broadcast
        self.symbols = symbols
        self.spread_bps = spread_bps
        self.interval = interval
        self.running = False
        
        # Reference prices for each symbol (in cents)
        self.reference_prices = {
            "BTC-USD": 5000000,  # $50,000
            "ETH-USD": 300000,   # $3,000
            "SOL-USD": 10000,    # $100
            "AAPL": 17500,       # $175
            "GOOGL": 14000       # $140
        }
        
        # Order size ranges
        self.size_ranges = {
            "BTC-USD": (1, 5),
            "ETH-USD": (5, 20),
            "SOL-USD": (10, 50),
            "AAPL": (10, 100),
            "GOOGL": (10, 100)
        }
    
    async def run(self):
        """Start the market maker loop"""
        self.running = True
        logger.info(f"Market maker started for symbols: {self.symbols}")
        
        while self.running:
            try:
                for symbol in self.symbols:
                    await self._place_orders(symbol)
                
                await asyncio.sleep(self.interval)
            
            except Exception as e:
                logger.error(f"Market maker error: {e}", exc_info=True)
                await asyncio.sleep(1.0)
    
    def stop(self):
        """Stop the market maker"""
        self.running = False
        logger.info("Market maker stopped")
    
    async def _place_orders(self, symbol: str):
        """
        Place buy and sell orders for a symbol.
        
        Args:
            symbol: Trading pair symbol
        """
        # Get current reference price
        ref_price = self.reference_prices.get(symbol)
        if not ref_price:
            return
        
        # Random walk: price can move up or down
        price_change_bps = random.randint(-5, 5)  # -0.05% to +0.05%
        ref_price = int(ref_price * (1 + price_change_bps / 10000))
        self.reference_prices[symbol] = ref_price
        
        # Calculate spread
        half_spread_cents = int(ref_price * self.spread_bps / 10000 / 2)
        
        bid_price = ref_price - half_spread_cents
        ask_price = ref_price + half_spread_cents
        
        # Random order sizes
        size_range = self.size_ranges.get(symbol, (1, 10))
        buy_size = random.randint(*size_range)
        sell_size = random.randint(*size_range)
        
        # Place buy order
        try:
            buy_result = self.engine.submit_order(
                symbol=symbol,
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=buy_size,
                price=bid_price,
                user_id="market_maker"
            )
            
            # Broadcast trades
            for trade in buy_result.trades:
                await self.broadcast.broadcast_trade(symbol, {
                    "trade_id": trade.trade_id,
                    "symbol": trade.symbol,
                    "price": trade.price / 100,
                    "quantity": trade.quantity,
                    "timestamp": trade.timestamp.isoformat()
                })
        
        except Exception as e:
            logger.error(f"Error placing buy order: {e}")
        
        # Place sell order
        try:
            sell_result = self.engine.submit_order(
                symbol=symbol,
                side=OrderSide.SELL,
                order_type=OrderType.LIMIT,
                quantity=sell_size,
                price=ask_price,
                user_id="market_maker"
            )
            
            # Broadcast trades
            for trade in sell_result.trades:
                await self.broadcast.broadcast_trade(symbol, {
                    "trade_id": trade.trade_id,
                    "symbol": trade.symbol,
                    "price": trade.price / 100,
                    "quantity": trade.quantity,
                    "timestamp": trade.timestamp.isoformat()
                })
        
        except Exception as e:
            logger.error(f"Error placing sell order: {e}")
        
        # Broadcast order book update
        depth = self.engine.get_orderbook(symbol, 20)
        if depth:
            await self.broadcast.broadcast_orderbook(symbol, depth)
        
        # Broadcast stats update
        stats = self.engine.get_symbol_stats(symbol)
        if stats:
            await self.broadcast.broadcast_stats(symbol, stats)
