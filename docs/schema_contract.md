# Schema Contract

Data contract for the **Streaming Log Intelligence Engine** (Bronze raw logs and Silver/Gold normalized events).

## 1. Logs Table (Bronze / Raw)

Accepts incomplete upstream payloads without dropping raw evidence on ingest.

| Attribute Name | Attribute Type | DuckDB Type | Parquet Type | Polars Type | Nullable |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `log_id` | integer | `BIGINT` | `INT64` | `pl.Int64` | No |
| `log_type` | enum | `ENUM` | `BYTE_ARRAY` | `pl.Enum` / `pl.Categorical` | Yes |
| `log_timestamp` | datetime | `TIMESTAMPTZ` | `INT64` | `pl.Datetime('us', 'UTC')` | No |
| `timestamp_description` | string | `VARCHAR` | `STRING` | `pl.String` | Yes |
| `parser_type` | string | `VARCHAR` | `STRING` | `pl.String` | Yes |
| `creator` | string | `VARCHAR` | `STRING` | `pl.String` | No |
| `host` | string | `VARCHAR` | `STRING` | `pl.String` | Yes |
| `os_type` | enum | `ENUM` | `BYTE_ARRAY` | `pl.Enum` / `pl.Categorical` | Yes |

## 2. Events Table (Silver / Gold — Normalized UDM)

Normalized events linked back to raw logs via `log_id`. Missing or unknown values from the Bronze layer map deterministically to `*_UNSPECIFIED` enum sentinels or defaults during the Polars 2.x transform.

| Attribute Name | Attribute Type | DuckDB Type | Parquet Type | Polars Type | Nullable |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `event_id` | integer | `BIGINT` | `INT64` | `pl.Int64` | No |
| `event_name` | string | `VARCHAR` | `STRING` | `pl.String` | Yes |
| `event_type` | string | `VARCHAR` | `STRING` | `pl.String` | No |
| `log_id` | integer | `BIGINT` | `INT64` | `pl.Int64` | No |
| `event_timestamp` | datetime | `TIMESTAMPTZ` | `INT64` | `pl.Datetime('us', 'UTC')` | No |
| `timestamp_description` | string | `VARCHAR` | `STRING` | `pl.String` | No |
| `parser_type` | string | `VARCHAR` | `STRING` | `pl.String` | No |
| `creator` | string | `VARCHAR` | `STRING` | `pl.String` | No |
| `host` | string | `VARCHAR` | `STRING` | `pl.String` | No |
| `os_type` | enum | `ENUM` | `BYTE_ARRAY` | `pl.Enum` / `pl.Categorical` | No |
| `risk_score` | enum | `ENUM` | `BYTE_ARRAY` | `pl.Enum` / `pl.Categorical` | No |
| `is_malicious` | bool | `BOOLEAN` | `BOOLEAN` | `pl.Boolean` | No |
| `message` | string | `VARCHAR` | `STRING` | `pl.String` | No |