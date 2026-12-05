"""
Benchmark matching engine throughput and latency.
"""
import time
import random
import statistics
from datetime import datetime

import sys
sys.path.append('..')

from engine.matching_engine import MatchingEngine
from engine.order import OrderSide, OrderType


def generate_random_orders(count: int, symbol: str = "TEST") -> list:
    """
    Generate random orders for benchmarking.
    
    Args:
        count: Number of orders to generate
        symbol: Trading pair symbol
        
    Returns:
        List of (symbol, side, type, quantity, price) tuples
    """
    orders = []
    base_price = 10000  # $100.00
    
    for _ in range(count):
        side = random.choice([OrderSide.BUY, OrderSide.SELL])
        
        # 80% limit orders, 20% market orders
        if random.random() < 0.8:
            order_type = OrderType.LIMIT
            # Price within +/- 5% of base
            price = base_price + random.randint(-500, 500)
        else:
            order_type = OrderType.MARKET
            price = None
        
        quantity = random.randint(1, 100)
        
        orders.append((symbol, side, order_type, quantity, price))
    
    return orders


def benchmark_throughput(order_count: int = 100000):
    """
    Benchmark order processing throughput.
    
    Args:
        order_count: Number of orders to process
    """
    print(f"\n{'='*70}")
    print(f"THROUGHPUT BENCHMARK: {order_count:,} orders")
    print(f"{'='*70}\n")
    
    # Initialize engine
    engine = MatchingEngine(symbols=["TEST"])
    
    # Generate orders
    print("Generating random orders...")
    orders = generate_random_orders(order_count)
    
    # Warm up
    print("Warming up engine...")
    for symbol, side, otype, qty, price in orders[:1000]:
        engine.submit_order(symbol, side, otype, qty, price, "user1")
    
    engine.reset()
    
    # Benchmark
    print(f"Processing {order_count:,} orders...")
    start_time = time.perf_counter()
    
    for symbol, side, otype, qty, price in orders:
        engine.submit_order(symbol, side, otype, qty, price, f"user{random.randint(1, 100)}")
    
    end_time = time.perf_counter()
    elapsed = end_time - start_time
    
    # Results
    stats = engine.get_engine_stats()
    
    print(f"\n{'Results':-^70}")
    print(f"Total orders:        {stats['total_orders']:,}")
    print(f"Total trades:        {stats['total_trades']:,}")
    print(f"Elapsed time:        {elapsed:.2f} seconds")
    print(f"Orders/second:       {stats['total_orders'] / elapsed:,.0f}")
    print(f"Trades/second:       {stats['total_trades'] / elapsed:,.0f}")
    print(f"Avg latency:         {elapsed / stats['total_orders'] * 1_000_000:.2f} μs")
    
    return elapsed, stats


def benchmark_latency(sample_count: int = 10000):
    """
    Benchmark individual order latency distribution.
    
    Args:
        sample_count: Number of orders to measure
    """
    print(f"\n{'='*70}")
    print(f"LATENCY BENCHMARK: {sample_count:,} order samples")
    print(f"{'='*70}\n")
    
    # Initialize engine
    engine = MatchingEngine(symbols=["TEST"])
    
    # Pre-populate with some orders for more realistic matching
    print("Pre-populating order book...")
    orders = generate_random_orders(1000)
    for symbol, side, otype, qty, price in orders:
        engine.submit_order(symbol, side, otype, qty, price, "user1")
    
    # Generate test orders
    print("Generating test orders...")
    test_orders = generate_random_orders(sample_count)
    
    # Measure latencies
    print(f"Measuring {sample_count:,} order latencies...")
    latencies = []
    
    for symbol, side, otype, qty, price in test_orders:
        start = time.perf_counter()
        engine.submit_order(symbol, side, otype, qty, price, f"user{random.randint(1, 100)}")
        end = time.perf_counter()
        
        latencies.append((end - start) * 1_000_000)  # Convert to microseconds
    
    # Calculate statistics
    latencies.sort()
    p50 = statistics.median(latencies)
    p95 = latencies[int(len(latencies) * 0.95)]
    p99 = latencies[int(len(latencies) * 0.99)]
    p999 = latencies[int(len(latencies) * 0.999)]
    mean = statistics.mean(latencies)
    
    print(f"\n{'Latency Distribution (μs)':-^70}")
    print(f"Mean:                {mean:.2f}")
    print(f"Median (P50):        {p50:.2f}")
    print(f"P95:                 {p95:.2f}")
    print(f"P99:                 {p99:.2f}")
    print(f"P99.9:               {p999:.2f}")
    print(f"Min:                 {min(latencies):.2f}")
    print(f"Max:                 {max(latencies):.2f}")
    
    # Latency buckets
    buckets = {
        "< 1μs": 0,
        "1-10μs": 0,
        "10-100μs": 0,
        "100μs-1ms": 0,
        "1-10ms": 0,
        "> 10ms": 0
    }
    
    for lat in latencies:
        if lat < 1:
            buckets["< 1μs"] += 1
        elif lat < 10:
            buckets["1-10μs"] += 1
        elif lat < 100:
            buckets["10-100μs"] += 1
        elif lat < 1000:
            buckets["100μs-1ms"] += 1
        elif lat < 10000:
            buckets["1-10ms"] += 1
        else:
            buckets["> 10ms"] += 1
    
    print(f"\n{'Latency Distribution':-^70}")
    for bucket, count in buckets.items():
        pct = count / len(latencies) * 100
        bar = '█' * int(pct / 2)
        print(f"{bucket:12s} {count:6,} ({pct:5.1f}%) {bar}")
    
    return latencies


def benchmark_matching_scenarios():
    """Benchmark specific matching scenarios"""
    print(f"\n{'='*70}")
    print(f"SCENARIO BENCHMARKS")
    print(f"{'='*70}\n")
    
    scenarios = {
        "Empty book (order adds)": {
            "setup": [],
            "orders": [(OrderSide.BUY, OrderType.LIMIT, 100, 10000) for _ in range(10000)]
        },
        "Full matches only": {
            "setup": [(OrderSide.SELL, OrderType.LIMIT, 100, 10000) for _ in range(5000)],
            "orders": [(OrderSide.BUY, OrderType.LIMIT, 100, 10000) for _ in range(5000)]
        },
        "Market order sweeps": {
            "setup": [(OrderSide.SELL, OrderType.LIMIT, 100, 10000 + i*10) for i in range(100)],
            "orders": [(OrderSide.BUY, OrderType.MARKET, 500, None) for _ in range(1000)]
        },
        "Deep book traversal": {
            "setup": [(OrderSide.SELL, OrderType.LIMIT, 10, 10000 + i) for i in range(1000)],
            "orders": [(OrderSide.BUY, OrderType.LIMIT, 1000, 11000) for _ in range(100)]
        }
    }
    
    for name, scenario in scenarios.items():
        engine = MatchingEngine(symbols=["TEST"])
        
        # Setup
        for side, otype, qty, price in scenario["setup"]:
            engine.submit_order("TEST", side, otype, qty, price, "setup")
        
        # Benchmark
        orders = scenario["orders"]
        start = time.perf_counter()
        
        for side, otype, qty, price in orders:
            engine.submit_order("TEST", side, otype, qty, price, "test")
        
        elapsed = time.perf_counter() - start
        
        print(f"{name:30s} {len(orders):6,} orders in {elapsed:.3f}s = {len(orders)/elapsed:,.0f} ops/s")


def main():
    """Run all benchmarks"""
    print(f"\n{'*'*70}")
    print(f"{'ENHANCED MATCHING ENGINE BENCHMARKS':^70}")
    print(f"{'*'*70}")
    
    # Throughput benchmark
    benchmark_throughput(1_000_000)
    
    # Latency benchmark
    benchmark_latency(10_000)
    
    # Scenario benchmarks
    benchmark_matching_scenarios()
    
    print(f"\n{'*'*70}")
    print(f"{'BENCHMARKS COMPLETE':^70}")
    print(f"{'*'*70}\n")


if __name__ == "__main__":
    main()
