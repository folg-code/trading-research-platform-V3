from dataclasses import dataclass
from datetime import datetime

Price = float
Volume = float


@dataclass(slots=True, frozen=True)
class Candle:
    timestamp: datetime

    open: Price
    high: Price
    low: Price
    close: Price

    volume: Volume

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")

        if self.high < self.low:
            raise ValueError("high must be >= low")

        if not (self.low <= self.open <= self.high):
            raise ValueError("open out of range")

        if not (self.low <= self.close <= self.high):
            raise ValueError("close out of range")

        if self.volume < 0:
            raise ValueError("volume must be >= 0")
