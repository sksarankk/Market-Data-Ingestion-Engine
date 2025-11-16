"""
Configuration management for Market Data Ingestion Engine.
Loads settings from environment variables with validation.
"""
import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application configuration loaded from environment variables."""

    # Database Configuration
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', '5432'))
    DB_USER: str = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', 'postgres')
    DB_NAME: str = os.getenv('DB_NAME', 'market_data')

    # WebSocket Configuration
    SYMBOL: str = os.getenv('SYMBOL', 'btcusdt')
    WEBSOCKET_URL: str = os.getenv(
        'WEBSOCKET_URL',
        f'wss://stream.binance.com:9443/ws/{SYMBOL}@trade'
    )

    # Batch Writer Configuration
    BATCH_SIZE: int = int(os.getenv('BATCH_SIZE', '1000'))
    BATCH_INTERVAL_SECONDS: float = float(os.getenv('BATCH_INTERVAL_SECONDS', '1.0'))

    # Reconnection Configuration
    INITIAL_RECONNECT_DELAY: float = float(os.getenv('INITIAL_RECONNECT_DELAY', '1.0'))
    MAX_RECONNECT_DELAY: float = float(os.getenv('MAX_RECONNECT_DELAY', '60.0'))
    RECONNECT_BACKOFF_FACTOR: float = float(os.getenv('RECONNECT_BACKOFF_FACTOR', '2.0'))
    MAX_RECONNECT_ATTEMPTS: Optional[int] = (
        int(os.getenv('MAX_RECONNECT_ATTEMPTS'))
        if os.getenv('MAX_RECONNECT_ATTEMPTS')
        else None
    )

    # Database Retry Configuration
    DB_MAX_RETRIES: int = int(os.getenv('DB_MAX_RETRIES', '3'))
    DB_RETRY_DELAY: float = float(os.getenv('DB_RETRY_DELAY', '2.0'))

    # Logging Configuration
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT: str = os.getenv('LOG_FORMAT', 'JSON')  # JSON or TEXT
    LOG_DIR: str = os.getenv('LOG_DIR', 'logs')

    # Dead Letter Queue
    DLQ_DIR: str = os.getenv('DLQ_DIR', 'dead_letter_queue')

    # Application Configuration
    GRACEFUL_SHUTDOWN_TIMEOUT: int = int(os.getenv('GRACEFUL_SHUTDOWN_TIMEOUT', '30'))

    @classmethod
    def validate(cls) -> None:
        """Validate critical configuration."""
        required_vars = ['DB_HOST', 'DB_USER', 'DB_PASSWORD', 'DB_NAME']
        missing = [var for var in required_vars if not getattr(cls, var)]

        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")

        if cls.BATCH_SIZE <= 0:
            raise ValueError("BATCH_SIZE must be positive")

        if cls.BATCH_INTERVAL_SECONDS <= 0:
            raise ValueError("BATCH_INTERVAL_SECONDS must be positive")

    @classmethod
    def get_connection_string(cls) -> str:
        """Get database connection string."""
        return (
            f"host={cls.DB_HOST} "
            f"port={cls.DB_PORT} "
            f"user={cls.DB_USER} "
            f"password={cls.DB_PASSWORD} "
            f"dbname={cls.DB_NAME}"
        )


# Validate settings on module import
Settings.validate()