"""
Large dataset generator for realistic market simulation.

Generates thousands of orders to simulate real trading activity.
"""
import random
import time
import sys
from datetime import datetime, timedelta

from engine.matching_engine import MatchingEngine
from engine.order import OrderSide, OrderType


class DatasetGenerator:
    """Generate large realistic trading datasets"""
    
    def __init__(self, engine: MatchingEngine):
        self.engine = engine
        self.user_pool = [f"user_{i}" for i in range(1, 101)]  # 100 users
        
        # Realistic price ranges for different asset types
        self.price_configs = {
            "BTC-USD": {"base": 50000, "variance": 2500, "size_range": (1, 10)},
            "ETH-USD": {"base": 3000, "variance": 150, "size_range": (5, 50)},
            "SOL-USD": {"base": 100, "variance": 10, "size_range": (10, 100)},
            "AAPL": {"base": 175, "variance": 5, "size_range": (10, 100)},
            "GOOGL": {"base": 140, "variance": 5, "size_range": (10, 100)},
            "MSFT": {"base": 380, "variance": 10, "size_range": (10, 100)},
            "TSLA": {"base": 250, "variance": 15, "size_range": (5, 50)},
            "AMZN": {"base": 165, "variance": 8, "size_range": (10, 100)},
            "META": {"base": 480, "variance": 20, "size_range": (5, 50)},
            "NVDA": {"base": 875, "variance": 40, "size_range": (5, 25)},
        }
    
    def generate_realistic_order(self, symbol: str):
        """Generate a single realistic order"""
        config = self.price_configs.get(symbol, {"base": 100, "variance": 10, "size_range": (1, 10)})
        
        side = random.choice([OrderSide.BUY, OrderSide.SELL])
        
        # 75% limit orders, 25% market orders
        if random.random() < 0.75:
            order_type = OrderType.LIMIT
            # Price around base with some variance
            base_price = config["base"]
            variance = config["variance"]
            
            # Add slight bias to create spread
            if side == OrderSide.BUY:
                price_cents = int((base_price + random.uniform(-variance, variance * 0.3)) * 100)
            else:
                price_cents = int((base_price + random.uniform(-variance * 0.3, variance)) * 100)
        else:
            order_type = OrderType.MARKET
            price_cents = None
        
        # Random quantity
        size_range = config["size_range"]
        quantity = random.randint(*size_range)
        
        # Random user
        user_id = random.choice(self.user_pool)
        
        return symbol, side, order_type, quantity, price_cents, user_id
    
    def populate_initial_book(self, symbol: str, levels: int = 10, orders_per_level: int = 5):
        """
        Populate order book with initial liquidity.
        
        Args:
            symbol: Trading symbol
            levels: Number of price levels per side
            orders_per_level: Orders at each price level
        """
        config = self.price_configs.get(symbol, {"base": 100, "variance": 10, "size_range": (1, 10)})
        base_price = config["base"]
        tick_size = max(base_price * 0.001, 0.01)  # 0.1% or $0.01 minimum
        
        print(f"  Populating {symbol} with {levels} levels, {orders_per_level} orders per level...")
        
        # Create bid ladder
        for level in range(levels):
            bid_price = int((base_price - tick_size * (level + 1)) * 100)
            for _ in range(orders_per_level):
                quantity = random.randint(*config["size_range"])
                user_id = random.choice(self.user_pool)
                self.engine.submit_order(symbol, OrderSide.BUY, OrderType.LIMIT, 
                                       quantity, bid_price, user_id)
        
        # Create ask ladder
        for level in range(levels):
            ask_price = int((base_price + tick_size * (level + 1)) * 100)
            for _ in range(orders_per_level):
                quantity = random.randint(*config["size_range"])
                user_id = random.choice(self.user_pool)
                self.engine.submit_order(symbol, OrderSide.SELL, OrderType.LIMIT, 
                                       quantity, ask_price, user_id)
    
    def generate_trading_session(self, symbol: str, num_orders: int = 1000, 
                                 print_interval: int = 100):
        """
        Generate a realistic trading session with continuous order flow.
        
        Args:
            symbol: Trading symbol
            num_orders: Number of orders to generate
            print_interval: Print progress every N orders
        """
        print(f"\n  Generating {num_orders:,} orders for {symbol}...")
        
        trades_count = 0
        start_time = time.time()
        
        for i in range(num_orders):
            sym, side, otype, qty, price, user = self.generate_realistic_order(symbol)
            result = self.engine.submit_order(sym, side, otype, qty, price, user)
            trades_count += len(result.trades)
            
            if (i + 1) % print_interval == 0:
                elapsed = time.time() - start_time
                ops_per_sec = (i + 1) / elapsed
                print(f"    Progress: {i+1:,}/{num_orders:,} orders "
                      f"({ops_per_sec:,.0f} ops/s, {trades_count:,} trades)")
        
        elapsed = time.time() - start_time
        return trades_count, elapsed
    
    def generate_large_dataset(self, orders_per_symbol: int = 10000):
        """
        Generate a large dataset across all symbols.
        
        Args:
            orders_per_symbol: Number of orders per symbol
        """
        print("\n" + "="*70)
        print("LARGE DATASET GENERATION")
        print("="*70)
        
        total_start = time.time()
        total_orders = 0
        total_trades = 0
        
        symbols = self.engine.get_all_symbols()
        print(f"\nGenerating data for {len(symbols)} symbols...")
        print(f"Orders per symbol: {orders_per_symbol:,}")
        print(f"Total orders: {orders_per_symbol * len(symbols):,}")
        
        for symbol in symbols:
            print(f"\n{'='*70}")
            print(f"Symbol: {symbol}")
            print(f"{'='*70}")
            
            # Populate initial order book
            self.populate_initial_book(symbol, levels=20, orders_per_level=10)
            
            # Generate trading session
            trades, elapsed = self.generate_trading_session(symbol, orders_per_symbol)
            
            total_orders += orders_per_symbol
            total_trades += trades
            
            # Show stats
            stats = self.engine.get_symbol_stats(symbol)
            spread = self.engine.get_spread(symbol)
            
            print(f"\n  Statistics:")
            print(f"    Total trades: {stats['total_trades']:,}")
            print(f"    Total volume: {stats['total_volume']:,}")
            print(f"    Last price: ${stats['last_price']:.2f}" if stats['last_price'] else "    Last price: N/A")
            print(f"    Active orders: {stats['total_orders']:,}")
            if spread:
                print(f"    Spread: ${spread['spread']:.2f} ({spread['spread_bps']} bps)")
        
        total_elapsed = time.time() - total_start
        
        print(f"\n{'='*70}")
        print("DATASET GENERATION COMPLETE")
        print(f"{'='*70}")
        print(f"\nSummary:")
        print(f"  Total symbols: {len(symbols)}")
        print(f"  Total orders processed: {total_orders:,}")
        print(f"  Total trades executed: {total_trades:,}")
        print(f"  Total time: {total_elapsed:.2f}s")
        print(f"  Overall throughput: {total_orders / total_elapsed:,.0f} orders/sec")
        print(f"  Trade rate: {total_trades / total_elapsed:,.0f} trades/sec")
        
        # Engine stats
        engine_stats = self.engine.get_engine_stats()
        print(f"\nEngine Statistics:")
        print(f"  Total orders: {engine_stats['total_orders']:,}")
        print(f"  Total trades: {engine_stats['total_trades']:,}")
        print(f"  Orders/second: {engine_stats['orders_per_second']:,.0f}")
        
        return engine_stats


def main():
    """Generate dataset and keep engine running"""
    print("\n" + "="*70)
    print("ENHANCED STOCK EXCHANGE - DATASET GENERATOR")
    print("="*70)
    
    # Initialize engine with more symbols
    symbols = ["BTC-USD", "ETH-USD", "SOL-USD", "AAPL", "GOOGL", 
               "MSFT", "TSLA", "AMZN", "META", "NVDA"]
    
    engine = MatchingEngine(symbols=symbols)
    generator = DatasetGenerator(engine)
    
    # Ask user for dataset size
    print("\nDataset Size Options:")
    print("1. Small (1,000 orders per symbol = 10,000 total)")
    print("2. Medium (5,000 orders per symbol = 50,000 total)")
    print("3. Large (10,000 orders per symbol = 100,000 total)")
    print("4. Extra Large (50,000 orders per symbol = 500,000 total)")
    print("5. Massive (100,000 orders per symbol = 1,000,000 total)")
    
    choice = input("\nSelect option (1-5) [default: 3]: ").strip() or "3"
    
    size_map = {
        "1": 1000,
        "2": 5000,
        "3": 10000,
        "4": 50000,
        "5": 100000
    }
    
    orders_per_symbol = size_map.get(choice, 10000)
    
    # Generate dataset
    stats = generator.generate_large_dataset(orders_per_symbol)
    
    print("\n" + "="*70)
    print("Dataset generation complete!")
    print("The matching engine is populated and ready.")
    print("="*70)
    
    return engine


if __name__ == "__main__":
    engine = main()
    
    print("\nPress Ctrl+C to exit...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nExiting...")
