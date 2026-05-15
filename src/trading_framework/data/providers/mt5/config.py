import os
from datetime import datetime
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

from trading_framework.core.enums.asset import AssetClass
from trading_framework.core.enums.instrument import InstrumentType
from trading_framework.core.enums.timeframe import Timeframe
from trading_framework.core.enums.venue import Venue
from trading_framework.core.models.instrument import Instrument


class Mt5AccountConfig(BaseModel):
    login: int
    server: str
    password_env: str = "MT5_PASSWORD"
    terminal_path: str | None = None
    # When false, attach to an already logged-in terminal session (initialize only).
    use_login: bool = False

    def resolve_password(self) -> str:
        password = os.environ.get(self.password_env, "")
        if not password:
            msg = f"Environment variable {self.password_env!r} is not set"
            raise ValueError(msg)
        return password


class Mt5InstrumentConfig(BaseModel):
    symbol: str
    mt5_symbol: str | None = None
    asset_class: AssetClass
    instrument_type: InstrumentType
    timeframe: Timeframe
    start: datetime | None = None
    end: datetime | None = None

    @field_validator("start", "end", mode="before")
    @classmethod
    def parse_datetime(cls, value: object) -> datetime | None:
        if value is None or isinstance(value, datetime):
            return value
        if isinstance(value, str):
            return datetime.fromisoformat(value)
        raise TypeError(f"Expected ISO datetime string, got {type(value)!r}")

    @property
    def broker_symbol(self) -> str:
        return self.mt5_symbol or self.symbol

    def to_instrument(self) -> Instrument:
        return Instrument(
            symbol=self.symbol,
            asset_class=self.asset_class,
            instrument_type=self.instrument_type,
            venue=Venue.MT5,
        )


class Mt5Config(BaseModel):
    account: Mt5AccountConfig
    instruments: list[Mt5InstrumentConfig] = Field(default_factory=list)

    def instrument_entries(self) -> list[tuple[Instrument, Mt5InstrumentConfig]]:
        return [(entry.to_instrument(), entry) for entry in self.instruments]

    def find_entry(self, instrument: Instrument) -> Mt5InstrumentConfig | None:
        for configured, entry in self.instrument_entries():
            if configured == instrument:
                return entry
        return None


def load_mt5_config(path: Path | str) -> Mt5Config:
    config_path = Path(path)
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return Mt5Config.model_validate(raw)
