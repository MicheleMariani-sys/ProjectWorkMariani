# Project Work – Dashboard di Business Intelligence

Questo progetto realizza un sistema completo di **Business Intelligence** per la gestione e l'analisi di richieste di servizi. Il sistema comprende la generazione automatica di dati di test tramite CSV, un processo ETL (Extract, Transform, Load) per il caricamento nel Data Warehouse, un Data Warehouse strutturato a schema a stella su SQLite e una dashboard interattiva con filtri dinamici sviluppata con Streamlit e Plotly.

## Struttura del progetto
ProjectWorkMariani/ │ ├── data/ # CSV generati automaticamente │ ├── clienti.csv │ ├── fornitori.csv │ ├── operatori.csv │ └── richieste.csv │ ├── genera_dati.py # Generazione dei dati di test ├── etl.py # Processo ETL (caricamento nel Data Warehouse) ├── query.py # Query SQL sui KPI principali ├── dashboard.py # Dashboard interattiva (Streamlit + Plotly) └── datawarehouse.db # Database SQLite (Data Warehouse)

## Come eseguire il progetto

Assicurati di avere Python 3.13 e virtualenv installati, poi installa le dipendenze con `pip install -r requirements.txt`. Esegui i file nel seguente ordine: prima `python genera_dati.py` per generare i dati di test (400 clienti, 300 fornitori, 350 operatori, 600 richieste), poi `python etl.py` per caricare i dati nel Data Warehouse, poi facoltativamente `python query.py` per verificare i KPI da terminale e infine `streamlit run dashboard.py` per avviare la dashboard nel browser all'indirizzo `http://localhost:8501`.

## Funzionalità della dashboard

La dashboard mostra quattro KPI principali: numero totale di richieste, incassi totali, tempo medio di erogazione del servizio e numero di clienti attivi. I dati sono visualizzati attraverso quattro grafici interattivi: andamento delle richieste nel tempo (grafico a linee per mese), top 5 fornitori per incassi (grafico a barre orizzontale), distribuzione delle richieste per zona (grafico a ciambella) e distribuzione per categoria di servizio (grafico a barre verticale). È possibile filtrare tutti i dati per zona (Roma, Milano, Napoli, Torino, Bologna, Firenze), categoria di servizio (Impianti, Elettricità, Pulizie, Giardinaggio, Informatica) e per intervallo di date.

## Schema del Data Warehouse

Il Data Warehouse è strutturato secondo lo schema a stella con la tabella dei fatti `fact_richieste` che contiene importo, tempo di servizio e stato, collegata alle dimensioni `dim_cliente`, `dim_fornitore`, `dim_operatore` e `dim_tempo`.

## Tecnologie utilizzate

Python 3.13 come linguaggio principale, SQLite per il Data Warehouse, Pandas per la manipolazione dei dati, Streamlit per l'interfaccia web e Plotly Express per i grafici interattivi.

## Autore

Mariani – Project Work A.S. 2025/2026
