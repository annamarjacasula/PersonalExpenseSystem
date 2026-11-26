#!/usr/bin/env python3
"""
Sistema di Gestione delle Spese Personali e del Budget
Applicazione console in Python 3 + SQLite (modulo standard sqlite3).

Esecuzione:  python3 src/main.py
"""

import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQL_PATH = os.path.join(BASE_DIR, "..", "sql", "database.sql")
DB_PATH = os.path.join(BASE_DIR, "..", "spese.db")


# Database

def connetti():
    """Apre la connessione; se il file DB non esiste lo crea eseguendo database.sql."""
    nuovo = not os.path.exists(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")   # abilita le chiavi esterne in SQLite
    if nuovo:
        with open(SQL_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
        print("Database creato con dati di esempio.")
    return conn


def trova_categoria(conn, nome):
    """Restituisce l'id della categoria (ricerca senza distinzione maiuscole/minuscole) o None."""
    riga = conn.execute(
        "SELECT id_categoria FROM categorie WHERE nome = ? COLLATE NOCASE", (nome,)
    ).fetchone()
    return riga[0] if riga else None


# Funzioni di input con validazione

def leggi_importo(messaggio):
    """Legge un numero decimale; accetta anche la virgola. Restituisce None se non valido."""
    testo = input(messaggio).strip().replace(",", ".")
    try:
        return float(testo)
    except ValueError:
        return None


def data_valida(testo):
    try:
        datetime.strptime(testo, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def mese_valido(testo):
    try:
        datetime.strptime(testo, "%Y-%m")
        return True
    except ValueError:
        return False


# MODULO 1 - Gestione categorie

def gestione_categorie(conn):
    nome = input("Nome della categoria: ").strip()
    if nome == "":
        print("Errore: il nome della categoria non può essere vuoto.")
        return
    if trova_categoria(conn, nome) is not None:
        print("La categoria esiste già.")
        return
    conn.execute("INSERT INTO categorie (nome) VALUES (?)", (nome,))
    conn.commit()
    print("Categoria inserita correttamente.")


# MODULO 2 - Inserimento spesa

def inserisci_spesa(conn):
    data = input("Data (YYYY-MM-DD): ").strip()
    importo = leggi_importo("Importo: ")
    nome_cat = input("Nome categoria: ").strip()
    descrizione = input("Descrizione (facoltativa): ").strip()

    if not data_valida(data):
        print("Errore: la data non è valida (formato YYYY-MM-DD).")
        return
    if importo is None:
        print("Errore: l'importo deve essere un numero.")
        return
    if importo <= 0:
        print("Errore: l'importo deve essere maggiore di zero.")
        return
    id_cat = trova_categoria(conn, nome_cat)
    if id_cat is None:
        print("Errore: la categoria non esiste.")
        return

    conn.execute(
        "INSERT INTO spese (data, importo, id_categoria, descrizione) VALUES (?, ?, ?, ?)",
        (data, importo, id_cat, descrizione if descrizione else None),
    )
    conn.commit()
    print("Spesa inserita correttamente.")


# MODULO 3 - Budget mensile

def definisci_budget(conn):
    mese = input("Mese (YYYY-MM): ").strip()
    nome_cat = input("Nome categoria: ").strip()
    importo = leggi_importo("Importo del budget: ")

    if not mese_valido(mese):
        print("Errore: il mese non è valido (formato YYYY-MM).")
        return
    if importo is None:
        print("Errore: l'importo deve essere un numero.")
        return
    if importo <= 0:
        print("Errore: il budget deve essere maggiore di zero.")
        return
    id_cat = trova_categoria(conn, nome_cat)
    if id_cat is None:
        print("Errore: la categoria non esiste.")
        return

    # Inserimento oppure aggiornamento se esiste già (mese, categoria)
    conn.execute(
        """INSERT INTO budget (mese, id_categoria, importo) VALUES (?, ?, ?)
           ON CONFLICT(mese, id_categoria) DO UPDATE SET importo = excluded.importo""",
        (mese, id_cat, importo),
    )
    conn.commit()
    print("Budget mensile salvato correttamente.")


# MODULO 4 - Report

def report_totale_per_categoria(conn):
    righe = conn.execute(
        """SELECT c.nome, SUM(s.importo)
           FROM categorie c JOIN spese s ON s.id_categoria = c.id_categoria
           GROUP BY c.id_categoria ORDER BY SUM(s.importo) DESC"""
    ).fetchall()
    if not righe:
        print("Nessuna spesa registrata.")
        return
    print(f"\n{'Categoria':<20}{'Totale Speso':>14}")
    print("-" * 34)
    for nome, totale in righe:
        print(f"{nome:<20}{totale:>14.2f}")


def report_spese_vs_budget(conn):
    righe = conn.execute(
        """SELECT b.mese, c.nome, b.importo,
                  COALESCE((SELECT SUM(s.importo) FROM spese s
                            WHERE s.id_categoria = b.id_categoria
                              AND substr(s.data, 1, 7) = b.mese), 0)
           FROM budget b JOIN categorie c ON c.id_categoria = b.id_categoria
           ORDER BY b.mese, c.nome"""
    ).fetchall()
    if not righe:
        print("Nessun budget definito.")
        return
    for mese, categoria, budget, speso in righe:
        if speso > budget:
            stato = "SUPERAMENTO BUDGET"
        else:
            stato = "Nel budget"
        print(f"\nMese: {mese}")
        print(f"Categoria: {categoria}")
        print(f"Budget: {budget:.2f}")
        print(f"Speso: {speso:.2f}")
        print(f"Stato: {stato}")


def report_elenco_spese(conn):
    righe = conn.execute(
        """SELECT s.data, c.nome, s.importo, COALESCE(s.descrizione, '')
           FROM spese s JOIN categorie c ON c.id_categoria = s.id_categoria
           ORDER BY s.data, s.id_spesa"""
    ).fetchall()
    if not righe:
        print("Nessuna spesa registrata.")
        return
    print(f"\n{'Data':<12}{'Categoria':<16}{'Importo':>10}  Descrizione")
    print("-" * 62)
    for data, nome, importo, desc in righe:
        print(f"{data:<12}{nome:<16}{importo:>10.2f}  {desc}")


def menu_report(conn):
    while True:
        print("\n-------------------------")
        print("        REPORT")
        print("-------------------------")
        print("1. Totale spese per categoria")
        print("2. Spese mensili vs budget")
        print("3. Elenco completo delle spese ordinate per data")
        print("4. Ritorna al menu principale")
        print("-------------------------")
        scelta = input("Inserisci la tua scelta: ").strip()
        match scelta:
            case "1":
                report_totale_per_categoria(conn)
            case "2":
                report_spese_vs_budget(conn)
            case "3":
                report_elenco_spese(conn)
            case "4":
                return
            case _:
                print("Scelta non valida. Riprovare.")



# Menu principale

def main():
    conn = connetti()
    print("Benvenuto nel Sistema Spese Personali!")
    while True:
        print("\n-------------------------")
        print("SISTEMA SPESE PERSONALI")
        print("-------------------------")
        print("1. Gestione Categorie")
        print("2. Inserisci Spesa")
        print("3. Definisci Budget Mensile")
        print("4. Visualizza Report")
        print("5. Esci")
        print("-------------------------")
        scelta = input("Inserisci la tua scelta: ").strip()
        match scelta:
            case "1":
                gestione_categorie(conn)
            case "2":
                inserisci_spesa(conn)
            case "3":
                definisci_budget(conn)
            case "4":
                menu_report(conn)
            case "5":
                print("Arrivederci!")
                break
            case _:
                print("Scelta non valida. Riprovare.")
    conn.close()


if __name__ == "__main__":
    main()
