from enum import StrEnum


class AssetClass(StrEnum):
    FOREX = "forex"

    EQUITY = "equity"
    INDEX = "index"
    ETF = "etf"

    COMMODITY = "commodity"
    METAL = "metal"
    ENERGY = "energy"

    CRYPTO = "crypto"

    BOND = "bond"
    RATE = "rate"
