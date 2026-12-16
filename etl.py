import sqlite3
import csv
from pathlib import Path
from datetime import datetime

CARTELLA_DATI = Path("data")
DB_PATH = Path("datawarehouse.db")

GIORNI_ITA = {
    "Monday": "Lunedì", "Tuesday": "Martedì", "Wednesday": "Mercoledì",
    "Thursday": "Giovedì", "Friday": "Venerdì",
    "Saturday": "Sabato", "Sunday": "Domenica"
}

# ── FUNZIONE DI LETTURA DA FILE CSV ───────────────────────────────────
def leggi_csv(nome_file):
    percorso = CARTELLA_DATI / nome_file
    if not percorso.exists():
        raise FileNotFoundError(
            f"File non trovato: {percorso}\n"
            "Esegui prima 'python genera_dati.py'."
        )
    with open(percorso, encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ── CREAZIONE TABELLE ─────────────────────────────────────────
def crea_tabelle(cur):
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS dim_cliente (
            id_cliente   TEXT PRIMARY KEY,
            zona         TEXT,
            data_reg     TEXT
        );

        CREATE TABLE IF NOT EXISTS dim_fornitore (
            id_fornitore       TEXT PRIMARY KEY,
            nome               TEXT,
            categoria_servizio TEXT,
            zona               TEXT
        );

        CREATE TABLE IF NOT EXISTS dim_operatore (
            id_operatore  TEXT PRIMARY KEY,
            zona          TEXT,
            tipo_attivita TEXT
        );

        CREATE TABLE IF NOT EXISTS dim_tempo (
            id_tempo         INTEGER PRIMARY KEY,
            data_ora         TEXT,
            anno             INTEGER,
            mese             INTEGER,
            giorno           INTEGER,
            giorno_settimana TEXT
        );

        CREATE TABLE IF NOT EXISTS fact_richieste (
            id_richiesta          INTEGER PRIMARY KEY,
            id_cliente            TEXT,
            id_fornitore          TEXT,
            id_operatore          TEXT,
            id_tempo              INTEGER,
            importo               REAL,
            tempo_servizio_minuti INTEGER,
            stato                 TEXT,
            FOREIGN KEY (id_cliente)   REFERENCES dim_cliente(id_cliente),
            FOREIGN KEY (id_fornitore) REFERENCES dim_fornitore(id_fornitore),
            FOREIGN KEY (id_operatore) REFERENCES dim_operatore(id_operatore),
            FOREIGN KEY (id_tempo)     REFERENCES dim_tempo(id_tempo)
        );
    """)

# ── CARICAMENTO DIMENSIONI ────────────────────────────────────
def carica_dimensioni(cur):
    for r in leggi_csv("clienti.csv"):
        cur.execute(
            "INSERT OR IGNORE INTO dim_cliente VALUES (?, ?, ?)",
            (r["id_cliente"], r["zona"].strip(), r["data_registrazione"])
        )

    for r in leggi_csv("fornitori.csv"):
        cur.execute(
            "INSERT OR IGNORE INTO dim_fornitore VALUES (?, ?, ?, ?)",
            (r["id_fornitore"], r["nome"].strip(),
             r["categoria_servizio"].strip(), r["zona"].strip())
        )

    for r in leggi_csv("operatori.csv"):
        cur.execute(
            "INSERT OR IGNORE INTO dim_operatore VALUES (?, ?, ?)",
            (r["id_operatore"], r["zona"].strip(), r["tipo_attivita"].strip())
        )

# ── CARICAMENTO FATTI + DIM_TEMPO ─────────────────────────────
def carica_fatti(cur):
    for r in leggi_csv("richieste.csv"):
        dt = datetime.strptime(r["data_ora"], "%Y-%m-%d %H:%M:%S")
        giorno_ita = GIORNI_ITA[dt.strftime("%A")]          # traduzione in italiano

        cur.execute(
            """INSERT INTO dim_tempo (data_ora, anno, mese, giorno, giorno_settimana)
               VALUES (?, ?, ?, ?, ?)""",
            (r["data_ora"], dt.year, dt.month, dt.day, giorno_ita)
        )
        id_tempo = cur.lastrowid                            # id generato automaticamente

        cur.execute(
            """INSERT OR IGNORE INTO fact_richieste VALUES
               (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                int(r["id_richiesta"]),
                r["id_cliente"],
                r["id_fornitore"],
                r["id_operatore"],
                id_tempo,
                float(r["importo"]),
                int(r["tempo_servizio_minuti"]),
                r["stato"].strip()
            )
        )

# ── MAIN ──────────────────────────────────────────────────────
def main():
    print("Avvio ETL...\n")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")        # abilita i vincoli di chiave esterna
    cur = conn.cursor()

    crea_tabelle(cur)
    print("Tabelle create.")

    carica_dimensioni(cur)
    print("Dimensioni caricate (clienti, fornitori, operatori).")

    carica_fatti(cur)
    print("Fatti e dimensione tempo caricati.")

    conn.commit()
    conn.close()
    print(f"\nETL completato. Database salvato in: {DB_PATH}")


if __name__ == "__main__":
    main()