# Decisões Técnicas (ADRs)

Este documento registra as principais decisões de arquitetura, ferramentas e trade-offs adotados na **v1** da *Pokémon Data Platform*.

---

## ADR 001 — Stack 100% gratuita e serverless (Parquet + DuckDB + dbt-duckdb)

* **Contexto:** O projeto tem objetivo de portfólio e aprendizado prático, sem necessidade de custos com infraestrutura cloud contínua (data warehouse gerenciado ou clusters).
* **Decisão:** Utilizar arquivos **Parquet** na camada Silver e **DuckDB** como motor analítico local integrado ao **dbt Core** (`dbt-duckdb`) na camada Gold.
* **Consequências:**
  * *Positivas:* Execução extremamente rápida tanto localmente quanto no GitHub Actions, custo zero e SQL analítico moderno com suporte nativo a leitura de Parquet.
  * *Limitações:* Escopo single-node, adequado para volumes pequenos/médios (como os dados da PokeAPI).

---

## ADR 002 — Escopo enxuto na v1 (sem PySpark, Databricks, Grafana ou Hadoop)

* **Contexto:** Para iniciar os estudos de Engenharia de Dados, tentar adotar ferramentas distribuídas complexas logo na primeira entrega pode mascarar fundamentos essenciais.
* **Decisão:** Focar a v1 em fundamentos sólidos: ingestão idempotente com *retry* e *rate limit* (`httpx` + `tenacity`), modelagem relacional (Silver), modelagem dimensional e testes de qualidade com dbt (Gold), CI automatizado e visualização.
* **Consequências:** Projeto entregável, fácil de explicar e com base pronta para evoluir para **PySpark / Databricks** em uma v2.

---

## ADR 003 — Limite inicial de 151 Pokémon (`POKEMON_LIMIT = 151`)

* **Contexto:** A PokeAPI possui mais de 1.300 Pokémon; fazer requisições detalhadas para todos com delay educado levaria vários minutos durante testes e desenvolvimento.
* **Decisão:** Configurar `POKEMON_LIMIT = 151` (1ª geração) como padrão em `src/utils/config.py`, mantendo a opção de alterar para `None` para extração completa.
* **Consequências:** Desenvolvimento, testes e validação do pipeline ponta a ponta acontecem rapidamente sem sobrecarregar a API pública.

---

## ADR 004 — Dados fora do controle de versão (`.gitignore`)

* **Contexto:** Os diretórios `data/bronze/`, `data/silver/` e `data/gold/` armazenam artefatos gerados pelo pipeline.
* **Decisão:** Ignorar essas pastas no Git e versionar apenas código, modelos SQL, testes, configurações e documentação.
* **Consequências:** Repositório leve e limpo; em contrapartida, o ambiente local ou o deploy público do Streamlit precisa gerar ou acessar os arquivos Parquet antes da execução do app.

---

## ADR 005 — Consumo da camada Silver pelo Streamlit na v1

* **Contexto:** Durante o desenvolvimento, o `streamlit_app/app.py` foi construído lendo diretamente os arquivos `data/silver/*.parquet` e calculando `total_base_stats` em memória com Pandas, enquanto a camada Gold no dbt expõe `total_base_stat` em `fact_pokemon_stats`.
* **Decisão:** Corrigir o teste `not_null` no `dbt/models/marts/schema.yml` para refletir o nome real da coluna no DuckDB (`total_base_stat`) e manter o dashboard funcionando sobre a camada Silver na v1 para não atrasar a entrega.
* **Próximo passo:** Na v2, apontar o Streamlit diretamente para as tabelas Gold do DuckDB (`dim_pokemon`, `fact_pokemon_stats` e `agg_stats_by_type`), eliminando regras de negócio duplicadas no frontend e unificando o contrato de nomes.