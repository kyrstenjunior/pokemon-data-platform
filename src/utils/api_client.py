import time
from typing import Any, Dict, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from src.utils.config import POKEAPI_BASE_URL, DEFAULT_TIMEOUT, MAX_RETRIES, REQUEST_DELAY
from src.utils.logger import get_logger

logger = get_logger(__name__)

class PokeAPIClient:
    def __init__(self):
        self.base_url = POKEAPI_BASE_URL
        self.client = httpx.Client(timeout=DEFAULT_TIMEOUT)

    @retry(
        stop=stop_after_attempt(MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        reraise=True
    )

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"

        logger.debug(f"Requesting: {url} | params={params}")

        response = self.client.get(url, params=params)
        response.raise_for_status()

        time.sleep(REQUEST_DELAY)

        return response.json()

    def get_paginated(self, endpoint: str, limit: int = 100, max_items: Optional[int] = None) -> list[Dict[str, Any]]:
        """
        EXTRAI TODOS OS RESULTADOS DE UM ENDPOINT PAGINADO
        """
        results = []
        offset = 0

        while True:
            params = {"limit": limit, "offset": offset}
            data = self.get(endpoint, params=params)

            batch = data.get("results", [])
            if not batch:
                break

            results.extend(batch)
            logger.info(f"[{endpoint}] Extraídos {len(results)} itens...")

            if max_items and len(results) >= max_items:
                results = results[:max_items]
                break

            if data.get("next") is None:
                break

            offset += limit

        return results

    def close(self):
        self.client.close()