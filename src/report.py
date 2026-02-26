"""
Report step: generate a plain-text summary of pipeline results.
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from config import REPORTS_DIR

logger = logging.getLogger(__name__)


def generate_report(df: pd.DataFrame, inserted: int) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    score_stats = df["score"].describe()
    risk_counts = df["risk_bracket"].value_counts().to_dict()
    historico_counts = df["historico_pagamentos"].value_counts().to_dict()
    debt_ratio_avg = df["taxa_endividamento_pct"].mean()

    lines = [
        "=" * 60,
        "CREDIT SCORE ETL — PIPELINE REPORT",
        "=" * 60,
        f"Generated at: {timestamp}",
        f"Records processed: {len(df)}",
        f"Records loaded to database: {inserted}",
        "",
        "— Score Statistics —",
        f"  Mean:   {score_stats['mean']:.0f}",
        f"  Median: {score_stats['50%']:.0f}",
        f"  Std:    {score_stats['std']:.0f}",
        f"  Min:    {score_stats['min']:.0f}",
        f"  Max:    {score_stats['max']:.0f}",
        "",
        "— Risk Distribution —",
    ]

    for bracket in ["baixo", "medio", "alto", "muito_alto"]:
        count = risk_counts.get(bracket, 0)
        pct = count / len(df) * 100 if len(df) > 0 else 0
        bar = "#" * int(pct / 2)
        lines.append(f"  {bracket:<12} {count:>4}  ({pct:5.1f}%)  {bar}")

    lines.extend([
        "",
        "— Payment History Distribution —",
    ])

    for hist in ["em_dia", "atraso_leve", "atraso_grave", "inadimplente"]:
        count = historico_counts.get(hist, 0)
        pct = count / len(df) * 100 if len(df) > 0 else 0
        lines.append(f"  {hist:<16} {count:>4}  ({pct:5.1f}%)")

    lines.extend([
        "",
        "— Derived Metrics —",
        f"  Avg Debt-to-Income Ratio: {debt_ratio_avg:.1f}%",
        "",
        "=" * 60,
    ])

    return "\n".join(lines)


def save_report(report: str) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_path = REPORTS_DIR / f"summary_{timestamp}.txt"
    latest_path = REPORTS_DIR / "summary_latest.txt"

    report_path.write_text(report)
    latest_path.write_text(report)

    logger.info("Report saved to %s", report_path)
    return report_path
