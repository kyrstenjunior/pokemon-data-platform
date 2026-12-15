.PHONY: install ingest-pokemon ingest-type ingest-abilities ingest-all clean-bronze

install:
	pip install -r requirements.txt

ingest-pokemon:
	python -m src.ingestion.extract_pokemon

ingest-types:
	python -m src.ingestion.extract_types

ingest-abilities:
	python -m src.ingestion.extract_abilities

ingest-all: ingest-pokemon ingest-types ingest-abilities

clean-bronze:
	rm -rf data/bronze/*