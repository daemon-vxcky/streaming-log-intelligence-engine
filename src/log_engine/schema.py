"""LOGS_SCHEMA consists of the blueprint of the Bronze Table Logs and EVENTS_SCHEMA is the Silver/Gold contracts.
"""
from enum import Enum
from typing import Final

import polars as pl


class LogType(str, Enum):
    LOG_TYPE_UNSPECIFIED = 'LOG_TYPE_UNSPECIFIED'
    ACCESS = 'ACCESS'
    SYSTEM_LOGS = 'SYSTEM'
    NETWORK_LOGS = 'NETWORK'
    SYSTEM_AUDIT = 'AUDIT'
    DATABASE = 'DATABASE'


class OperatingSystem(str, Enum):
    OS_TYPE_UNSPECIFIED = 'OS_TYPE_UNSPECIFIED'
    WINDOWS = 'OS_WINDOWS'
    LINUX = 'OS_LINUX'
    MAC = 'OS_DARWIN'


class RiskScore(str, Enum):
    RISK_UNSPECIFIED = 'RISK_UNSPECIFIED'
    LOW_RISK = 'LOW'
    MEDIUM_RISK = 'MEDIUM'
    HIGH_RISK = 'HIGH'
    CRITICAL = 'CRITICAL'

LOGS_SCHEMA: Final[dict[str, pl.DataType]] = {
    'log_id': pl.Int64,
    'log_type': pl.Enum([member.value for member in LogType]),
    'log_timestamp': pl.Datetime('us', 'UTC'),
    'timestamp_description': pl.String,
    'parser_type': pl.String,
    'creator': pl.String,
    'host': pl.String,
    'os_type': pl.Enum([member.value for member in OperatingSystem])
}

LOGS_REQUIRED_COLUMNS: Final[frozenset[str]] = frozenset({
    'log_id',
    'log_timestamp',
    'creator'
})

EVENTS_SCHEMA: Final[dict[str, pl.DataType]] = {
    'event_id': pl.Int64,
    'event_name': pl.String,
    'event_type': pl.String,
    'log_id': pl.Int64,
    'event_timestamp': pl.Datetime('us', 'UTC'),
    'timestamp_description': pl.String,
    'parser_type': pl.String,
    'creator': pl.String,
    'host': pl.String,
    'os_type': pl.Enum([member.value for member in OperatingSystem]),
    'risk_score': pl.Enum([member.value for member in RiskScore]),
    'is_malicious': pl.Boolean,
    'message': pl.String
}

EVENTS_REQUIRED_COLUMNS: Final[frozenset[str]] = frozenset({
    'event_id',
    'event_type',
    'log_id',
    'event_timestamp',
    'timestamp_description',
    'parser_type',
    'creator',
    'host',
    'os_type',
    'risk_score',
    'is_malicious',
    'message'
})