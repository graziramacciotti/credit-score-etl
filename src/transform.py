"""
Transform step: validate, clean, and enrich the extracted data.

Applies data quality checks, handles edge cases, and adds
derived columns for analysis and reporting.
"""

import logging
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from config import PROFILE_SCHEMA

logger = logging.getLogger(__name__)


def validate_ranges(df: pd.DataFrame) -> pd.DataFrame:
    initial_count = len(df)
    mask = pd.Series(True, index=df.index)

    for field, spec in PROFILE_SCHEMA.items():
        if field in df.columns:
            mask &= df[field].between(spec["min"], spec["max"])

    # Validate score is within 0-1000
    if "score" in df.columns:
        mask &= df["score"].between(0, 1000)

    df_clean = df[mask].copy()
    removed = initial_count - len(df_clean)

    if removed > 0:
        logger.warning("Removed %d rows with out-of-range values", removed)
    else:
        logger.info("All %d rows passed range validation", initial_count)

    return df_clean


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    initial = len(df)
    df_clean = df.drop_duplicates()
    removed = initial - len(df_clean)

    if removed > 0:
        logger.info("Removed %d duplicate rows", removed)

    return df_clean


def add_risk_bracket(df: pd.DataFrame) -> pd.DataFrame:
    conditions = [
        df["score"] >= 800,
        df["score"] >= 600,
        df["score"] >= 400,
    ]
    labels = ["baixo", "medio", "alto"]

    df["risk_bracket"] = np.select(conditions, labels, default="muito_alto")
    return df


def add_debt_to_income_ratio(df: pd.DataFrame) -> pd.DataFrame:
    df["taxa_endividamento_pct"] = np.where(
        df["renda_mensal"] > 0,
        (df["dividas_totais"] / df["renda_mensal"] * 100).round(2),
        999.0,
    )
    return df


def add_metadata(df: pd.DataFrame) -> pd.DataFrame:
    df["extracted_at"] = datetime.now(timezone.utc).isoformat()
    df["pipeline_version"] = "1.0.0"
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Starting transformation on %d rows", len(df))

    df = validate_ranges(df)
    df = drop_duplicates(df)
    df = add_risk_bracket(df)
    df = add_debt_to_income_ratio(df)
    df = add_metadata(df)

    logger.info("Transformation complete: %d rows, %d columns", len(df), len(df.columns))
    return df
