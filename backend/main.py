"""
FastAPI application for the stock exchange matching engine.
"""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from typing import Optional, List
import socketio
import asyncio
import logging

from config import settings
from engine.matching_engine import MatchingEngine
from engine.order import OrderSide, OrderType, STPMode
from models import (
    OrderRequest,
    OrderResponse,
    CancelResponse,
    OrderBookResponse,
    TradeResponse,
    StatsResponse
)
from broadcast import BroadcastManager
from market_maker import MarketMaker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize matching engine
matching_engine = MatchingEngine(symbols=settings.DEFAULT_SYMBOLS)
broadcast_manager = BroadcastManager()
market_maker: Optional[MarketMaker] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown"""
    # Startup
    logger.info("Starting Enhanced Matching Engine...")
    logger.info(f"Symbols: {settings.DEFAULT_SYMBOLS}")
    
    # Start market maker if enabled
    global market_maker
    if settings.ENABLE_MARKET_MAKER:
        market_maker = MarketMaker(
            engine=matching_engine,
            broadcast=broadcast_manager,
            symbols=settings.MARKET_MAKER_SYMBOLS
        )
        asyncio.create_task(market_maker.run())
        logger.info("Market maker started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    if market_maker:
        market_maker.stop()


# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=settings.CORS_ORIGINS,
    logger=False,
    engineio_logger=False
)
socket_app = socketio.ASGIApp(sio, app)


# ===== REST API ENDPOINTS =====

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "status": "running",
        "symbols": matching_engine.get_all_symbols()
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "engine": "running"}


@app.post(f"{settings.API_PREFIX}/orders", response_model=OrderResponse)
async def submit_order(request: OrderRequest):
    """
    Submit a new order.
    
    - **symbol**: Trading pair (e.g., 'BTC-USD')
    - **side**: 'buy' or 'sell'
    - **type**: 'market' or 'limit'
    - **quantity**: Number of units
    - **price**: Price in dollars (required for limit orders)
    - **user_id**: User identifier
    """
    try:
        # Convert price to cents
        price_cents = int(request.price * 100) if request.price else None
        
        # Submit order
        result = matching_engine.submit_order(
            symbol=request.symbol,
            side=OrderSide(request.side),
            order_type=OrderType(request.type),
            quantity=request.quantity,
            price=price_cents,
            user_id=request.user_id,
            stp_mode=STPMode(request.stp_mode) if request.stp_mode else STPMode.NONE
        )
        
        # Broadcast trades
        for trade in result.trades:
            await broadcast_manager.broadcast_trade(request.symbol, {
                "trade_id": trade.trade_id,
                "symbol": trade.symbol,
                "price": trade.price / 100,
                "quantity": trade.quantity,
                "timestamp": trade.timestamp.isoformat(),
                "buy_order_id": trade.buy_order_id,
                "sell_order_id": trade.sell_order_id
            })
        
        # Broadcast order book update
        depth = matching_engine.get_orderbook(request.symbol, settings.MAX_ORDER_BOOK_DEPTH)
        if depth:
            await broadcast_manager.broadcast_orderbook(request.symbol, depth)
        
        # Broadcast stats update
        stats = matching_engine.get_symbol_stats(request.symbol)
        if stats:
            await broadcast_manager.broadcast_stats(request.symbol, stats)
        
        # Prepare response
        return OrderResponse(
            order_id=result.order.order_id,
            symbol=result.order.symbol,
            side=result.order.side.value,
            type=result.order.order_type.value,
            quantity=result.order.quantity,
            price=result.order.price / 100 if result.order.price else None,
            filled_quantity=result.order.filled_quantity,
            remaining_quantity=result.order.remaining_quantity,
            status=result.order.status.value,
            timestamp=result.order.timestamp.isoformat(),
            trades=[
                TradeResponse(
                    trade_id=t.trade_id,
                    price=t.price / 100,
                    quantity=t.quantity,
                    timestamp=t.timestamp.isoformat()
                )
                for t in result.trades
            ],
            average_price=result.average_price
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error submitting order: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.delete(f"{settings.API_PREFIX}/orders/{{symbol}}/{{order_id}}", response_model=CancelResponse)
async def cancel_order(symbol: str, order_id: int):
    """Cancel an active order"""
    try:
        order = matching_engine.cancel_order(symbol, order_id)
        
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Broadcast order book update
        depth = matching_engine.get_orderbook(symbol, settings.MAX_ORDER_BOOK_DEPTH)
        if depth:
            await broadcast_manager.broadcast_orderbook(symbol, depth)
        
        return CancelResponse(
            order_id=order.order_id,
            symbol=order.symbol,
            status="cancelled",
            message="Order cancelled successfully"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling order: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get(f"{settings.API_PREFIX}/orders/{{symbol}}/{{order_id}}")
async def get_order(symbol: str, order_id: int):
    """Get order details"""
    order = matching_engine.get_order(symbol, order_id)
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return {
        "order_id": order.order_id,
        "symbol": order.symbol,
        "side": order.side.value,
        "type": order.order_type.value,
        "quantity": order.quantity,
        "price": order.price / 100 if order.price else None,
        "filled_quantity": order.filled_quantity,
        "remaining_quantity": order.remaining_quantity,
        "status": order.status.value,
        "active": order.active,
        "timestamp": order.timestamp.isoformat()
    }


@app.get(f"{settings.API_PREFIX}/orderbook/{{symbol}}", response_model=OrderBookResponse)
async def get_orderbook(symbol: str, depth: int = 10):
    """Get L2 order book depth"""
    book = matching_engine.get_orderbook(symbol, min(depth, settings.MAX_ORDER_BOOK_DEPTH))
    
    if not book:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    return OrderBookResponse(**book)


@app.get(f"{settings.API_PREFIX}/spread/{{symbol}}")
async def get_spread(symbol: str):
    """Get bid-ask spread"""
    spread = matching_engine.get_spread(symbol)
    
    if not spread:
        raise HTTPException(status_code=404, detail="Symbol not found or no orders")
    
    return spread


@app.get(f"{settings.API_PREFIX}/stats/{{symbol}}", response_model=StatsResponse)
async def get_stats(symbol: str):
    """Get market statistics for a symbol"""
    stats = matching_engine.get_symbol_stats(symbol)
    
    if not stats:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    return StatsResponse(**stats)


@app.get(f"{settings.API_PREFIX}/stats")
async def get_engine_stats():
    """Get overall engine statistics"""
    return matching_engine.get_engine_stats()


@app.get(f"{settings.API_PREFIX}/symbols")
async def get_symbols():
    """Get list of all trading symbols"""
    return {
        "symbols": matching_engine.get_all_symbols(),
        "count": len(matching_engine.get_all_symbols())
    }


@app.post(f"{settings.API_PREFIX}/symbols")
async def add_symbol(symbol: str):
    """Add a new trading symbol"""
    matching_engine.add_symbol(symbol)
    return {"symbol": symbol, "status": "added"}


@app.post(f"{settings.API_PREFIX}/reset")
async def reset_engine():
    """Reset the entire engine (WARNING: Clears all data)"""
    matching_engine.reset()
    return {"status": "reset", "message": "Engine reset successfully"}


# ===== SOCKET.IO EVENTS =====

@sio.event
async def connect(sid, environ):
    """Client connected"""
    logger.info(f"Client connected: {sid}")
    await broadcast_manager.add_client(sid)


@sio.event
async def disconnect(sid):
    """Client disconnected"""
    logger.info(f"Client disconnected: {sid}")
    await broadcast_manager.remove_client(sid)


@sio.event
async def subscribe(sid, data):
    """Subscribe to symbol updates"""
    symbol = data.get('symbol')
    if symbol:
        await broadcast_manager.subscribe(sid, symbol)
        
        # Send initial order book
        depth = matching_engine.get_orderbook(symbol, settings.MAX_ORDER_BOOK_DEPTH)
        if depth:
            await sio.emit('orderbook_update', depth, room=sid)
        
        logger.info(f"Client {sid} subscribed to {symbol}")


@sio.event
async def unsubscribe(sid, data):
    """Unsubscribe from symbol updates"""
    symbol = data.get('symbol')
    if symbol:
        await broadcast_manager.unsubscribe(sid, symbol)
        logger.info(f"Client {sid} unsubscribed from {symbol}")


@sio.event
async def submit_order_ws(sid, data):
    """Submit order via WebSocket"""
    try:
        request = OrderRequest(**data)
        price_cents = int(request.price * 100) if request.price else None
        
        result = matching_engine.submit_order(
            symbol=request.symbol,
            side=OrderSide(request.side),
            order_type=OrderType(request.type),
            quantity=request.quantity,
            price=price_cents,
            user_id=request.user_id
        )
        
        # Broadcast updates
        for trade in result.trades:
            await broadcast_manager.broadcast_trade(request.symbol, {
                "trade_id": trade.trade_id,
                "symbol": trade.symbol,
                "price": trade.price / 100,
                "quantity": trade.quantity,
                "timestamp": trade.timestamp.isoformat()
            })
        
        depth = matching_engine.get_orderbook(request.symbol, settings.MAX_ORDER_BOOK_DEPTH)
        if depth:
            await broadcast_manager.broadcast_orderbook(request.symbol, depth)
        
        # Send response to client
        await sio.emit('order_result', {
            "order_id": result.order.order_id,
            "status": result.order.status.value,
            "filled": result.order.filled_quantity,
            "trades": len(result.trades)
        }, room=sid)
    
    except Exception as e:
        await sio.emit('error', {"message": str(e)}, room=sid)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:socket_app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
