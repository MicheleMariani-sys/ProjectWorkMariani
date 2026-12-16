import sqlite3
from pathlib import Path

DB_PATH = Path("datawarehouse.db")


def get_numero_richieste(cur):
    cur.execute("""
        SELECT COUNT(*)
        FROM fact_richieste
    """)
    return cur.fetchone()[0]


def get_incassi_totali(cur):
    cur.execute("""
        SELECT COALESCE(SUM(importo), 0)
        FROM fact_richieste
    """)
    return cur.fetchone()[0]


def get_tempo_medio_erogazione(cur):
    cur.execute("""
        SELECT COALESCE(
            AVG(CASE WHEN tempo_servizio_minuti > 0 THEN tempo_servizio_minuti END),
            0
        )
        FROM fact_richieste
    """)
    return cur.fetchone()[0]


def get_percentuale_clienti_ritorno(cur):
    # Prima conta le richieste per ogni cliente...
    cur.execute("""
        SELECT
            COALESCE(
                100.0 * SUM(CASE WHEN richieste_cliente > 1 THEN 1 ELSE 0 END)
                / NULLIF(COUNT(*), 0),
                0
            )
        FROM (
            SELECT id_cliente, COUNT(*) AS richieste_cliente
            FROM fact_richieste
            GROUP BY id_cliente
        )
    """)
    return cur.fetchone()[0]


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    numero_richieste         = get_numero_richieste(cur)
    incassi_totali           = get_incassi_totali(cur)
    tempo_medio              = get_tempo_medio_erogazione(cur)
    percentuale_ritorno      = get_percentuale_clienti_ritorno(cur)

    print(f"Numero richieste:                          {numero_richieste}")
    print(f"Incassi totali:                          € {incassi_totali:.2f}")
    print(f"Tempo medio di erogazione:                 {tempo_medio:.2f} minuti")
    print(f"Clienti che tornano a richiedere il servizio: {percentuale_ritorno:.2f}%")

    conn.close()


if __name__ == "__main__":
    main()