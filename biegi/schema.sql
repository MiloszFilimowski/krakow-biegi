-- Model fizyczny bazy biegi.db (ten sam kod jest w dokumentacji, rozdział 7).

CREATE TABLE kategoria (
    id_kategorii  INTEGER PRIMARY KEY,
    nazwa         TEXT NOT NULL UNIQUE
);

CREATE TABLE bieg (
    id_biegu         INTEGER PRIMARY KEY,
    id_kategorii     INTEGER NOT NULL REFERENCES kategoria (id_kategorii),
    nazwa            TEXT NOT NULL UNIQUE,
    impreza          TEXT NOT NULL,
    tabela_zrodlowa  TEXT NOT NULL
);

CREATE TABLE edycja (
    id_edycji         INTEGER PRIMARY KEY,
    id_biegu          INTEGER NOT NULL REFERENCES bieg (id_biegu),
    rok               INTEGER NOT NULL CHECK (rok BETWEEN 2000 AND 2100),
    numer_edycji      INTEGER,
    nazwa_wydarzenia  TEXT,
    data_wydarzenia   TEXT,
    dystans_m         INTEGER NOT NULL,
    czy_odbyla_sie    INTEGER NOT NULL CHECK (czy_odbyla_sie IN (0, 1)),
    uczestnicy        INTEGER CHECK (uczestnicy >= 0),
    mezczyzni         INTEGER CHECK (mezczyzni >= 0),
    kobiety           INTEGER CHECK (kobiety >= 0),
    UNIQUE (id_biegu, rok, dystans_m)
);

CREATE TABLE kraj (
    id_kraju   INTEGER PRIMARY KEY,
    nazwa      TEXT NOT NULL UNIQUE,
    kontynent  TEXT NOT NULL
);

CREATE TABLE zawodnik (
    id_zawodnika   INTEGER PRIMARY KEY,
    id_kraju       INTEGER REFERENCES kraj (id_kraju),
    imie_nazwisko  TEXT NOT NULL UNIQUE
);

CREATE TABLE zwyciestwo (
    id_zwyciestwa  INTEGER PRIMARY KEY,
    id_edycji      INTEGER NOT NULL REFERENCES edycja (id_edycji),
    id_zawodnika   INTEGER NOT NULL REFERENCES zawodnik (id_zawodnika),
    klasyfikacja   TEXT NOT NULL CHECK (klasyfikacja IN ('K', 'M')),
    czas_s         INTEGER CHECK (czas_s > 0),
    UNIQUE (id_edycji, klasyfikacja)
);

CREATE INDEX idx_edycja_bieg_rok ON edycja (id_biegu, rok);
CREATE INDEX idx_zwyciestwo_zawodnik ON zwyciestwo (id_zawodnika);

CREATE VIEW v_edycja_miary AS
SELECT
    e.id_edycji,
    b.nazwa AS bieg,
    e.rok,
    e.uczestnicy,
    ROUND(100.0 * e.kobiety / e.uczestnicy, 1) AS udzial_kobiet_proc,
    ROUND(100.0 * (e.uczestnicy - LAG(e.uczestnicy) OVER okno)
          / LAG(e.uczestnicy) OVER okno, 1) AS zmiana_rok_do_roku_proc
FROM edycja e
JOIN bieg b ON b.id_biegu = e.id_biegu
WHERE e.czy_odbyla_sie = 1
WINDOW okno AS (PARTITION BY e.id_biegu, e.dystans_m ORDER BY e.rok);
