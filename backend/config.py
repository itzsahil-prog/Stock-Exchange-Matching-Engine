"""
Configuration settings for the matching engine.
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    API_TITLE: str = "Enhanced Stock Exchange Matching Engine"
    API_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # Database Settings
    DATABASE_URL: str = "postgresql://exchange:exchange123@localhost:5432/exchange"
    DB_ECHO: bool = False
    
    # Redis Settings
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_DB: int = 0
    
    # Matching Engine Settings
    DEFAULT_SYMBOLS: List[str] = ["BTC-USD", "ETH-USD", "SOL-USD", "AAPL", "GOOGL"]
    MAX_ORDER_BOOK_DEPTH: int = 20
    MAX_PRICE_LEVELS: int = 1000
    
    # Market Maker Settings
    ENABLE_MARKET_MAKER: bool = True
    MARKET_MAKER_SYMBOLS: List[str] = ["BTC-USD", "ETH-USD"]
    MARKET_MAKER_INTERVAL: float = 1.0  # seconds
    MARKET_MAKER_SPREAD_BPS: int = 10  # basis points
    
    # WebSocket Settings
    WS_HEARTBEAT_INTERVAL: int = 30  # seconds
    WS_MAX_CONNECTIONS: int = 1000
    
    # Performance Settings
    BATCH_INSERT_SIZE: int = 100
    TRADE_HISTORY_LIMIT: int = 100
    
    # CORS Settings
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
