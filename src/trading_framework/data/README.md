# Data Module

## Responsibilities

- retrieving market data from external providers
- checking whether requested data already exists locally
- determining missing time ranges
- downloading only missing data ranges
- validating and cleaning raw market data
- normalizing provider-specific schemas
- converting raw provider data into unified internal candle format
- storing validated data locally
- loading locally cached data
- merging cached and newly downloaded data
- exposing unified interfaces for historical and live data access

---

## Non-responsibilities

- strategy logic
- signal generation
- backtesting logic
- execution/order management
- portfolio management
- analytics/reporting
- feature engineering

---

## Retrieval Pipeline

For every market data request:

1. check whether requested data exists locally
2. determine missing time ranges
3. download only missing ranges from external provider
4. validate raw provider data
5. normalize provider schema into internal candle format
6. store validated data locally
7. merge cached and newly downloaded data
8. return unified internal data structure

The system must never redownload the entire dataset when only partial ranges are missing.

---

## Partial Range Handling

The system must support partial range completion.

Example:

Requested range:

2024-01-01 -> 2024-03-01

Local storage contains:

2024-01-10 -> 2024-02-15

The system should only fetch:

2024-01-01 -> 2024-01-09
2024-02-16 -> 2024-03-01

instead of redownloading the full dataset.

The missing range calculation must correctly handle:

- weekends
- market holidays
- exchange trading calendars
- assets trading 24/7 (crypto)
- different session schedules across asset classes

The system must avoid treating non-trading periods as missing data gaps.

---

## Architectural Rules

- providers must not perform storage operations
- providers must not contain business logic
- validators must not fetch external data
- storage layer must be provider-agnostic
- normalization must produce a unified internal candle schema
- all downstream modules must operate on internal normalized format only
- business logic must not exist inside the data layer
- storage format must remain independent from external provider schemas

---

## Orchestration

The retrieval pipeline should be coordinated by a dedicated orchestration layer responsible for:

- cache lookup
- missing range calculation
- provider coordination
- validation pipeline execution
- normalization pipeline execution
- storage synchronization
- merging cached and downloaded data
- enforcing internal schema consistency

Possible orchestration components:

- DataManager
- HistoricalDataService
- MarketDataService

---

## Storage Philosophy

The local storage layer should persist normalized internal market data rather than raw provider-specific responses.

Advantages:

- unified downstream processing
- provider independence
- simpler backtesting integration
- simpler analytics pipeline
- reduced schema fragmentation
- easier testing and validation

Optional future extension:

raw/ -> normalized/ -> derived/features/

for advanced data lineage and reproducibility workflows.

---

## Public Interfaces

- MarketDataProvider
- HistoricalDataFeed
- LiveDataFeed
- DataStorage
- DataValidator
- DataNormalizer
- DataManager