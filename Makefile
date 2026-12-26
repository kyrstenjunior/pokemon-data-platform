.PHONY: install ingest-pokemon ingest-type ingest-abilities ingest-all transform dbt-run dbt-test full-pipeline streamlit clean-bronze clean-silver help

install:
	pip install -r requirements.txt

ingest-pokemon:
	python -m src.ingestion.extract_pokemon

ingest-types:
	python -m src.ingestion.extract_types

ingest-abilities:
	python -m src.ingestion.extract_abilities

ingest-all: ingest-pokemon ingest-types ingest-abilities

transform:
	python -m src.transformation.bronze_to_silver

dbt-run:
	cd dbt && dbt run

dbt-test:
	cd dbt && dbt test

full-pipeline:
	ingest-all transform dbt-run dbt-test

streamlit:
	streamlit run streamlit_app/app.py

clean-bronze:
	rm -rf data/bronze/*

clean-silver:
	rm -rf data/silver/*

help:
	@echo "Comandos disponíveis:"
	@echo " make install			- Instala as depencências"
	@echo " make ingest-all			- Extrai todos os dados da PokeAPI"
	@echo " make transform			- Bronze -> Silver"
	@echo " make dbt-run			- Roda os models do dbt"
	@echo " make dbt-test			- Rodas os testes do dbt"
	@echo " make full-pipeline		- Executa o pipeline completo"
	@echo " make streamlit			- Sobe o dashboard"