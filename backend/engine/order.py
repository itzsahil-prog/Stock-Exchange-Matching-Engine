"""
Order data structures and types for the matching engine.
"""
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


class OrderSide(str, Enum):
    """Order side: buy or sell"""
    BUY = "buy"
    SELL = "sell"


class OrderType(str, Enum):
    """Order type"""
    MARKET = "market"
    LIMIT = "limit"


class OrderStatus(str, Enum):
    """Order lifecycle status"""
    NEW = "new"
    PARTIAL = "partial"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class STPMode(str, Enum):
    """Self-Trade Prevention modes"""
    NONE = "none"
    CANCEL_RESTING = "cancel_resting"
    CANCEL_INCOMING = "cancel_incoming"
    CANCEL_BOTH = "cancel_both"


@dataclass
class Order:
    """
    Order representation with lazy deletion support.
    
    Prices are stored as integers (cents) to avoid floating-point errors:
    - $100.50 -> 10050
    - $0.01 -> 1
    
    For cryptocurrency pairs, multiply by 100:
    - $50,000.00 -> 5000000
    """
    order_id: int
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int  # In lots/shares
    price: Optional[int]  # In cents, None for market orders
    user_id: str
    timestamp: datetime
    
    # Execution state
    filled_quantity: int = 0
    remaining_quantity: int = field(init=False)
    status: OrderStatus = OrderStatus.NEW
    active: bool = True  # Lazy deletion flag
    
    # Advanced features
    stp_mode: STPMode = STPMode.NONE
    iceberg_total: Optional[int] = None  # Total quantity for iceberg
    iceberg_peak: Optional[int] = None   # Visible quantity
    
    def __post_init__(self):
        """Initialize computed fields"""
        self.remaining_quantity = self.quantity
    
    def fill(self, quantity: int) -> None:
        """
        Fill part of the order.
        
        Args:
            quantity: Amount to fill
        """
        self.filled_quantity += quantity
        self.remaining_quantity -= quantity
        
        if self.remaining_quantity <= 0:
            self.status = OrderStatus.FILLED
            self.active = False
        elif self.filled_quantity > 0:
            self.status = OrderStatus.PARTIAL
    
    def cancel(self) -> None:
        """Cancel the order (lazy deletion)"""
        self.status = OrderStatus.CANCELLED
        self.active = False
    
    def is_market_order(self) -> bool:
        """Check if this is a market order"""
        return self.order_type == OrderType.MARKET or self.price is None
    
    def is_buy(self) -> bool:
        """Check if this is a buy order"""
        return self.side == OrderSide.BUY
    
    def is_sell(self) -> bool:
        """Check if this is a sell order"""
        return self.side == OrderSide.SELL
    
    def refresh_iceberg_peak(self) -> None:
        """
        Refresh the visible quantity for iceberg orders.
        Called when the visible portion is fully filled.
        """
        if self.iceberg_total and self.iceberg_peak:
            remaining_hidden = self.remaining_quantity
            self.quantity = min(self.iceberg_peak, remaining_hidden)
            self.remaining_quantity = self.quantity
    
    def __lt__(self, other: 'Order') -> bool:
        """
        Comparison for time priority (FIFO) at same price level.
        Earlier timestamp = higher priority.
        """
        return self.timestamp < other.timestamp
    
    def __repr__(self) -> str:
        price_str = f"${self.price/100:.2f}" if self.price else "MARKET"
        return (f"Order(id={self.order_id}, {self.side.value}, "
                f"{self.quantity}@{price_str}, filled={self.filled_quantity})")


@dataclass
class Trade:
    """
    Executed trade between two orders.
    """
    trade_id: int
    symbol: str
    buy_order_id: int
    sell_order_id: int
    price: int  # Execution price in cents (resting order's price)
    quantity: int
    timestamp: datetime
    
    # Maker/taker identification
    maker_order_id: int
    taker_order_id: int
    
    def __repr__(self) -> str:
        return (f"Trade(id={self.trade_id}, {self.quantity}@${self.price/100:.2f}, "
                f"buy={self.buy_order_id}, sell={self.sell_order_id})")


@dataclass
class MatchResult:
    """
    Result of order matching operation.
    """
    order: Order
    trades: list[Trade] = field(default_factory=list)
    cancelled_orders: list[int] = field(default_factory=list)  # STP cancellations
    
    @property
    def fully_filled(self) -> bool:
        """Check if order was fully filled"""
        return self.order.status == OrderStatus.FILLED
    
    @property
    def resting(self) -> bool:
        """Check if order is resting in the book"""
        return self.order.active and self.order.remaining_quantity > 0
    
    @property
    def total_filled(self) -> int:
        """Total quantity filled across all trades"""
        return sum(trade.quantity for trade in self.trades)
    
    @property
    def average_price(self) -> Optional[float]:
        """Calculate volume-weighted average fill price"""
        if not self.trades:
            return None
        
        total_value = sum(trade.price * trade.quantity for trade in self.trades)
        total_qty = self.total_filled
        return (total_value / total_qty) / 100  # Convert cents to dollars


@dataclass
class PriceLevel:
    """
    Aggregated price level for order book depth.
    """
    price: int  # In cents
    quantity: int  # Total quantity at this price
    order_count: int  # Number of orders
    
    def to_dict(self) -> dict:
        """Convert to API-friendly format"""
        return {
            "price": self.price / 100,  # Convert to dollars
            "quantity": self.quantity,
            "orders": self.order_count
        }
