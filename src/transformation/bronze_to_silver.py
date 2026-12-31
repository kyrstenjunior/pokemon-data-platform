import json
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from src.utils.config import BRONZE_DIR, SILVER_DIR
from src.utils.logger import get_logger

logger = get_logger(__name__)

def load_json_files(folder: Path) -> List[Dict[str, Any]]:
    """"Carrega todos os arquivos JSON de uma pasta."""
    data = []
    for file_path in sorted(folder.glob("*.json")):
        with open(file_path, "r", encoding="utf-8") as f:
            data.append(json.load(f))
    return data

def process_pokemon(pokemon_data: List[Dict[str, Any]]):
    """Processa os dados de Pokémon e gera as tabelas relacionadas."""

    pokemon_rows = []
    types_rows = []
    abilities_rows = []
    stats_rows = []

    for p in pokemon_data:
        # Tabela Principal
        pokemon_rows.append({
            "pokemon_id": p["id"],
            "name": p["name"],
            "height": p["height"],
            "weight": p["weight"],
            "base_experience": p.get("base_experience"),
            "order": p.get("order"),
            "is_default": p.get("is_default")
        })

        # Types (N:N)
        for t in p.get("types", []):
            types_rows.append({
                "pokemon_id": p["id"],
                "type_id": t["type"]["url"].rstrip("/").split("/")[-1],
                "type_name": t["type"]["name"],
                "slot": t["slot"]
            })

        # Abilities (N:N)
        for a in p.get("abilities", []):
            abilities_rows.append({
                "pokemon_id": p["id"],
                "ability_id": a["ability"]["url"].rstrip("/").split("/")[-1],
                "ability_name": a["ability"]["name"],
                "is_hidden": a["is_hidden"],
                "slot": a["slot"]
            })

        # Stats
        for s in p.get("stats", []):
            stats_rows.append({
                "pokemon_id": p["id"],
                "stat_name": s["stat"]["name"],
                "base_stat": s["base_stat"],
                "effort": s["effort"]
            })

    # Criar DataFrames
    df_pokemon = pd.DataFrame(pokemon_rows)
    df_pokemon_type = pd.DataFrame(types_rows)
    df_pokemon_abilities = pd.DataFrame(abilities_rows)
    df_pokemon_stats = pd.DataFrame(stats_rows)

    return df_pokemon, df_pokemon_type, df_pokemon_abilities, df_pokemon_stats

def process_types(types_data: List[Dict[str, Any]]) -> pd.DataFrame:
    rows = []

    for t in types_data:
        rows.append({
            "type_id": t["id"],
            "name": t["name"],
            "generation": t.get("generation", {}).get("name"),
            "damage_class": t.get("move_damage_class", {}).get("name") if t.get("move_damage_class") else None
        })
    return pd.DataFrame(rows)

def process_abilities(abilities_data: List[Dict[str, Any]]) -> pd.DataFrame:
    rows = []

    for a in abilities_data:
        # Pega a descrição em inglês (se existir)
        effect = None
        for entry in a.get("effect_entries", []):
            if entry.get("language", {}).get("name") == "en":
                effect = entry.get("short_effect")
                break

        rows.append({
            "ability_id": a["id"],
            "name": a["name"],
            "is_main_series": a.get("is_main_series"),
            "generation": a.get("generation", {}).get("name"),
            "short_effect": effect
        })

    return pd.DataFrame(rows)

def process_species(species_data: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Processa species e gera tabelas pokemon_species e generations"""
    species_rows = []
    generations_set = set()

    if not species_data:
        # Retorna DataFrames vazios com as colunas corretas
        df_species = pd.DataFrame(columns=[
            "species_id", "name", "generation_name", "evolution_chain_id",
            "is_legendary", "is_mythical", "is_baby", "capture_rate",
            "base_happiness", "growth_rate_name", "color_name",
            "habitat_name", "shape_name"
        ])
        df_generations = pd.DataFrame(columns=[
            "generation_id", "generation_name", "display_name"
        ])
        return df_species, df_generations

    for s in species_data:
        generation_name = s.get("generation", {}).get("name")
        evolution_chain_url = s.get("evolution_chain", {}).get("url", "")
        evolution_chain_id = None

        if evolution_chain_url:
            evolution_chain_id = evolution_chain_url.rstrip("/").split("/")[-1]

        # Generation
        if generation_name:
            generations_set.add(generation_name)

        species_rows.append({
            "species_id": s["id"],
            "name": s["name"],
            "generation_name": generation_name,
            "evolution_chain_id": int(evolution_chain_id) if evolution_chain_id else None,
            "is_legendary": s.get("is_legendary", False),
            "is_mythical": s.get("is_mythical", False),
            "is_baby": s.get("is_baby", False),
            "capture_rate": s.get("capture_rate"),
            "base_happiness": s.get("base_happiness"),
            "growth_rate_name": s.get("growth_rate", {}).get("name"),
            "color_name": s.get("color", {}).get("name"),
            "habitat_name": s.get("habitat", {}).get("name") if s.get("habitat") else None,
            "shape_name": s.get("shape", {}).get("name") if s.get("shape") else None
        })

        df_species = pd.DataFrame(species_rows)

        # Tabela de generations
        generations_rows = []
        for idx, gen_name in enumerate(sorted(generations_set), start=1):
            # generation-i -> Generation I
            display = gen_name.replace("generation-", "Generation ").upper()
            generations_rows.append({
                "generation_id": idx,
                "generation_name": gen_name,
                "display_name": display
            })

        df_generations = pd.DataFrame(generations_rows)

        return df_species, df_generations

def save_parquet(df: pd.DataFrame, name: str):
    """Salva um DataFrame em Parquet na camada Silver"""
    output_path = SILVER_DIR / f"{name}.parquet"
    df.to_parquet(output_path, index=False)
    logger.info(f"Salvo: {output_path} | {len(df)} registros")

def bronze_to_silver():
    logger.info("Iniciando transformação Bronze -> Silver...")

    # Garante que a pasta existe
    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Carregar dados brutos
    logger.info("Carregando arquivos da camada Bronze...")
    pokemon_data = load_json_files(BRONZE_DIR / "pokemon")
    types_data = load_json_files(BRONZE_DIR / "types")
    abilities_data = load_json_files(BRONZE_DIR / "abilities")
    species_data = load_json_files(BRONZE_DIR / "species")

    logger.info(f"Pokémons carregados: {len(pokemon_data)}")
    logger.info(f"Types carregados: {len(types_data)}")
    logger.info(f"Abilities carregados: {len(abilities_data)}")
    logger.info(f"Species carregadas: {len(species_data)}")

    # 2. Processar
    df_pokemon, df_pokemon_types, df_pokemon_abilities, df_pokemon_stats = process_pokemon(pokemon_data)
    df_types = process_types(types_data)
    df_abilities = process_abilities(abilities_data)
    df_species, df_generations = process_species(species_data)

    # 3. Salvar em Parquet
    save_parquet(df_pokemon, "pokemon")
    save_parquet(df_pokemon_types, "pokemon_types")
    save_parquet(df_pokemon_abilities, "pokemon_abilities")
    save_parquet(df_pokemon_stats, "pokemon_stats")
    save_parquet(df_types, "types")
    save_parquet(df_abilities, "abilities")
    save_parquet(df_species, "pokemon_species")
    save_parquet(df_generations, "generations")

    logger.info("Transformação Bronze -> Silver finalizada com sucesso!")

if __name__ == "__main__":
    bronze_to_silver()