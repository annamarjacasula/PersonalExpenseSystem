-- Sistema di Gestione delle Spese Personali e del Budget

PRAGMA foreign_keys = ON;
-- a) CREAZIONE DELLE TABELLE

DROP TABLE IF EXISTS spese;
DROP TABLE IF EXISTS budget;
DROP TABLE IF EXISTS categorie;

CREATE TABLE categorie (
    id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,          -- PRIMARY KEY
    nome         TEXT NOT NULL UNIQUE                        -- NOT NULL + UNIQUE
                 CHECK (length(trim(nome)) > 0)              -- CHECK: nome non vuoto
);

CREATE TABLE spese (
    id_spesa     INTEGER PRIMARY KEY AUTOINCREMENT,          -- PRIMARY KEY
    data         TEXT NOT NULL                               -- formato YYYY-MM-DD
                 CHECK (data GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'),
    importo      REAL NOT NULL CHECK (importo > 0),          -- CHECK: importo positivo
    id_categoria INTEGER NOT NULL,
    descrizione  TEXT,                                       -- facoltativa
    FOREIGN KEY (id_categoria) REFERENCES categorie(id_categoria)  -- FOREIGN KEY
        ON DELETE RESTRICT
);

CREATE TABLE budget (
    id_budget    INTEGER PRIMARY KEY AUTOINCREMENT,          -- PRIMARY KEY
    mese         TEXT NOT NULL                               -- formato YYYY-MM
                 CHECK (mese GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]'),
    id_categoria INTEGER NOT NULL,
    importo      REAL NOT NULL CHECK (importo > 0),          -- CHECK: budget positivo
    FOREIGN KEY (id_categoria) REFERENCES categorie(id_categoria)  -- FOREIGN KEY
        ON DELETE RESTRICT,
    UNIQUE (mese, id_categoria)                              -- UNIQUE: un budget per mese+categoria
);

-- b) DATI DI ESEMPIO

INSERT INTO categorie (nome) VALUES
    ('Alimentari'),
    ('Trasporti'),
    ('Svago'),
    ('Salute');

INSERT INTO spese (data, importo, id_categoria, descrizione) VALUES
    ('2025-01-05', 120.50, 1, 'Spesa settimanale'),
    ('2025-01-15',  25.00, 1, 'Pranzo'),
    ('2025-01-20', 175.00, 1, 'Spesa e cena fuori'),
    ('2025-01-08',  60.00, 2, 'Abbonamento autobus'),
    ('2025-01-22',  60.00, 2, 'Benzina'),
    ('2025-01-18',  40.00, 3, 'Cinema'),
    ('2025-02-03',  80.00, 1, 'Spesa'),
    ('2025-02-10',  35.00, 4, 'Farmacia');

INSERT INTO budget (mese, id_categoria, importo) VALUES
    ('2025-01', 1, 300.00),
    ('2025-01', 2, 150.00),
    ('2025-01', 3,  50.00),
    ('2025-02', 1, 250.00);

-- c) ESEMPI DI QUERY USATE DAI REPORT

-- Report 1: totale spese per categoria
SELECT c.nome, SUM(s.importo) AS totale
FROM categorie c
JOIN spese s ON s.id_categoria = c.id_categoria
GROUP BY c.id_categoria
ORDER BY totale DESC;

-- Report 2: spese mensili vs budget
SELECT b.mese, c.nome, b.importo AS budget,
       COALESCE((SELECT SUM(s.importo) FROM spese s
                 WHERE s.id_categoria = b.id_categoria
                   AND substr(s.data, 1, 7) = b.mese), 0) AS speso
FROM budget b
JOIN categorie c ON c.id_categoria = b.id_categoria
ORDER BY b.mese, c.nome;

-- Report 3: elenco spese ordinate per data
SELECT s.data, c.nome, s.importo, s.descrizione
FROM spese s
JOIN categorie c ON c.id_categoria = s.id_categoria
ORDER BY s.data;
