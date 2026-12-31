import json
from pathlib import Path

from src.utils.api_client import PokeAPIClient
from src.utils.config import BRONZE_DIR, POKEMON_LIMIT
from src.utils.logger import get_logger

logger = get_logger(__name__)

def extract_species():
    client = PokeAPIClient()
    output_dir = BRONZE_DIR / "species"
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        logger.info("Iniciando extração de Species...")
        species_list = client.get_paginated(
            endpoint="pokemon-species",
            limit=100,
            max_items=POKEMON_LIMIT
        )

        logger.info(f"Total de Species a detalhar: {len(species_list)}")

        for idx, item in enumerate(species_list, start=1):
            species_name = item["name"]
            detail = client.get(f"pokemon-species/{species_name}")

            file_path = output_dir / f"{detail['id']:04d}_{species_name}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(detail, f, ensure_ascii=False, indent=2)

            if idx % 20 == 0 or idx == len(species_list):
                logger.info(f"Progresso: {idx}/{len(species_list)} Species salvas")

        logger.info(f"Extração de Species finalizada com sucesso!")

    finally:
        client.close()

if __name__ == "__main__":
    extract_abilities()