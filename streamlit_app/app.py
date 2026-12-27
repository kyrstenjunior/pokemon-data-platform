import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================================================
# Configuração da página
# =========================================================
st.set_page_config(
    page_title="Pokemon Data Platform",
    page_icon="⚡",
    layout="wide"
)

# =========================================================
# Caminhos dos dados
# =========================================================
ROOT_DIR = Path(__file__).resolve().parents[1]
SILVER_DIR = ROOT_DIR / "data" / "silver"
SAMPLE_DIR = Path(__file__).resolve().parent / "data_sample"
DATA_DIR = SILVER_DIR if (SILVER_DIR / "pokemon.parquet").exists() else SAMPLE_DIR

# =========================================================
# Funções de carregamento (com cache para performance)
# =========================================================
@st.cache_data
def load_pokemon():
    return pd.read_parquet(DATA_DIR / "pokemon.parquet")

@st.cache_data
def load_pokemon_types():
    return pd.read_parquet(DATA_DIR / "pokemon_types.parquet")

@st.cache_data
def load_pokemon_stats():
    return pd.read_parquet(DATA_DIR / "pokemon_stats.parquet")

@st.cache_data
def load_types():
    return pd.read_parquet(DATA_DIR / "types.parquet")

# =========================================================
# Carregar dados
# =========================================================
try:
    df_pokemon = load_pokemon()
    df_types = load_pokemon_types()
    df_stats = load_pokemon_stats()
    df_type_dim = load_types()
except Exception as e:
    st.error(f"Erro ao carregar os dados. Verifique se a camada Silver existe. \n\nDetalhe: {e}")
    st.stop()

# =========================================================
# Preparação de dados
# =========================================================
# Total de base stats por Pokémon
df_total_stats = (
    df_stats
    .groupby("pokemon_id", as_index=False)["base_stat"]
    .sum()
    .rename(columns={"base_stat": "total_base_stats"})
)

df_pokemon = df_pokemon.merge(df_total_stats, on="pokemon_id", how="left")

# Tipos primário e secundário
df_primary = df_types[df_types["slot"] == 1][["pokemon_id", "type_name"]].rename(columns={"type_name": "primary_type"})
df_secondary = df_types[df_types["slot"] == 2][["pokemon_id", "type_name"]].rename(columns={"type_name": "secondary_type"})

df_pokemon = df_pokemon.merge(df_primary, on="pokemon_id", how="left")
df_pokemon = df_pokemon.merge(df_secondary, on="pokemon_id", how="left")

# =========================================================
# Sidebar - Filtros
# =========================================================
st.sidebar.title("Filtros")

all_types = sorted(df_types["type_name"].unique())
selected_types = st.sidebar.multiselect(
    "Filtrar por Tipo",
    options=all_types,
    default=[]
)

min_stats, max_stats = st.sidebar.slider(
    "Range de Total Base Stats",
    min_value=int(df_pokemon["total_base_stats"].min()),
    max_value=int(df_pokemon["total_base_stats"].max()),
    value=(int(df_pokemon["total_base_stats"].min()), int(df_pokemon["total_base_stats"].max()))
)

# Aplicar filtros
df_filtered = df_pokemon.copy()

if selected_types:
    pokemon_with_types = df_types[df_types["type_name"].isin(selected_types)]["pokemon_id"].unique()
    df_filtered = df_filtered[df_filtered["pokemon_id"].isin(pokemon_with_types)]

df_filtered = df_filtered[
    (df_filtered["total_base_stats"] >= min_stats) &
    (df_filtered["total_base_stats"] <= max_stats)
]

# =========================================================
# Título e KPIs
# =========================================================
st.title("⚡ Pokémon Data Platform")
st.markdown("Dashboard analítico do pipeline de Engenharia de Dados")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total de Pokémon", len(df_pokemon))

with col2:
    st.metric("Pokémon filtrados", len(df_filtered))

with col3:
    st.metric("Tipos distintos", df_types["type_name"].nunique())

with col4:
    st.metric("Média de Base Stats", round(df_filtered["total_base_stats"].mean(), 1))

st.divider()

# =========================================================
# Abas
# =========================================================
tab1, tab2, tab3 = st.tabs(["Visão Geral", "Análise de Tipos", "Ranking de Stats"])

# =========================================================
# Aba 1 - Visão Geral
# =========================================================
with tab1:
    st.subheader("Distribuição de Total Base Stats")

    fig_hist = px.histogram(
        df_filtered,
        x="total_base_stats",
        nbins=30,
        title="Distribuição de Total Base Stats",
        color_discrete_sequence=["#636EFA"]
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    st.subheader("Tabela de Pokémon")
    st.dataframe(
        df_filtered[["pokemon_id", "name", "primary_type", "secondary_type", "height", "weight", "total_base_stats"]]
        .sort_values("pokemon_id")
        .rename(columns={
            "pokemon_id": "ID",
            "name": "Nome",
            "primary_type": "Tipo Primário",
            "secondary_type": "Tipo Secundário",
            "height": "Altura",
            "weight": "Peso",
            "total_base_stats": "Total Base Stats"
        }),
        use_container_width=True,
        height=400
    )

# =========================================================
# Aba 2 - Análise de Tipos
# =========================================================
with tab2:
    st.subheader("Quantidade de Pokémon por Tipo")

    type_counts = (
        df_types["type_name"]
        .value_counts()
        .reset_index()
    )
    type_counts.columns = ["type_name", "count"]

    fig_types = px.bar(
        type_counts,
        x="type_name",
        y="count",
        title="Distribuição de Tipos",
        color="count",
        color_continuous_scale="Viridis"
    )
    fig_types.update_layout(xaxis_title="Tipo", yaxis_title="Quantidade")
    st.plotly_chart(fig_types, use_container_width=True)

    st.subheader("Média de Base Stats por Tipo")

    df_stats_with_type = df_stats.merge(df_types[["pokemon_id", "type_name"]], on="pokemon_id")
    avg_by_type = (
        df_stats_with_type
        .groupby("type_name")["base_stat"]
        .mean()
        .reset_index()
        .sort_values("base_stat", ascending=False)
    )

    fig_avg = px.bar(
        avg_by_type,
        x="type_name",
        y="base_stat",
        title="Média de Base Stat por Tipo",
        color="base_stat",
        color_continuous_scale="Plasma"
    )
    st.plotly_chart(fig_avg, use_container_width=True)

# =========================================================
# Aba 3 - Ranking
# =========================================================
with tab3:
    st.subheader("Top 15 Pokémon por Total Base Stat")

    top_pokemon = (
        df_filtered
        .nlargest(15, "total_base_stats")
        [["name", "primary_type", "secondary_type", "total_base_stats"]]
    )

    fig_top = px.bar(
        top_pokemon,
        x="total_base_stats",
        y="name",
        orientation="h",
        title="Top 15 Pokémon",
        color="total_base_stats",
        color_continuous_scale="Turbo"
    )
    fig_top.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_top, use_container_width=True)

    st.dataframe(top_pokemon, use_container_width=True)

# =========================================================
# Rodapé
# =========================================================
st.divider()
st.caption("Projeto de Engenharia de Dados | Pipeline Medallion (Bronze -> Silver -> Gold) | Dados da PokeAPI")