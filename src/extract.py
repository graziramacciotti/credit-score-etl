"""
Extract step: generate synthetic profiles and collect credit scores.

Produces randomized ClienteInput-compatible profiles and retrieves
their scores from the Credit Score API.
"""

import logging
import random
import re

import pandas as pd
from faker import Faker

from api_client import CreditScoreAPI, APIError
from config import PROFILE_SCHEMA, HISTORICO_OPTIONS, HISTORICO_WEIGHTS

logger = logging.getLogger(__name__)
fake = Faker("pt_BR")

def clean_name(name: str) -> str:
    return re.sub(r"^(Sr\.|Sra\.|Srta\.|Dr\.|Dra\.)\s*", "", name).strip()

def generate_profile() -> dict:
    renda = round(random.uniform(1200, 30000), 2)
    max_divida = renda * random.uniform(0.5, 15)

    profile = {
        "nome": clean_name(fake.name()),
        "idade": random.randint(
            PROFILE_SCHEMA["idade"]["min"],
            PROFILE_SCHEMA["idade"]["max"],
        ),
        "renda_mensal": renda,
        "dividas_totais": round(random.uniform(0, max_divida), 2),
        "historico_pagamentos": random.choices(
            HISTORICO_OPTIONS, weights=HISTORICO_WEIGHTS, k=1
        )[0],
        "tempo_primeiro_credito_meses": random.randint(
            PROFILE_SCHEMA["tempo_primeiro_credito_meses"]["min"],
            PROFILE_SCHEMA["tempo_primeiro_credito_meses"]["max"],
        ),
        "consultas_ultimos_6_meses": random.randint(0, 15),
        "quantidade_contas_bancarias": random.randint(
            PROFILE_SCHEMA["quantidade_contas_bancarias"]["min"],
            PROFILE_SCHEMA["quantidade_contas_bancarias"]["max"],
        ),
    }
    return profile


def extract_scores(
    api: CreditScoreAPI,
    batch_size: int,
    progress_interval: int = 50,
) -> pd.DataFrame:

    results: list[dict] = []
    failed = 0

    for i in range(batch_size):
        profile = generate_profile()

        try:
            result = api.calcular_score(profile)
            row = {
                "nome": profile["nome"],
                "idade": profile["idade"],
                "renda_mensal": profile["renda_mensal"],
                "dividas_totais": profile["dividas_totais"],
                "historico_pagamentos": profile["historico_pagamentos"],
                "tempo_primeiro_credito_meses": profile["tempo_primeiro_credito_meses"],
                "consultas_ultimos_6_meses": profile["consultas_ultimos_6_meses"],
                "quantidade_contas_bancarias": profile["quantidade_contas_bancarias"],
                "score": result.score,
                "nivel_risco": result.nivel_risco,
            }
            results.append(row)

        except APIError as e:
            logger.warning("Profile %d failed: %s", i, e)
            failed += 1
            continue

        if (i + 1) % progress_interval == 0:
            logger.info("Extracted %d/%d profiles", i + 1, batch_size)

    logger.info(
        "Extraction complete: %d succeeded, %d failed out of %d",
        len(results), failed, batch_size,
    )
    return pd.DataFrame(results)
