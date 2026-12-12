import json
from pathlib import Path

from src.utils.api_client import PokeAPIClient
from src.utils.config import BRONZE_DIR, POKEMON_LIMIT
from src.utils.logger import get_logger

logger = get_logger(__name__)

def extract_pokemon():
    client = PokeAPIClient()
    output_dir = BRONZE_DIR / "pokemon"
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        logger.info("Iniciando extração da lista de Pokémon...")
        pokemon_list = client.get_paginated(
            endpoint="pokemon",
            limit=100,
            max_items=POKEMON_LIMIT
        )

        logger.info(f"Total de Pokémon a detalhar: {len(pokemon_list)}")

        for idx, item in enumerate(pokemon_list, start=1):
            pokemon_name = item["name"]
            detail = client.get(f"pokemon/{pokemon_name}")

            file_path = output_dir / f"{detail['id']:04d}_{pokemon_name}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(detail, f, ensure_ascii=False, indent=2)

            if idx % 20 == 0 or idx == len(pokemon_list):
                logger.info(f"Progresso: {idx}/{len(pokemon_list)} Pokémons salvos")

        logger.info("Extração de Pokémon finalizada com sucesso!")

    finally:
        client.close()

if __name__ == "__main__":
    extract_pokemon()