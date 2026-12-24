"""This module generates raw logs and stores them onto data/<running_environment>/raw.
"""
import argparse
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone
import json

from log_engine.config import get_configuration
from log_engine.schema import LogType, OperatingSystem

from pathlib import Path
import random
import time
from typing import Any

VALID_LOG_TYPES: tuple = tuple(
    member.value for member in LogType if member!=LogType.LOG_TYPE_UNSPECIFIED
)

VALID_OS_TYPES: tuple = tuple(
    member.value for member in OperatingSystem if member!=OperatingSystem.OS_TYPE_UNSPECIFIED
)

SAMPLE_HOSTS: tuple = (
    'web-dev-01',
    'db-test-01',
    'auth-gateway-test-01',
    'demo-node-01',
    'demo-node-02',
    'demo-node-03'
)

SAMPLE_PARSERS: tuple = (
    'syslog_v1',
    'json_structured',
    'audit_v1',
    'browser_v1'
)

def _build_log(log_id: int, creator: str, corrupted: bool, random_choice: random.Random) -> dict[str, Any]:
    """Helper function to build the raw log

    Args:
        log_id (int): Unique identifier of the log.
        creator (str): Resource which created the log.
        corrupted (bool): Boolean flag to identify if the log is corrupted or not.
        random_choice (random.Random): Instance of random.Random

    Returns:
        dict[str, Any]: Outputs the raw log.
    """
    if corrupted:
        log_type = LogType.LOG_TYPE_UNSPECIFIED.value
        os_type = OperatingSystem.OS_TYPE_UNSPECIFIED.value
        host = None
        parser_type = 'PARSER_UNSPECIFIED'
        timestamp_description = 'TIMESTAMP_UNSPECIFIED'
    else:
        log_type = random_choice.choice(VALID_LOG_TYPES)
        os_type = random_choice.choice(VALID_OS_TYPES)
        host = random_choice.choice(SAMPLE_HOSTS)
        parser_type = random_choice.choice(SAMPLE_PARSERS)
        timestamp_description = 'event_ingested'

    return {
        'log_id': log_id,
        'log_type': log_type,
        'log_timestamp': datetime.now(timezone.utc).isoformat(),
        'timestamp_description': timestamp_description,
        'parser_type': parser_type,
        'creator': creator,
        'host': host,
        'os_type': os_type,
    }

def generate_logs(
        batch_size: int = 100,
        corrupted_rate: float = 0.05,
        start_id: int = 1,
        creator: str = 'synthetic_log_generator',
        seed: int | None = None

) -> list[dict[str, Any]]:
    """Module to Generate the Logs in batches.

    Args:
        batch_size (int, optional): The batch size. Defaults to 100.
        corrupted_rate (float, optional): Percentage of logs which are to be corrupted. Defaults to 0.05.
        start_id (int, optional): The starting value for log_id. Defaults to 1.
        creator (str, optional): Resource which created the logs. Defaults to 'synthetic_log_generator'.
        seed (int | None, optional): The seed to be passed for the random choice. Defaults to None.

    Raises:
        ValueError: When batch_size is negative.
        ValueError: When corrupted rate is not in the range [0,1].

    Returns:
        list[dict[str, Any]]: returns the list of logs generated
    """

    if batch_size<=0:
        raise ValueError('batch_size must be a positive integer greater than zero')
    if not (corrupted_rate<=1.0 and corrupted_rate>=0.0):
        raise ValueError('corrupted_rate must be between 0.0 and 1.0')

    random_seed = random.Random(seed)

    return [
        _build_log(
            log_id = start_id + offset,
            creator=creator,
            corrupted = (random_seed.random() < corrupted_rate),
            random_choice=random_seed
        )
        for offset in range(batch_size)
    ]

def streaming_logs(
        batch_size: int = 100,
        corrupted_rate: float = 0.05,
        max_batches: int | None = None,
        interval_seconds: float = 2.0,
        start_id: int = 1,
        creator: str = 'synthetic_log_generator',
        seed: int | None = None,
) -> Iterator[list[dict[str, Any]]]:
    """Method to create logs in multiple batches.

    Args:
        batch_size (int, optional): The size of each log batch. Defaults to 100.
        corrupted_rate (float, optional): Percentage of corrupted logs. Defaults to 0.05.
        max_batches (int | None, optional): Maximum number of batches. Defaults to None.
        interval_seconds (float, optional): The interval between each logs. Defaults to 2.0.
        start_id (int, optional): Starting value of log_id. Defaults to 1.
        creator (str, optional): Resource which created the log. Defaults to 'synthetic_log_generator'.
        seed (int | None, optional): Seed to be passed to random number choice. Defaults to None.

    Raises:
        ValueError: If max_batches is not a positive integer.
        ValueError: If interval seconds is negative.

    Yields:
        Iterator[list[dict[str, Any]]]: Batch of synthetic raw log records.
    """

    if max_batches is not None and max_batches<=0:
        raise ValueError('max_batches should be a positive integer')
    if interval_seconds<0.0:
        raise ValueError('interval_seconds must be greater than or equal to 0.0')

    current_id = start_id
    current_batch = 0

    while max_batches is None or current_batch < max_batches:
        yield generate_logs(
            batch_size=batch_size,
            corrupted_rate=corrupted_rate,
            start_id=current_id,
            creator=creator,
            seed=seed+current_batch if seed is not None else None,
        )
        current_id+=batch_size
        current_batch+=1

        if max_batches is None or current_batch < max_batches:
            time.sleep(interval_seconds)

def write_batch(
        records: Iterable,
        output_dir: Path,
        batch_index: int,
) -> Path:
    """Method to dump the raw logs

    Args:
        records (Iterable): The set of records to be dumped.
        output_dir (Path): The path of the directory where the records would be dumped.
        batch_index (int): The index of the batch which is being dumped.

    Returns:
        Path: The path of the file where the logs were dumped.
    """
    
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime('%Y_%m_%d_%H_%M_%S')
    filepath = output_dir/f'{timestamp}_{batch_index:04d}.jsonl'

    with open(mode='w',file=filepath, encoding='utf-8') as raw_logs_file:
        for raw_log in records:
            raw_logs_file.write(json.dumps(raw_log)+'\n')

    return filepath

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--creator', type=str, default='custom_host_synthetic_logger', help='Name of the resource creating the logs, defaults to <custom_host_synthetic_logger>.')
    parser.add_argument('--batch-size', type=int, default=100, help='No of logs to be generated in one batch, defaults to 100.')
    parser.add_argument('--max-batches', type=int, default=5, help='No of batches of logs to be generated, defaults to 5.')
    parser.add_argument('--corrupted-rate', type=float, default=0.05, help='The percentage of logs to be corrupted, defaults to 5 percent.')
    parser.add_argument('--env', type=str, default='dev', help='The current environment in which the application is running in, defaults to <dev>.')
    parser.add_argument('--interval-seconds', type=float, default=2.0, help='The time duration between generation of each set of logs, defaults to 2 seconds.')
    parser.add_argument('--seed', type=int, default=42, help='The random function seed value, defaults to 42.')

    args = parser.parse_args()

    output_dir_path = get_configuration(args.env).raw_dir

    logs_generated = streaming_logs(
        batch_size=args.batch_size,
        corrupted_rate=args.corrupted_rate,
        max_batches=args.max_batches,
        interval_seconds=args.interval_seconds,
        creator=args.creator,
        seed=args.seed,    
    )
    for batch_index, records in enumerate(logs_generated, start=1):
        written_path = write_batch(
            records=records,
            output_dir=output_dir_path,
            batch_index=batch_index
        )
        print(f'Wrote {len(records)} to {written_path}!')
    

if __name__=="__main__":
    main()