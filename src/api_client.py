"""
Client for the Credit Score API (POST /score/calcular).

Shared across all three credit score projects.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Optional

import requests

logger = logging.getLogger(__name__)


class APIError(Exception):

    def __init__(self, message: str, status_code: Optional[int] = None):
        self.status_code = status_code
        super().__init__(message)


@dataclass
class FatorAnalise:

    fator: str
    descricao: str
    impacto: int
    tipo: str
    recomendacao: Optional[str] = None


@dataclass
class ScoreResult:

    id_consulta: str
    nome_cliente: str
    score: int
    nivel_risco: str
    mensagem: str
    fatores_positivos: list[FatorAnalise] = field(default_factory=list)
    fatores_negativos: list[FatorAnalise] = field(default_factory=list)
    recomendacoes: list[str] = field(default_factory=list)

    @classmethod
    def from_response(cls, data: dict) -> "ScoreResult":
        if "score" not in data:
            raise APIError("API response missing 'score' field")

        positivos = [FatorAnalise(**f) for f in data.get("fatores_positivos", [])]
        negativos = [FatorAnalise(**f) for f in data.get("fatores_negativos", [])]

        return cls(
            id_consulta=data.get("id_consulta", ""),
            nome_cliente=data.get("nome_cliente", ""),
            score=int(data["score"]),
            nivel_risco=data.get("nivel_risco", ""),
            mensagem=data.get("mensagem", ""),
            fatores_positivos=positivos,
            fatores_negativos=negativos,
            recomendacoes=data.get("recomendacoes", []),
        )


class CreditScoreAPI:

    MAX_RETRIES = 3
    BACKOFF_FACTOR = 1.5

    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()

    def calcular_score(self, profile: dict) -> ScoreResult:
        url = f"{self.base_url}/score/calcular"

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                response = self._session.post(
                    url, json=profile, timeout=self.timeout
                )
                response.raise_for_status()
                return ScoreResult.from_response(response.json())

            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response else None
                if status and 400 <= status < 500:
                    raise APIError(f"Client error: {e}", status_code=status)
                logger.warning(
                    "Attempt %d/%d failed: %s", attempt, self.MAX_RETRIES, e
                )

            except requests.exceptions.ConnectionError as e:
                logger.warning(
                    "Attempt %d/%d - connection error: %s",
                    attempt, self.MAX_RETRIES, e,
                )

            except requests.exceptions.Timeout:
                logger.warning(
                    "Attempt %d/%d - timed out", attempt, self.MAX_RETRIES
                )

            if attempt < self.MAX_RETRIES:
                wait = self.BACKOFF_FACTOR ** attempt
                time.sleep(wait)

        raise APIError(f"Failed after {self.MAX_RETRIES} attempts")

    def health_check(self) -> bool:
        try:
            resp = self._session.get(f"{self.base_url}/health", timeout=5)
            return resp.status_code == 200
        except requests.exceptions.RequestException:
            return False
