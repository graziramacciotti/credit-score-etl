"""
Load step: store transformed data in SQLite.

Handles database creation, schema management, and data insertion.
"""

import logging
import sqlite3
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS credit_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    idade INTEGER NOT NULL,
    renda_mensal REAL NOT NULL,
    dividas_totais REAL NOT NULL,
    historico_pagamentos TEXT NOT NULL,
    tempo_primeiro_credito_meses INTEGER NOT NULL,
    consultas_ultimos_6_meses INTEGER NOT NULL,
    quantidade_contas_bancarias INTEGER NOT NULL,
    score INTEGER NOT NULL,
    nivel_risco TEXT NOT NULL,
    risk_bracket TEXT NOT NULL,
    taxa_endividamento_pct REAL,
    extracted_at TEXT NOT NULL,
    pipeline_version TEXT NOT NULL
)
"""

CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_score ON credit_scores (score)",
    "CREATE INDEX IF NOT EXISTS idx_risk ON credit_scores (risk_bracket)",
    "CREATE INDEX IF NOT EXISTS idx_historico ON credit_scores (historico_pagamentos)",
]


def init_database(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.execute(CREATE_TABLE)
        for idx_sql in CREATE_INDEXES:
            conn.execute(idx_sql)
        conn.commit()

    logger.info("Database initialized at %s", db_path)


def load_to_database(df: pd.DataFrame, db_path: Path) -> int:
  
    init_database(db_path)

    with sqlite3.connect(db_path) as conn:
        rows_before = conn.execute("SELECT COUNT(*) FROM credit_scores").fetchone()[0]
        df.to_sql("credit_scores", conn, if_exists="append", index=False)
        rows_after = conn.execute("SELECT COUNT(*) FROM credit_scores").fetchone()[0]
        inserted = rows_after - rows_before

    logger.info("Loaded %d rows into database (total: %d)", inserted, rows_after)
    return inserted


def query_all(db_path: Path) -> pd.DataFrame:
    """Read the full credit_scores table into a DataFrame."""
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql("SELECT * FROM credit_scores", conn)


def query_summary(db_path: Path) -> dict:
    """Return quick summary statistics from the database."""
    with sqlite3.connect(db_path) as conn:
        total = conn.execute("SELECT COUNT(*) FROM credit_scores").fetchone()[0]
        avg_score = conn.execute("SELECT AVG(score) FROM credit_scores").fetchone()[0]
        brackets = conn.execute(
            "SELECT risk_bracket, COUNT(*) FROM credit_scores GROUP BY risk_bracket"
        ).fetchall()
        historico = conn.execute(
            "SELECT historico_pagamentos, COUNT(*) FROM credit_scores GROUP BY historico_pagamentos"
        ).fetchall()

    return {
        "total_records": total,
        "avg_score": round(avg_score, 2) if avg_score else 0,
        "risk_brackets": dict(brackets),
        "historico_dist": dict(historico),
    }
