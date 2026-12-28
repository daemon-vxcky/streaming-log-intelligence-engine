"""This module ingests raw logs as bronze parquet data onto data/<running_environment>/bronze.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path

import polars as pl

from log_engine.config import get_configuration, EnvironmentType
from log_engine.schema import LOGS_SCHEMA


def ingest_raw_to_bronze(env: EnvironmentType | str | None = None) -> Path:
    """Method to ingest raw JSON Logs as Bronze Data Elements.

    Args:
        env (EnvironmentType | str | None, optional): The current running environment. Defaults to None.

    Raises:
        FileNotFoundError: If there are no raw logs.

    Returns:
        Path: The file path where the bronze events are stored.
    """
    config = get_configuration(env=env)
    raw_logs = sorted(config.raw_dir.glob('*.jsonl'))
    if not raw_logs:
        raise FileNotFoundError('There are no sample logs available, please run the generator script to generate some raw logs first!')
    lf = pl.scan_ndjson(raw_logs, schema=LOGS_SCHEMA)
    config.bronze_path.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now(timezone.utc).strftime('%Y_%m_%d_%H_%M_%S')
    filepath = config.bronze_path / f'{timestamp}.parquet'
    lf.sink_parquet(filepath)
    return filepath


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--env', type=str, default='dev', help='The current environment in which the application is running in, defaults to <dev>.')

    args = parser.parse_args()

    raw_logs_ingested_path = ingest_raw_to_bronze(env=args.env)
    print(f'Wrote to {raw_logs_ingested_path}!')


if __name__ == "__main__":
    main()