from pathlib import Path

# Caminhos base
ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
BRONZE_DIR = ROOT_DIR / "bronze"
SILVER_DIR = ROOT_DIR / "silver"
GOLD_DIR = ROOT_DIR / "gold"

# PokeAPI
POKEAPI_BASE_URL = "https://pokeapi.co/api/v2/"
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3

# Controle de volume (importante para não demorar horas)
# Coloque None para extrair tudo
POKEMON_LIMIT = 151    # 1ª geração (bom para começar)

# Delay entre as requisições
REQUEST_DELAY = 0.2