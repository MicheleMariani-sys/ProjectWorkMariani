import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

DB_PATH = Path("datawarehouse.db")


# ── CARICAMENTO DATI CON FILTRI ───────────────────────────────
@st.cache_data
def carica_dati(zona=None, categoria=None, data_inizio=None, data_fine=None):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)

    query = """
        SELECT
            fr.id_richiesta,
            fr.id_cliente,
            fr.importo,
            fr.tempo_servizio_minuti,
            fr.stato,
            df.zona               AS zona,
            df.categoria_servizio AS categoria,
            dt.data_ora,
            dt.anno,
            dt.mese,
            dt.giorno
        FROM fact_richieste fr
        JOIN dim_fornitore df ON fr.id_fornitore = df.id_fornitore
        JOIN dim_tempo     dt ON fr.id_tempo     = dt.id_tempo
        WHERE 1=1
    """

    params = []

    if zona and zona != "Tutte":
        query += " AND df.zona = ?"
        params.append(zona)

    if categoria and categoria != "Tutte":
        query += " AND df.categoria_servizio = ?"
        params.append(categoria)

    if data_inizio:
        query += " AND dt.data_ora >= ?"
        params.append(str(data_inizio))

    if data_fine:
        query += " AND dt.data_ora <= ?"
        params.append(str(data_fine))

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    df["data_ora"] = pd.to_datetime(df["data_ora"])
    return df


@st.cache_data
def carica_fornitori(zona=None, categoria=None, data_inizio=None, data_fine=None):
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)

    query = """
        SELECT
            df.nome               AS fornitore,
            df.categoria_servizio AS categoria,
            df.zona               AS zona,
            SUM(fr.importo)       AS incassi_totali
        FROM fact_richieste fr
        JOIN dim_fornitore df ON fr.id_fornitore = df.id_fornitore
        JOIN dim_tempo     dt ON fr.id_tempo     = dt.id_tempo
        WHERE 1=1
    """

    params = []

    if zona and zona != "Tutte":
        query += " AND df.zona = ?"
        params.append(zona)

    if categoria and categoria != "Tutte":
        query += " AND df.categoria_servizio = ?"
        params.append(categoria)

    if data_inizio:
        query += " AND dt.data_ora >= ?"
        params.append(str(data_inizio))

    if data_fine:
        query += " AND dt.data_ora <= ?"
        params.append(str(data_fine))

    query += " GROUP BY df.id_fornitore ORDER BY incassi_totali DESC LIMIT 5"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


# ── LAYOUT PAGINA ─────────────────────────────────────────────
st.set_page_config(page_title="Dashboard Servizi", layout="wide")
st.title("Dashboard dei servizi")

# ── SIDEBAR: FILTRI ───────────────────────────────────────────
st.sidebar.header("Filtri")

zone_disponibili      = ["Tutte", "Roma", "Milano", "Napoli", "Torino", "Bologna", "Firenze"]
categorie_disponibili = ["Tutte", "Impianti", "Elettricita", "Pulizie", "Giardinaggio", "Informatica"]

zona_sel      = st.sidebar.selectbox("Zona", zone_disponibili)
categoria_sel = st.sidebar.selectbox("Categoria di servizio", categorie_disponibili)

data_inizio_sel = st.sidebar.date_input("Data inizio", value=None)
data_fine_sel   = st.sidebar.date_input("Data fine",   value=None)

# ── CARICAMENTO ───────────────────────────────────────────────
df        = carica_dati(zona_sel, categoria_sel, data_inizio_sel, data_fine_sel)
df_fornit = carica_fornitori(zona_sel, categoria_sel, data_inizio_sel, data_fine_sel)

# ── KPI ───────────────────────────────────────────────────────
st.subheader("Indicatori principali")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Numero richieste",       f"{len(df)}")
col2.metric("Incassi totali",         f"€ {df['importo'].sum():,.2f}")
col3.metric("Tempo medio erogazione", f"{df[df['tempo_servizio_minuti'] > 0]['tempo_servizio_minuti'].mean():.1f} min")
col4.metric("Clienti attivi",         f"{df['id_cliente'].nunique()}")

st.divider()

# ── GRAFICO 1: Andamento richieste nel tempo ──────────────────
st.subheader("Andamento delle richieste nel tempo")

df_tempo = (
    df.groupby(df["data_ora"].dt.to_period("M"))
    .size()
    .reset_index(name="numero_richieste")
)
df_tempo["data_ora"] = df_tempo["data_ora"].astype(str)

fig1 = px.line(
    df_tempo,
    x="data_ora",
    y="numero_richieste",
    markers=True,
    labels={"data_ora": "Mese", "numero_richieste": "Richieste"}
)
st.plotly_chart(fig1, use_container_width=True)

st.divider()

# ── GRAFICO 2 e 3 affiancati ──────────────────────────────────
col_sx, col_dx = st.columns(2)

with col_sx:
    st.subheader("Top 5 fornitori per incassi")
    fig2 = px.bar(
        df_fornit,
        x="incassi_totali",
        y="fornitore",
        orientation="h",
        labels={"incassi_totali": "Incassi (€)", "fornitore": "Fornitore"},
        color="incassi_totali",
        color_continuous_scale="Blues"
    )
    fig2.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig2, use_container_width=True)

with col_dx:
    st.subheader("Distribuzione richieste per zona")
    df_zona = df.groupby("zona").size().reset_index(name="numero_richieste")
    fig3 = px.pie(
        df_zona,
        names="zona",
        values="numero_richieste",
        hole=0.4
    )
    st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ── GRAFICO 4: Distribuzione per categoria ────────────────────
st.subheader("Distribuzione richieste per categoria di servizio")

df_cat = df.groupby("categoria").size().reset_index(name="numero_richieste")
fig4 = px.bar(
    df_cat,
    x="categoria",
    y="numero_richieste",
    color="categoria",
    labels={"categoria": "Categoria", "numero_richieste": "Richieste"}
)
st.plotly_chart(fig4, use_container_width=True)