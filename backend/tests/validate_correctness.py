"""
Validate matching engine correctness against reference implementation.

Tests the optimized heap-based engine against a simple brute-force engine
on hundreds of random order sequences.
"""
import random
import sys
sys.path.append('..')

from engine.matching_engine import MatchingEngine, ReferenceEngine
from engine.order import OrderSide, OrderType


def generate_random_sequence(length: int) -> list:
    """
    Generate a random sequence of orders.
    
    Args:
        length: Number of orders to generate
        
    Returns:
        List of (side, type, quantity, price) tuples
    """
    orders = []
    base_price = 10000
    
    for _ in range(length):
        side = random.choice([OrderSide.BUY, OrderSide.SELL])
        
        # 70% limit, 30% market
        if random.random() < 0.7:
            order_type = OrderType.LIMIT
            price = base_price + random.randint(-1000, 1000)
        else:
            order_type = OrderType.MARKET
            price = None
        
        quantity = random.randint(1, 100)
        
        orders.append((side, order_type, quantity, price))
    
    return orders


def validate_sequence(orders: list, sequence_num: int, verbose: bool = False) -> tuple:
    """
    Validate a sequence of orders against reference engine.
    
    Args:
        orders: List of orders to validate
        sequence_num: Sequence identifier
        verbose: Print detailed output
        
    Returns:
        (passed, error_message)
    """
    engine = MatchingEngine(symbols=["TEST"])
    ref = ReferenceEngine()
    
    for i, (side, otype, qty, price) in enumerate(orders):
        # Submit to both engines
        result = engine.submit_order("TEST", side, otype, qty, price, "user1")
        ref_order, ref_trades = ref.submit_order(side, otype, qty, price)
        
        # Compare filled quantities
        if result.order.filled_quantity != ref_order.filled_quantity:
            return False, (
                f"Sequence {sequence_num}, Order {i}: "
                f"Filled quantity mismatch. "
                f"Engine: {result.order.filled_quantity}, "
                f"Reference: {ref_order.filled_quantity}"
            )
        
        # Compare remaining quantities
        if result.order.remaining_quantity != ref_order.remaining_quantity:
            return False, (
                f"Sequence {sequence_num}, Order {i}: "
                f"Remaining quantity mismatch. "
                f"Engine: {result.order.remaining_quantity}, "
                f"Reference: {ref_order.remaining_quantity}"
            )
        
        # Compare number of trades
        if len(result.trades) != len(ref_trades):
            return False, (
                f"Sequence {sequence_num}, Order {i}: "
                f"Trade count mismatch. "
                f"Engine: {len(result.trades)}, "
                f"Reference: {len(ref_trades)}"
            )
        
        # Compare trade quantities and prices
        for j, (trade, ref_trade) in enumerate(zip(result.trades, ref_trades)):
            if trade.quantity != ref_trade['quantity']:
                return False, (
                    f"Sequence {sequence_num}, Order {i}, Trade {j}: "
                    f"Trade quantity mismatch. "
                    f"Engine: {trade.quantity}, "
                    f"Reference: {ref_trade['quantity']}"
                )
            
            if trade.price != ref_trade['price']:
                return False, (
                    f"Sequence {sequence_num}, Order {i}, Trade {j}: "
                    f"Trade price mismatch. "
                    f"Engine: {trade.price}, "
                    f"Reference: {ref_trade['price']}"
                )
    
    if verbose:
        print(f"  Sequence {sequence_num}: ✓ PASSED ({len(orders)} orders)")
    
    return True, None


def run_validation(num_sequences: int = 200, sequence_length: int = 300, verbose: bool = True):
    """
    Run validation on multiple random sequences.
    
    Args:
        num_sequences: Number of random sequences to test
        sequence_length: Number of orders per sequence
        verbose: Print progress
    """
    print(f"\n{'='*70}")
    print(f"MATCHING ENGINE CORRECTNESS VALIDATION")
    print(f"{'='*70}\n")
    print(f"Testing {num_sequences} random sequences of {sequence_length} orders each")
    print(f"Total orders to validate: {num_sequences * sequence_length:,}\n")
    
    passed = 0
    failed = 0
    errors = []
    
    for i in range(num_sequences):
        # Generate random sequence
        orders = generate_random_sequence(sequence_length)
        
        # Validate
        success, error = validate_sequence(orders, i + 1, verbose=verbose)
        
        if success:
            passed += 1
        else:
            failed += 1
            errors.append(error)
            if verbose:
                print(f"  ✗ FAILED: {error}")
    
    # Summary
    print(f"\n{'Results':-^70}")
    print(f"Sequences tested:    {num_sequences}")
    print(f"Passed:              {passed} ({passed/num_sequences*100:.1f}%)")
    print(f"Failed:              {failed}")
    
    if failed == 0:
        print(f"\n✓ ALL TESTS PASSED! Engine produces identical results to reference.")
    else:
        print(f"\n✗ VALIDATION FAILED")
        print(f"\nFirst {min(5, len(errors))} errors:")
        for error in errors[:5]:
            print(f"  - {error}")
    
    print(f"{'='*70}\n")
    
    return failed == 0


def test_specific_scenarios():
    """Test specific edge cases"""
    print(f"\n{'='*70}")
    print(f"SPECIFIC SCENARIO TESTS")
    print(f"{'='*70}\n")
    
    scenarios = {
        "Empty book limit order": [
            (OrderSide.BUY, OrderType.LIMIT, 100, 10000)
        ],
        "Simple match": [
            (OrderSide.BUY, OrderType.LIMIT, 100, 10000),
            (OrderSide.SELL, OrderType.LIMIT, 100, 10000)
        ],
        "Partial fill": [
            (OrderSide.BUY, OrderType.LIMIT, 50, 10000),
            (OrderSide.SELL, OrderType.LIMIT, 100, 10000)
        ],
        "Market order sweep": [
            (OrderSide.SELL, OrderType.LIMIT, 50, 10000),
            (OrderSide.SELL, OrderType.LIMIT, 50, 10100),
            (OrderSide.BUY, OrderType.MARKET, 75, None)
        ],
        "Market order unfilled": [
            (OrderSide.SELL, OrderType.LIMIT, 50, 10000),
            (OrderSide.BUY, OrderType.MARKET, 100, None)
        ],
        "Price-time priority": [
            (OrderSide.BUY, OrderType.LIMIT, 50, 10000),
            (OrderSide.BUY, OrderType.LIMIT, 50, 10000),
            (OrderSide.SELL, OrderType.LIMIT, 50, 10000)
        ],
        "Price levels": [
            (OrderSide.BUY, OrderType.LIMIT, 100, 10000),
            (OrderSide.BUY, OrderType.LIMIT, 100, 9900),
            (OrderSide.SELL, OrderType.LIMIT, 50, 10000)
        ]
    }
    
    for name, orders in scenarios.items():
        success, error = validate_sequence(orders, 0, verbose=False)
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{name:30s} {status}")
        if not success:
            print(f"  Error: {error}")
    
    print()


def main():
    """Run all validation tests"""
    # Test specific scenarios
    test_specific_scenarios()
    
    # Run random validation
    all_passed = run_validation(
        num_sequences=200,
        sequence_length=300,
        verbose=False
    )
    
    if all_passed:
        print("✓ VALIDATION COMPLETE: Engine is correct!")
        return 0
    else:
        print("✗ VALIDATION FAILED: Engine has bugs!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
