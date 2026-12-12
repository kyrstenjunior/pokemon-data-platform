import json
from pathlib import Path

from src.utils.api_client import PokeAPIClient
from src.utils.config import BRONZE_DIR, POKEMON_LIMIT
from src.utils.logger import get_logger

logger = get_logger(__name__)

def extract_types():
    client = PokeAPIClient()
    output_dir = BRONZE_DIR / "types"
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        logger.info("Iniciando extração de Types...")
        types_list = client.get_paginated(endpoint="type", limit=100)
        
        for item in types_list:
            type_name = item["name"]
            detail = client.get(f"type/{type_name}")

            file_path = output_dir / f"{detail['id']:02d}_{type_name}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(detail, f, ensure_ascii=False, indent=2)

            logger.info(f"Type salvo: {type_name}")

        logger.info("Extração de Types finalizada com sucesso!")

    finally:
        client.close()
        
if __name__ == "__main__":
    extract_types()