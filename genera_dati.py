"""
genera_dati.py
==============
Questo script crea i dati di test per il progetto.
Genera quattro file CSV dentro la cartella 'data/':
 - clienti.csv
 - fornitori.csv
 - operatori.csv
 - richieste.csv

Per lanciarlo basta digitare:
   python genera_dati.py
"""

import csv                                    # per scrivere i file CSV
import random                                 # per generare valori casuali
from datetime import datetime, timedelta      # per creare date realistiche
from pathlib import Path                      # per gestire i percorsi in modo moderno

random.seed(42)                               # seme fisso: stessi dati ad ogni esecuzione

CARTELLA_DATI = Path("data")                  # cartella di destinazione dei CSV
CARTELLA_DATI.mkdir(exist_ok=True)            # la crea solo se non esiste già

# --- valori fissi per i campi categorici ---

ZONE = ["Roma", "Milano", "Napoli", "Torino", "Bologna", "Firenze"]   # città operative

NOMI_FORNITORI = {                            # nomi base dei fornitori divisi per categoria
    "Impianti":     ["AquaFix", "IdroRapid", "ThermoPoint", "FlowTech", "AquaNova"],
    "Elettricità":  ["VoltEdge", "LumiTech", "ElettroBase", "PowerLink", "WireNow"],
    "Pulizie":      ["CleanPro", "PuliVerde", "FreshSpace", "NitidoPlus", "SpotClean"],
    "Giardinaggio": ["GreenCure", "VerdePlus", "FloraNet", "GardenFirst", "PratoVivo"],
    "Informatica":  ["ByteFix", "NetSolve", "TechDesk", "PixelCare", "SysReady"],
}

CATEGORIE = list(NOMI_FORNITORI.keys())       # categorie ricavate dal dizionario, sempre in sync

TIPI_ATTIVITA = ["Tecnico", "Addetto", "Corriere", "Assistente"]   # ruoli degli operatori


def salva_csv(nome_file, intestazioni, righe):
    percorso = CARTELLA_DATI / nome_file                            # costruisce il percorso completo

    with open(percorso, "w", newline="", encoding="utf-8") as file: # utf-8 per i caratteri italiani
        writer = csv.DictWriter(file, fieldnames=intestazioni)
        writer.writeheader()                                        # scrive la riga delle intestazioni
        writer.writerows(righe)                                     # scrive tutte le righe dati

    print(f"Creato: {percorso}")


def genera_clienti(numero=400):
    clienti = []

    for i in range(1, numero + 1):
        data_iscrizione = datetime(2026, 1, 1) + timedelta(
            days=random.randint(0, 364)                             # data casuale nel 2025
        )

        clienti.append({
            "id_cliente": i,
            "zona": random.choice(ZONE),                            # città casuale tra quelle operative
            "data_registrazione": data_iscrizione.strftime("%Y-%m-%d")
        })

    return clienti


def genera_fornitori(numero=300):
    fornitori = []

    for i in range(1, numero + 1):
        categoria = random.choice(CATEGORIE)                        # categoria casuale
        nome_base = random.choice(NOMI_FORNITORI[categoria])        # nome coerente con la categoria

        fornitori.append({
            "id_fornitore": i,
            "nome": f"{nome_base} {i}",                             # numero finale per renderlo univoco
            "categoria_servizio": categoria,
            "zona": random.choice(ZONE)
        })

    return fornitori


def genera_operatori(numero=350):
    operatori = []

    for i in range(1, numero + 1):
        operatori.append({
            "id_operatore": i,
            "zona": random.choice(ZONE),
            "tipo_attivita": random.choice(TIPI_ATTIVITA)           # ruolo casuale tra quelli disponibili
        })

    return operatori


def genera_richieste(clienti, fornitori, operatori, numero=600):
    richieste = []

    for i in range(1, numero + 1):
        data_richiesta = datetime(2026, 1, 1) + timedelta(
            days=random.randint(0, 364),                            # data casuale nel 2026
            hours=random.randint(8, 21),                            # orario lavorativo tra le 8 e le 21
            minutes=random.randint(0, 59)
        )

        stato = random.choices(
            ["Completata", "In ritardo", "Annullata"],
            weights=[75, 15, 10],                                   # distribuzione realistica degli stati
            k=1
        )[0]

        if stato == "Annullata":
            importo = 0                                             # annullata: nessun addebito
            tempo_servizio = 0                                      # annullata: nessun tempo registrato
        else:
            importo = round(random.uniform(20, 250), 2)             # importo casuale tra 20€ e 250€

            if stato == "In ritardo":
                tempo_servizio = random.randint(90, 240)            # in ritardo: 90-240 minuti
            else:
                tempo_servizio = random.randint(20, 90)             # completata: 20-90 minuti

        richieste.append({
            "id_richiesta": i,
            "id_cliente": random.choice(clienti)["id_cliente"],     # collega a un cliente esistente
            "id_fornitore": random.choice(fornitori)["id_fornitore"],# collega a un fornitore esistente
            "id_operatore": random.choice(operatori)["id_operatore"],# collega a un operatore esistente
            "data_ora": data_richiesta.strftime("%Y-%m-%d %H:%M:%S"),
            "importo": importo,
            "tempo_servizio_minuti": tempo_servizio,
            "stato": stato
        })

    return richieste


def main():
    print("Generazione dei dati in corso...\n")

    clienti = genera_clienti()                                      # genera 400 clienti
    fornitori = genera_fornitori()                                   # genera 300 fornitori
    operatori = genera_operatori()                                   # genera 350 operatori
    richieste = genera_richieste(clienti, fornitori, operatori)     # genera 600 richieste

    salva_csv(
        "clienti.csv",
        ["id_cliente", "zona", "data_registrazione"],
        clienti
    )

    salva_csv(
        "fornitori.csv",
        ["id_fornitore", "nome", "categoria_servizio", "zona"],
        fornitori
    )

    salva_csv(
        "operatori.csv",
        ["id_operatore", "zona", "tipo_attivita"],
        operatori
    )

    salva_csv(
        "richieste.csv",
        [
            "id_richiesta", "id_cliente", "id_fornitore",
            "id_operatore", "data_ora", "importo",
            "tempo_servizio_minuti", "stato"
        ],
        richieste
    )

    print("\nGenerazione completata.")
    print(f"  Clienti:   {len(clienti)}")
    print(f"  Fornitori: {len(fornitori)}")
    print(f"  Operatori: {len(operatori)}")
    print(f"  Richieste: {len(richieste)}")


if __name__ == "__main__":
    main()