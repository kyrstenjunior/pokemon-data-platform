import json
from pathlib import Path

from src.utils.api_client import PokeAPIClient
from src.utils.config import BRONZE_DIR
from src.utils.logger import get_logger

logger = get_logger(__name__)

def extract_abilities():
    client = PokeAPIClient()
    output_dir = BRONZE_DIR / "abilities"
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        logger.info("Iniciando extração de Abilities...")
        abilities_list = client.get_paginated(endpoint="ability", limit=100)

        for item in abilities_list:
            ability_name = item["name"]
            detail = client.get(f"ability/{ability_name}")

            file_path = output_dir / f"{detail['id']:03d}_{ability_name}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(detail, f, ensure_ascii=False, indent=2)

            logger.info(f"Ability salva: {ability_name}")

        logger.info(f"Extração de Abilities finalizada!")

    finally:
        client.close()

if __name__ == "__main__":
    extract_abilities()