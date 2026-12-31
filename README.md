# ⚡ Pokémon Data Platform
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pokemon-data-platform.streamlit.app)

Pipeline end-to-end de Engenharia de Dados com arquitetura **Medallion (Bronze → Silver → Gold)** usando **PokeAPI**, **Python**, **Parquet**, **DuckDB**, **dbt Core**, **GitHub Actions** e **Streamlit**.

> Projeto desenvolvido como parte dos meus estudos de Engenharia de Dados, com foco em reprodutibilidade, testes de qualidade de dados e clareza arquitetural.

## Arquitetura (Medallion)

```mermaid
flowchart LR
    API[PokeAPI] --> B[Bronze Layer<br/>JSON/Parquet bruto]
    B --> S[Silver Layer<br/>Parquet normalizado]
    S --> G[Gold Layer - dbt + DuckDB<br/>dim / fact / agg + tests]
    S -.-> APP[Streamlit Dashboard]
    CI[GitHub Actions + Makefile] -. orquestra .-> B
    CI -.-> S
    CI -.-> G
```

* **Bronze (data/bronze/)**: Extração bruta da PokeAPI em JSON com paginação, retry exponencial e delay entre requisições.
* **Silver (data/silver/)**: Dados limpos, tipados e normalizados em modelo relacional salvo em Parquet (pokemon, pokemon_types, pokemon_abilities, pokemon_stats, types, abilities).
* **Gold (data/gold/)**: Camada analítica construída com dbt Core + DuckDB (dim_pokemon, fact_pokemon_stats, agg_stats_by_type) validada por testes automatizados (unique, not_null).
* **Visualização (streamlit_app/app.py)**: Dashboard interativo construído com Streamlit e Plotly.

## 🌐 Demonstração ao vivo

Acesse o dashboard interativo em produção:
**[pokemon-data-platform.streamlit.app](https://pokemon-data-platform.streamlit.app)**

---

## 🛠️ Stack Tecnológica

* **Linguagem:** Python 3.12+
* **Ingestão:** httpx, tenacity, rich
* **Armazenamento / Analytics:** Parquet (pyarrow), DuckDB
* **Transformação & Qualidade:** dbt-core, dbt-duckdb
* **Orquestração & CI/CD:** Makefile, GitHub Actions
* **Visualização:** Streamlit, Plotly

---

## 📂 Estrutura do Projeto

```text
pokemon-data-platform/
├── .github/
│   └── workflows/          # Pipeline de CI no GitHub Actions
├── data/
│   ├── bronze/             # Dados brutos (ignorados no Git)
│   ├── silver/             # Tabelas normalizadas em Parquet (ignoradas no Git)
│   └── gold/               # Banco DuckDB e artefatos Gold (ignorados no Git)
├── dbt/
│   ├── models/
│   │   ├── staging/        # Leitura e tipagem da camada Silver
│   │   └── marts/          # Modelos dimensionais/analíticos (Gold) + schema.yml
│   ├── dbt_project.yml
│   └── profiles.yml
├── docs/
│   └── decisions.md        # Registro de decisões técnicas (ADRs)
├── src/
│   ├── ingestion/          # Scripts de extração da PokeAPI (Bronze)
│   ├── transformation/     # Scripts de limpeza e normalização (Silver)
│   └── utils/              # Cliente HTTP, configurações e logger
├── streamlit_app/
│   └── app.py              # Dashboard interativo
├── Makefile                # Atalhos para execução do pipeline
├── requirements.txt        # Dependências do projeto
└── README.md
```

---

## 🚀 Como Rodar Localmente

### 1. Clonar o repositório e criar o ambiente virtual

```bash
git clone https://github.com/kyrstenjunior/pokemon-data-platform.git
cd pokemon-data-platform

python -m venv local-env
```

Ative o ambiente virtual:

* **Windows (PowerShell):**
  ```powershell
  .\local-env\Scripts\Activate.ps1
  ```
* **Linux / macOS:**
  ```bash
  source local-env/bin/activate
  ```

### 2. Instalar as dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Executar o Pipeline

Você pode rodar os comandos via Python diretamente (recomendado no Windows se não tiver o `make` instalado) ou via `Makefile`:

**Ingestão (Camada Bronze):**
```bash
python -m src.ingestion.extract_pokemon
python -m src.ingestion.extract_types
python -m src.ingestion.extract_abilities
python -m src.ingestion.extract_species
```

**Transformação (Camada Silver):**
```bash
python -m src.transformation.bronze_to_silver
```

**Modelagem e Testes (Camada Gold - dbt + DuckDB):**
```bash
dbt run --project-dir dbt --profiles-dir dbt
dbt test --project-dir dbt --profiles-dir dbt
```

### 4. Executar o Dashboard (Streamlit)

```bash
streamlit run streamlit_app/app.py
```

O dashboard abrirá automaticamente no navegador em `http://localhost:8501`.

---

## ✅ Qualidade de Dados e CI

O projeto conta com testes automatizados no **dbt** (`models/marts/schema.yml`) garantindo unicidade e preenchimento obrigatório das chaves e métricas principais:

* `not_null` e `unique` em `dim_pokemon.pokemon_id`
* `not_null` em `dim_pokemon.pokemon_name`
* `not_null` e `unique` em `fact_pokemon_stats.pokemon_id`
* `not_null` em `fact_pokemon_stats.total_base_stat`
* `not_null` e `unique` em `agg_stats_by_type.type_name`
* `not_null` e `unique` em `agg_stats_by_generation.generation_name`

O workflow no **GitHub Actions** executa a validação contínua garantindo que o pipeline e os testes do dbt passem sem erros a cada alteração.

---

## 🧭 Decisões Técnicas

Todas as escolhas arquiteturais e trade-offs do projeto estão documentados em [`docs/decisions.md`](docs/decisions.md).

---

## 🔮 Próximos Passos (v2)

* Conectar o dashboard Streamlit diretamente às tabelas Gold do DuckDB (ou adicionar um dataset de exemplo leve para deploy público contínuo).
* Evoluir o processamento para **PySpark / Databricks** em uma segunda versão do projeto.
* Expandir a ingestão para incluir todos os Pokémon (`POKEMON_LIMIT = None`).

---

## 👤 Autor
Desenvolvido por **Kyrsten Júnior** — [GitHub](https://github.com/kyrstenjunior)