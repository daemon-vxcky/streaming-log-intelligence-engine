# AI Code Review Guidelines — Streaming Log Intelligence Engine

## Stack & Context
- Python 3.10+, Polars 2.x (LazyFrame-first), DuckDB 2.0, Parquet, DSPy 3.5, FastAPI, Streamlit.
- Architecture: Bronze (nullable raw `Logs Table`) -> Silver (strict 13-col `Events Table` with `*_UNSPECIFIED` sentinels + DLQ quarantine) -> Gold (DuckDB views) -> DSPy triage.

## Strict Review Rules (BLOCK merge if violated)
1. **No row loops** over DataFrames/tables (must use vectorized Polars expressions or DuckDB SQL).
2. **No in-place mutations** of DataFrames/configs where immutable expressions apply.
3. **Python 3.10+ type hints** required on all function signatures and return types.
4. **Google-style docstrings** required on public functions/classes.
5. **Defensive edge cases**: empty inputs, nulls, UTC timestamps (`TIMESTAMPTZ`), and DLQ routing for corrupt records.
6. **No hardcoded secrets, API keys, or local absolute paths.**

## Nitpicks (APPROVE_WITH_NITS)
- Minor naming/readability polish, extra comments, or small refactors that do NOT break functionality, typing, or data contracts.
- Always respond in JSON with keys:
  - `"verdict"`: `"APPROVE"` | `"APPROVE_WITH_NITS"` | `"REQUEST_CHANGES"`
  - `"summary"`: short overall review
  - `"nits"`: list of strings (empty if none)