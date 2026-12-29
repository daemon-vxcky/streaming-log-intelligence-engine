"""This is a module which creates a configuration template with respect to each environment
"""
import os

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Final

DATA_ROOT: Final[Path] = Path('data')


class EnvironmentType(str, Enum):
    DEV = 'dev'
    STAGING = 'staging'
    PROD = 'prod'


@dataclass(frozen=True)
class Configuration:
    env: EnvironmentType
    raw_dir: Path
    bronze_path: Path
    silver_path: Path
    quarantine_path: Path
    duckdb_path: Path


def get_configuration(env: EnvironmentType | str | None = None) -> Configuration:
    """Method to create the configuration template.

    Args:
        env (EnvironmentType | str | None, optional): The current environment.

    Raises:
        ValueError: if the input given is not related to the supported environments it raises a ValueError

    Returns:
        Configuration: Configuration template specific to each environment.
    """
    if env is None:
        env = os.getenv('LOG_ENGINE_ENV', 'dev')
    if not isinstance(env, EnvironmentType) and isinstance(env, str):
        env = env.strip().lower()
        if env not in {member.value for member in EnvironmentType}:
            raise ValueError('Invalid value for environment, environment should be either of these: [dev, staging, prod]!')
        env = EnvironmentType(env)
    raw_dir = DATA_ROOT/env.value/'raw'
    bronze_path = DATA_ROOT/env.value/'bronze'
    silver_path = DATA_ROOT/env.value/'silver'
    quarantine_path = DATA_ROOT/env.value/'quarantine'
    duckdb_path = DATA_ROOT/env.value/'log_engine.duckdb'
    return Configuration(env=env, raw_dir=raw_dir, bronze_path=bronze_path, silver_path=silver_path, quarantine_path=quarantine_path, duckdb_path=duckdb_path)