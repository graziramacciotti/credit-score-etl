"""
Centralized configuration for the ETL pipeline.

Loads settings from environment variables with sensible defaults.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"

DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# API
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Pipeline
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "500"))
DB_PATH = PROJECT_ROOT / os.getenv("DB_PATH", "data/credit_scores.db")

# Profile generation ranges (matches ClienteInput validation)
PROFILE_SCHEMA = {
    "idade": {"type": "int", "min": 18, "max": 100},
    "renda_mensal": {"type": "float", "min": 0.0, "max": 30000.0},
    "dividas_totais": {"type": "float", "min": 0.0, "max": 200000.0},
    "tempo_primeiro_credito_meses": {"type": "int", "min": 0, "max": 600},
    "consultas_ultimos_6_meses": {"type": "int", "min": 0, "max": 50},
    "quantidade_contas_bancarias": {"type": "int", "min": 0, "max": 10},
}

HISTORICO_OPTIONS = ["em_dia", "atraso_leve", "atraso_grave", "inadimplente"]
HISTORICO_WEIGHTS = [0.50, 0.25, 0.15, 0.10]
