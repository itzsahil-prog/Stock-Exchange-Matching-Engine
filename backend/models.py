from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime


class OrderRequest(BaseModel):
    symbol: str = Field(..., description="Trading pair symbol", example="BTC-USD")
    side: str = Field(..., description="Order side: buy or sell", pattern="^(buy|sell)$")
    type: str = Field(..., description="Order type: market or limit", pattern="^(market|limit)$")
    quantity: int = Field(..., gt=0, description="Order quantity")
    price: Optional[float] = Field(None, gt=0, description="Price in dollars (required for limit orders)")
    user_id: str = Field(default="default", description="User identifier")
    stp_mode: Optional[str] = Field(None, description="Self-trade prevention mode")
    
    @field_validator('price')
    @classmethod
    def validate_price(cls, v, info):
        if info.data.get('type') == 'limit' and v is None:
            raise ValueError('Price is required for limit orders')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "BTC-USD",
                "side": "buy",
                "type": "limit",
                "quantity": 10,
                "price": 50000.00,
                "user_id": "user123"
            }
        }


class TradeResponse(BaseModel):
    trade_id: int
    price: float
    quantity: int
    timestamp: str


class OrderResponse(BaseModel):
    order_id: int
    symbol: str
    side: str
    type: str
    quantity: int
    price: Optional[float]
    filled_quantity: int
    remaining_quantity: int
    status: str
    timestamp: str
    trades: List[TradeResponse] = []
    average_price: Optional[float] = None


class CancelResponse(BaseModel):
    order_id: int
    symbol: str
    status: str
    message: str


class PriceLevelResponse(BaseModel):
    price: float
    quantity: int
    orders: int


class OrderBookResponse(BaseModel):
    symbol: str
    bids: List[PriceLevelResponse]
    asks: List[PriceLevelResponse]
    last_price: Optional[float]
    timestamp: str


class SpreadResponse(BaseModel):
    bid: float
    ask: float
    spread: float
    spread_bps: Optional[int]


class StatsResponse(BaseModel):
    symbol: str
    total_trades: int
    total_volume: int
    last_price: Optional[float]
    bid_levels: int
    ask_levels: int
    total_orders: int
    spread: Optional[SpreadResponse]
