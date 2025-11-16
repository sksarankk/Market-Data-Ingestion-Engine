"""
Pydantic models for trade data validation and normalization.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator, computed_field


class BinanceTradeRaw(BaseModel):
    """Raw Binance WebSocket trade message."""

    e: str = Field(..., description="Event type")
    E: int = Field(..., description="Event time")
    s: str = Field(..., description="Symbol")
    t: int = Field(..., description="Trade ID")
    p: str = Field(..., description="Price")
    q: str = Field(..., description="Quantity")
    b: int = Field(..., description="Buyer order ID")
    a: int = Field(..., description="Seller order ID")
    T: int = Field(..., description="Trade time")
    m: bool = Field(..., description="Is the buyer the market maker?")
    M: bool = Field(..., description="Ignore")

    class Config:
        """Pydantic config."""
        populate_by_name = True


class Trade(BaseModel):
    """Normalized trade model for database storage."""

    trade_id: int = Field(..., description="Unique trade identifier", ge=0)
    price: float = Field(..., description="Trade price", gt=0)
    qty: float = Field(..., description="Trade quantity", gt=0)
    trade_time: datetime = Field(..., description="Trade timestamp")
    is_buyer_maker: bool = Field(..., description="Whether buyer is maker")
    symbol: Optional[str] = Field(default=None, description="Trading symbol")

    @computed_field
    @property
    def quote_qty(self) -> float:
        """Computed quote quantity (price * qty)."""
        return self.price * self.qty

    @field_validator('trade_time', mode='before')
    @classmethod
    def validate_trade_time(cls, v):
        """Convert timestamp to datetime if needed."""
        if isinstance(v, int):
            # Convert milliseconds to seconds
            return datetime.fromtimestamp(v / 1000.0)
        elif isinstance(v, str):
            return datetime.fromisoformat(v)
        return v

    @classmethod
    def from_binance_message(cls, raw: BinanceTradeRaw) -> 'Trade':
        """
        Convert raw Binance message to normalized Trade model.

        Args:
            raw: Raw Binance trade message

        Returns:
            Normalized Trade instance
        """
        return cls(
            trade_id=raw.t,
            price=float(raw.p),
            qty=float(raw.q),
            trade_time=raw.T,
            is_buyer_maker=raw.m,
            symbol=raw.s
        )

    def to_db_tuple(self) -> tuple:
        """
        Convert to tuple for database insertion.

        Returns:
            Tuple of values in database column order
        """
        return (
            self.trade_id,
            self.price,
            self.qty,
            self.quote_qty,
            self.trade_time,
            self.is_buyer_maker,
            self.symbol
        )

    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "trade_id": 12345,
                "price": 50000.00,
                "qty": 0.001,
                "trade_time": "2025-01-15T10:30:00",
                "is_buyer_maker": True,
                "symbol": "BTCUSDT"
            }
        }