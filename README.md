# PersonalExpenseSystem

Sistema di gestione delle spese personali e del budget, da console.
Scritto in **Python 3** con database **SQLite**.

## Funzionalità

- Gestione delle categorie di spesa
- Inserimento delle spese (data, importo, categoria, descrizione)
- Definizione del budget mensile per categoria
- Report: totale per categoria, spese vs budget, elenco spese per data

## Requisiti

- **Python 3.10 o superiore** (il programma usa l'istruzione `match`, equivalente dello `switch`)
- Nessuna libreria esterna: usa solo moduli della libreria standard (`sqlite3`, `os`, `datetime`)
- Nessuna compilazione necessaria

Verifica la versione di Python:

```bash
python3 --version
```

## Come eseguire il programma

1. Clona il repository (oppure scarica la cartella):

```bash
git clone https://github.com/annamarjacasula/PersonalExpenseSystem.git
cd PersonalExpenseSystem
```

2. Avvia il programma con il comando esatto:

```bash
python3 src/main.py
```

Al primo avvio il database `spese.db` viene creato automaticamente a partire da
`sql/database.sql`, con alcuni dati di esempio. Per ripartire da zero, elimina il file
`spese.db` e riavvia il programma.

## Struttura del repository

```
PersonalExpenseSystem/
├── src/main.py          # codice sorgente
├── sql/database.sql     # creazione tabelle, vincoli, dati di esempio, query dei report
├── demo/demo_video.mp4  # video dimostrativo
└── README.md
```

## Schema del database

- `categorie(id_categoria PK, nome UNIQUE NOT NULL)`
- `spese(id_spesa PK, data, importo CHECK > 0, id_categoria FK, descrizione)`
- `budget(id_budget PK, mese, id_categoria FK, importo CHECK > 0, UNIQUE(mese, id_categoria))`
