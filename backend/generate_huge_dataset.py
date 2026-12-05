"""
Generate a massive realistic dataset for the exchange.
Runs automatically when executed.
"""
import sys
from dataset_generator import DatasetGenerator
from engine.matching_engine import MatchingEngine

def main():
    print('\n' + '='*70)
    print('MASSIVE DATASET GENERATION')
    print('='*70)
    print('\nInitializing matching engine with 10 symbols...')
    
    symbols = ['BTC-USD', 'ETH-USD', 'SOL-USD', 'AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'META', 'NVDA']
    engine = MatchingEngine(symbols=symbols)
    generator = DatasetGenerator(engine)
    
    print('\nDataset size: EXTRA LARGE')
    print('Orders per symbol: 50,000')
    print('Total orders: 500,000')
    print('\nThis will take a few minutes...\n')
    
    # Generate extra large dataset - 50K per symbol = 500K total orders
    stats = generator.generate_large_dataset(50000)
    
    print('\n' + '='*70)
    print('DATASET GENERATION COMPLETE!')
    print('='*70)
    print('\nFinal Engine Statistics:')
    print(f"  Total symbols: {stats['total_symbols']}")
    print(f"  Total orders processed: {stats['total_orders']:,}")
    print(f"  Total trades executed: {stats['total_trades']:,}")
    print(f"  Average throughput: {stats['orders_per_second']:,.0f} orders/sec")
    print('\nThe order books are now fully populated with deep liquidity!')
    print('='*70 + '\n')
    
    # Show sample from each symbol
    print('\n' + '='*70)
    print('ORDER BOOK SAMPLES (First 3 symbols)')
    print('='*70)
    for symbol in symbols[:3]:
        depth = engine.get_orderbook(symbol, 5)
        stats_sym = engine.get_symbol_stats(symbol)
        
        print(f'\n{symbol}:')
        print(f"  Last Price: ${depth['last_price']:.2f}" if depth['last_price'] else "  Last Price: N/A")
        print(f"  Total Trades: {stats_sym['total_trades']:,}")
        print(f"  Total Volume: {stats_sym['total_volume']:,}")
        print(f"  Active Orders: {stats_sym['total_orders']:,}")
        
        if depth['bids']:
            print(f"  Best Bid: ${depth['bids'][0]['price']:.2f} x {depth['bids'][0]['quantity']}")
        if depth['asks']:
            print(f"  Best Ask: ${depth['asks'][0]['price']:.2f} x {depth['asks'][0]['quantity']}")
        
        if stats_sym['spread']:
            print(f"  Spread: ${stats_sym['spread']['spread']:.2f} ({stats_sym['spread']['spread_bps']} bps)")
    
    print('\n' + '='*70)
    print('Dataset is ready! You can now:')
    print('  1. Start the backend server: python main_standalone.py')
    print('  2. Test the API with populated data')
    print('  3. Connect the frontend to see live order books')
    print('='*70 + '\n')

if __name__ == "__main__":
    main()
