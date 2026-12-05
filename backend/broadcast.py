"""
WebSocket broadcast manager for real-time market data streaming.
"""
import socketio
from typing import Dict, Set
import logging

logger = logging.getLogger(__name__)


class BroadcastManager:
    """
    Manages WebSocket connections and broadcasts market data updates.
    
    Features:
    - Symbol-based subscriptions
    - Efficient room-based broadcasting
    - Connection lifecycle management
    """
    
    def __init__(self):
        self.sio = socketio.AsyncServer(
            async_mode='asgi',
            cors_allowed_origins='*',
            logger=False,
            engineio_logger=False
        )
        
        # Track client subscriptions
        # Format: {client_id: {symbol1, symbol2, ...}}
        self.subscriptions: Dict[str, Set[str]] = {}
        
        # Setup event handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        async def connect(sid, environ):
            """Handle client connection"""
            logger.info(f"Client connected: {sid}")
            self.subscriptions[sid] = set()
        
        @self.sio.event
        async def disconnect(sid):
            """Handle client disconnection"""
            logger.info(f"Client disconnected: {sid}")
            if sid in self.subscriptions:
                del self.subscriptions[sid]
    
    async def add_client(self, client_id: str):
        """Add a new client"""
        if client_id not in self.subscriptions:
            self.subscriptions[client_id] = set()
    
    async def remove_client(self, client_id: str):
        """Remove a client"""
        if client_id in self.subscriptions:
            # Leave all rooms
            for symbol in self.subscriptions[client_id]:
                await self.sio.leave_room(client_id, symbol)
            del self.subscriptions[client_id]
    
    async def subscribe(self, client_id: str, symbol: str):
        """Subscribe a client to a symbol's updates"""
        if client_id not in self.subscriptions:
            self.subscriptions[client_id] = set()
        
        self.subscriptions[client_id].add(symbol)
        await self.sio.enter_room(client_id, symbol)
        logger.info(f"Client {client_id} subscribed to {symbol}")
    
    async def unsubscribe(self, client_id: str, symbol: str):
        """Unsubscribe a client from a symbol's updates"""
        if client_id in self.subscriptions:
            self.subscriptions[client_id].discard(symbol)
            await self.sio.leave_room(client_id, symbol)
            logger.info(f"Client {client_id} unsubscribed from {symbol}")
    
    async def broadcast_trade(self, symbol: str, trade_data: dict):
        """
        Broadcast trade execution to all subscribers of a symbol.
        
        Args:
            symbol: Trading pair symbol
            trade_data: Trade details
        """
        await self.sio.emit('trade', trade_data, room=symbol)
    
    async def broadcast_orderbook(self, symbol: str, orderbook_data: dict):
        """
        Broadcast order book update to all subscribers of a symbol.
        
        Args:
            symbol: Trading pair symbol
            orderbook_data: Order book depth snapshot
        """
        await self.sio.emit('orderbook_update', orderbook_data, room=symbol)
    
    async def broadcast_stats(self, symbol: str, stats_data: dict):
        """
        Broadcast market statistics to all subscribers of a symbol.
        
        Args:
            symbol: Trading pair symbol
            stats_data: Market statistics
        """
        await self.sio.emit('stats_update', stats_data, room=symbol)
    
    async def broadcast_to_client(self, client_id: str, event: str, data: dict):
        """
        Send a message to a specific client.
        
        Args:
            client_id: Client identifier
            event: Event name
            data: Event data
        """
        await self.sio.emit(event, data, room=client_id)
    
    def get_subscribers(self, symbol: str) -> int:
        """Get number of subscribers for a symbol"""
        count = 0
        for subs in self.subscriptions.values():
            if symbol in subs:
                count += 1
        return count
    
    def get_client_subscriptions(self, client_id: str) -> Set[str]:
        """Get all symbols a client is subscribed to"""
        return self.subscriptions.get(client_id, set())
    
    def get_all_clients(self) -> int:
        """Get total number of connected clients"""
        return len(self.subscriptions)
