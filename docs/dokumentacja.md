---
title: "Analiza frekwencji krakowskich imprez biegowych"
subtitle: "Dokumentacja aplikacji analitycznej"
author: "Miłosz Filimowski"
date: "12.12.2026"
lang: pl
---

| | |
|---|---|
| Wersja dokumentu | 1.1 |
| Wersja aplikacji | 1.1.0 |
| Data opracowania | 12.12.2026 |
| Autor | Miłosz Filimowski |
| Status | wersja końcowa |
| Adres aplikacji | <https://biegi.178.104.224.109.sslip.io> |
| Kod źródłowy | <https://github.com/MiloszFilimowski/krakow-biegi> |

# 1. Informacje ogólne

## 1.1. Cel aplikacji

Aplikacja analizuje frekwencję i wyniki imprez biegowych organizowanych w Krakowie w latach 2002–2026. Pobiera dane z miejskiego portalu Otwarte Dane Kraków, porządkuje je w jednej bazie danych i pokazuje wyniki analiz na interaktywnych wykresach.

Aplikacja odpowiada na sześć pytań:

1. Jak zmieniała się liczba uczestników każdego biegu w kolejnych latach?
2. Jak zmieniał się udział kobiet wśród uczestników?
3. Z jakich krajów pochodzą zwycięzcy i którzy zawodnicy wygrywali wielokrotnie?
4. Czy zwycięzcy biegają coraz szybciej?
5. Jak pandemia COVID-19 wpłynęła na biegi i czy frekwencja wróciła do poziomu z 2019 roku?
6. Które biegi rosną najszybciej i jaki mają udział w łącznej liczbie uczestników?

## 1.2. Przeznaczenie

Aplikacja jest przeznaczona dla organizatorów biegów, pracowników urzędu miasta zajmujących się sportem oraz osób zainteresowanych bieganiem w Krakowie. Nie wymaga logowania ani znajomości baz danych: wszystkie analizy są dostępne z poziomu przeglądarki.

## 1.3. Zakres funkcjonalny

Aplikacja umożliwia:

- pobranie danych o 12 imprezach biegowych z API portalu Otwarte Dane Kraków;
- oczyszczenie i ujednolicenie danych oraz zapisanie ich w relacyjnej bazie danych;
- filtrowanie danych według biegu, zakresu lat i klasyfikacji zwycięzców;
- obliczanie miar: liczby uczestników, zmiany rok do roku, udziału kobiet, liczby zwycięstw, trendu czasów, średniego rocznego wzrostu;
- wyróżnianie jednego biegu na wszystkich wykresach naraz (kliknięciem w wykres albo z listy);
- prezentowanie wyników na jednym ekranie: wskaźniki, sześć wykresów i tabele z danymi do pobrania jako CSV.

## 1.4. Ograniczenia

- Źródło podaje dane roczne: jedna edycja biegu to jeden wiersz z liczbą uczestników i zwycięzcami. Aplikacja nie zawiera wyników wszystkich biegaczy, więc nie analizuje np. średniego czasu uczestników.
- Dystanse biegów i kontynenty krajów nie występują w źródle. Zostały uzupełnione w słowniku w kodzie projektu (`biegi/sources.py`).
- Cracovia Maraton Rim Push ma w źródle liczbę uczestników tylko dla 3 z 22 lat, więc jego wyniki są niepełne.
- Dane aktualizuje się, uruchamiając ponownie proces ETL (punkt 9.4). Aplikacja nie pobiera ich sama.
- Aplikacja nie ma kont użytkowników. Do pliku (CSV) można pobrać tylko tabelę edycji.

# 2. Wymagania funkcjonalne

| ID | Wymaganie | Opis |
|---|---|---|
| WF-01 | Pobranie danych | Proces ETL pobiera 12 tabel z API portalu Otwarte Dane Kraków i zapisuje je bez zmian w folderze `data/raw`. |
| WF-02 | Przygotowanie danych | Proces ETL czyści dane, ujednolica je i ładuje do bazy SQLite, a na koniec sprawdza ich spójność. |
| WF-03 | Filtry | Na pasku filtrów u góry użytkownik wybiera biegi, zakres lat i klasyfikację zwycięzców (wszyscy, kobiety, mężczyźni). Wszystkie wskaźniki i wykresy przeliczają się od razu. |
| WF-04 | Wskaźniki | Aplikacja pokazuje pięć wskaźników: uczestników i udział kobiet w ostatnim roku ze zmianą do poprzedniego roku, liczbę odbytych edycji, rekord frekwencji i kraj z największą liczbą zwycięstw. |
| WF-05 | Frekwencja | Aplikacja pokazuje sumę uczestników w kolejnych latach i ranking biegów według frekwencji w ostatnim roku. |
| WF-06 | Udział kobiet | Aplikacja pokazuje udział kobiet w pierwszej i ostatniej edycji każdego biegu. |
| WF-07 | Zwycięzcy | Aplikacja pokazuje liczbę zwycięstw według kraju oraz listę zawodników z więcej niż jednym zwycięstwem. |
| WF-08 | Czasy | Aplikacja pokazuje czasy zwycięzców wybranego biegu z linią trendu i tempem zmiany czasu w sekundach na rok. |
| WF-09 | Pandemia | Aplikacja pokazuje ostatnią edycję każdego biegu jako procent edycji z 2019 r. |
| WF-10 | Wzrost biegów | Aplikacja pokazuje średni roczny wzrost frekwencji biegów z co najmniej 5 edycjami. |
| WF-11 | Wyróżnienie biegu | Kliknięcie biegu w rankingu albo wybór w polu „Wyróżniony bieg” wyróżnia ten bieg na wszystkich wykresach, a wskaźniki liczą się tylko dla niego. |
| WF-12 | Dane | Aplikacja pokazuje tabelę edycji, którą można pobrać jako plik CSV. |
| WF-13 | Brak danych | Gdy wybrane filtry nie obejmują żadnych danych, aplikacja wyświetla komunikat z podpowiedzią zamiast pustego wykresu. |

# 3. Wymagania niefunkcjonalne

- Aplikacja działa w przeglądarce internetowej. Użytkownik nie instaluje żadnego oprogramowania.
- Interfejs jest dostępny w języku polskim. Liczby są zapisywane w polskim formacie (np. 16 154, 36,9%).
- Dane są przesyłane przez połączenie HTTPS.
- Aplikacja działa niezależnie od portalu miasta: korzysta z bazy zbudowanej wcześniej z pobranych danych.
- Proces ETL można powtórzyć jednym poleceniem i za każdym razem daje ten sam wynik, bo buduje bazę od nowa z tych samych plików.
- Dane są wczytywane z bazy raz i przechowywane w pamięci podręcznej aplikacji, więc zmiana filtrów nie wymaga ponownego odczytu bazy.
- Na serwerze aplikacja ma limit 512 MB pamięci i jednego rdzenia procesora.

# 4. Architektura aplikacji

## 4.1. Technologie

| Warstwa | Technologia | Rola |
|---|---|---|
| Język | Python 3.11 lub nowszy | cały projekt |
| Pobranie danych | biblioteka `requests` | odczyt tabel z API portalu |
| Przetwarzanie danych | biblioteka `pandas` 3.1 | czyszczenie, ujednolicenie, obliczanie miar |
| Baza danych | SQLite | przechowywanie danych w modelu relacyjnym, widok z miarami |
| Interfejs | Streamlit 1.68 | dashboard: filtry, wskaźniki, siatka wykresów, tabele |
| Wykresy | Plotly 7.2 | interaktywne wykresy |
| Testy | pytest | testy automatyczne |
| Wdrożenie | Docker, serwer Caddy | uruchomienie na serwerze i połączenie HTTPS |

## 4.2. Schemat działania

1. Proces ETL pobiera 12 tabel z API portalu Otwarte Dane Kraków.
2. Surowe tabele są zapisywane bez zmian w folderze `data/raw`.
3. Proces ETL czyści dane, ujednolica je i ładuje do bazy `data/biegi.db`, a następnie sprawdza ich spójność.
4. Użytkownik otwiera aplikację w przeglądarce.
5. Aplikacja odczytuje dane z bazy.
6. Użytkownik wybiera filtry i może wyróżnić jeden bieg.
7. Aplikacja oblicza miary dla wybranych danych i wyświetla wykresy oraz tabele.

Kroki 1–3 odpowiadają klasycznemu podziałowi na źródło danych, obszar przygotowania danych i bazę analityczną:

| Element | W projekcie |
|---|---|
| Źródło danych (OLTP) | API portalu Otwarte Dane Kraków |
| Obszar przygotowania danych (DSA) | surowe pliki JSON w folderze `data/raw` |
| Baza analityczna (DW) | baza SQLite `biegi.db` w modelu relacyjnym |
| ETL | moduły `extract`, `transform`, `load` (punkt 5.6) |

## 4.3. Moduły aplikacji

| Moduł | Zadanie |
|---|---|
| `biegi/sources.py` | słownik biegów (adres tabeli w API, kategoria, dystans) i słownik krajów z kontynentami |
| `biegi/extract.py` | pobieranie tabel z API portalu |
| `biegi/cleaning.py` | czyszczenie pojedynczych wartości: czasów, numerów edycji, nazwisk, nazw krajów |
| `biegi/transform.py` | zamiana surowych tabel na jednolite edycje i zwycięstwa |
| `biegi/load.py`, `biegi/schema.sql` | budowa bazy danych i kontrola spójności |
| `biegi/etl.py` | uruchomienie całego procesu ETL |
| `biegi/analysis.py` | odczyt danych z bazy i obliczanie miar |
| `biegi/charts.py` | wykresy |
| `app.py` | interfejs użytkownika: filtry, wskaźniki, siatka wykresów i tabele |

# 5. Struktura danych

## 5.1. Źródła danych

Dane pochodzą z kategorii „Sport i rekreacja” portalu <https://otwartedane.um.krakow.pl>. Portal udostępnia je przez API (adresy zaczynające się od `https://api.um.krakow.pl/`) w formacie JSON. Każdy wiersz opisuje jedną edycję biegu w jednym roku.

| Tabela źródłowa | Wiersze | Lata | Dystans |
|---|---:|---|---|
| Cracovia Maraton | 25 | 2002–2026 | 42 195 m |
| Cracovia Maraton HandBike | 25 | 2002–2026 | 42 195 m |
| Cracovia Maraton Rim Push i Active Wheelchair | 24 | 2003–2026 | 42 195 m |
| Cracovia Maraton Rim Push | 22 | 2003–2026 | 42 195 m |
| Mini Cracovia Maraton | 21 | 2006–2026 | 4 200 m |
| Cracovia Maraton na Rolkach | 21 | 2006–2026 | 42 195 m |
| Bieg Trzech Kopców | 20 | 2007–2026 | ok. 13 000 m |
| Cracovia Półmaraton Królewski | 13 | 2014–2026 | 21 097 m |
| Bieg Nocny | 13 | 2014–2026 | 10 000 m |
| Krakowska Piątka | 12 | 2015–2026 | 5 000 m |
| Krakowski Bieg Kobiet | 4 | 2024–2026 | 2 000–10 000 m |
| Cracovia Walkathon | 3 | 2024–2026 | 4 200 m |
| **Razem** | **203** | **2002–2026** | |

Kolumny w tabelach źródłowych: rok, numer edycji, liczba uczestników ogółem, liczba mężczyzn, liczba kobiet oraz – osobno dla mężczyzn i kobiet – zwycięzca, jego narodowość i czas.

## 5.2. Ocena jakości danych

Przegląd pobranych danych pokazał, że tabel nie da się połączyć bez wcześniejszego uporządkowania:

| Problem | Przykład |
|---|---|
| Ta sama kolumna ma różne nazwy | `Uczestnicy_ogółem`, `Uczestnicy`, `Uczestniczki` |
| Tabele mają różny układ | Krakowska Piątka ma nazwę wydarzenia zamiast numeru edycji; Bieg Kobiet nie ma kolumn dla mężczyzn, ma za to datę i dystans |
| Rok bez biegu jest zapisany jako tekst | „brak wydarzenia”, „brak wydarzeń” w kolumnie z numerem edycji |
| Rok bez biegu jest zapisany jako pusty wiersz | Cracovia Półmaraton 2020 |
| Tekst w miejscu wartości | „bez pomiaru czasu” w kolumnie z narodowością (Cracovia Walkathon) |
| Zbędne spacje | „Mołdawia ” i „Mołdawia”, „XI ” |
| Literówki | „Wegry” |
| Ten sam zawodnik zapisany na kilka sposobów | „Hilary Kiptum Maiyo Kimaiyo” i „Hillary Kiptum Maiyo Kimaiyo” |
| Liczby zapisane jako ułamki | rok `2.002000000000000e+003` |
| Czas zapisany jako tekst, w dwóch formatach | „02:19:23” oraz „1900-01-01T00:12:29” (Mini Cracovia Maraton) |
| Liczby zapisane jako tekst | „1” zamiast 1 (Cracovia Maraton Rim Push) |
| Brak czasu zwycięzcy | mężczyźni w Cracovia Maraton na Rolkach |
| Ten sam zawodnik przy dwóch krajach | Lilia Fiskovicz: Mołdawia (5 razy) i Ukraina (1 raz) |
| Dwa biegi w jednym roku | Krakowski Bieg Kobiet 2026: 5 000 m i 10 000 m |
| Braki danych | Cracovia Maraton Rim Push ma liczbę uczestników tylko w 3 z 22 wierszy |

## 5.3. Model pojęciowy

Model pojęciowy pokazuje, o czym są dane, bez szczegółów technicznych.

- **Kategoria** – rodzaj rywalizacji: bieg, rolki, wózki i handbike, nordic walking.
- **Bieg** – cykliczna impreza, np. Cracovia Maraton albo Bieg Nocny.
- **Edycja** – jedno rozegranie biegu w danym roku, z liczbą uczestników.
- **Zawodnik** – zwycięzca co najmniej jednej edycji.
- **Kraj** – kraj, który zawodnik reprezentuje.

Związki między encjami:

- Jedna kategoria obejmuje wiele biegów (1 do wielu).
- Jeden bieg ma wiele edycji (1 do wielu).
- Edycję wygrywa wielu zawodników (kobieta i mężczyzna), a jeden zawodnik może wygrać wiele edycji (wiele do wielu). Związek ma własne atrybuty: czas i klasyfikację.
- Wielu zawodników reprezentuje jeden kraj (wiele do 1).

![Model pojęciowy – diagram związków encji](img/model-pojeciowy.png)

Prostokąty to encje, owale to atrybuty (podkreślony atrybut jest kluczem), a romby to związki. Atrybut „uczestnicy” jest złożony: składa się z liczby kobiet i liczby mężczyzn.

## 5.4. Model logiczny

W modelu logicznym związek „wygrywa” (wiele do wielu) staje się osobną tabelą `zwyciestwo`. Każda tabela ma klucz główny (PK), a powiązania są zapisane kluczami obcymi (FK).

![Model logiczny – tabele i powiązania](img/model-logiczny.png)

### Tabela `kategoria`

| Kolumna | Opis |
|---|---|
| id_kategorii (PK) | identyfikator kategorii |
| nazwa | bieg, rolki, wózki i handbike, nordic walking |

### Tabela `bieg`

| Kolumna | Opis |
|---|---|
| id_biegu (PK) | identyfikator biegu |
| id_kategorii (FK) | kategoria biegu |
| nazwa | np. Cracovia Maraton |
| impreza | wydarzenie, w ramach którego bieg się odbywa, np. weekend Cracovia Maratonu |
| tabela_zrodlowa | nazwa tabeli w API portalu, z której pochodzą dane |

### Tabela `edycja`

| Kolumna | Opis |
|---|---|
| id_edycji (PK) | identyfikator edycji |
| id_biegu (FK) | bieg, którego dotyczy edycja |
| rok | rok rozegrania |
| numer_edycji | numer kolejny edycji (w źródle zapisany cyframi rzymskimi) |
| nazwa_wydarzenia | nazwa, jeśli zmienia się co roku, np. „Piątka dla Niepodległej” |
| data_wydarzenia | dokładna data, jeśli jest w źródle |
| dystans_m | dystans w metrach |
| czy_odbyla_sie | 1 – bieg się odbył, 0 – nie odbył się albo źródło nie podaje dla tego roku żadnych danych |
| uczestnicy | liczba uczestników ogółem |
| mezczyzni | liczba mężczyzn |
| kobiety | liczba kobiet |

### Tabela `zwyciestwo`

| Kolumna | Opis |
|---|---|
| id_zwyciestwa (PK) | identyfikator |
| id_edycji (FK) | wygrana edycja |
| id_zawodnika (FK) | zwycięzca |
| klasyfikacja | K – kobiety, M – mężczyźni |
| czas_s | czas zwycięzcy w sekundach |

### Tabela `zawodnik`

| Kolumna | Opis |
|---|---|
| id_zawodnika (PK) | identyfikator zawodnika |
| id_kraju (FK) | reprezentowany kraj |
| imie_nazwisko | imię i nazwisko po ujednoliceniu pisowni |

### Tabela `kraj`

| Kolumna | Opis |
|---|---|
| id_kraju (PK) | identyfikator kraju |
| nazwa | nazwa kraju |
| kontynent | kontynent (słownik dodany w projekcie, nie pochodzi ze źródła) |

## 5.5. Model fizyczny

Dane są przechowywane w bazie SQLite, czyli w jednym pliku `biegi.db`. Taka baza nie wymaga serwera, a przy tej ilości danych (około 200 edycji) jest w zupełności wystarczająca.

```sql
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
```

Uwagi do modelu fizycznego:

- Czas jest liczbą sekund, a nie tekstem, dzięki czemu można liczyć średnie, minima i trend.
- Rok bez biegu zostaje w tabeli `edycja` z wartością `czy_odbyla_sie = 0` i pustymi liczbami uczestników. Na wykresie widać wtedy przerwę, a średnie nie są zaniżane przez zera.
- Ograniczenia `CHECK` i `UNIQUE` pilnują poprawności danych przy każdym ładowaniu.
- Miary liczone z danych (udział kobiet, zmiana rok do roku) nie są zapisywane w tabelach. Wylicza je widok:

```sql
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
```

## 5.6. Proces ETL

Proces ETL (Extract, Transform, Load) pobiera dane z portalu, porządkuje je i ładuje do bazy. Uruchamia się go jednym poleceniem i można go powtarzać: za każdym razem buduje bazę od nowa z tych samych plików źródłowych, więc wynik jest zawsze taki sam.

**Extract – pobranie.** Skrypt odczytuje 12 tabel z API portalu i zapisuje każdą bez zmian jako plik JSON w folderze `data/raw`. Surowe pliki zostają jako dowód, co dokładnie przyszło ze źródła.

**Transform – przekształcenie.** Reguły odpowiadają problemom opisanym w punkcie 5.2:

| Reguła | Przed | Po |
|---|---|---|
| Jedna nazwa kolumny z liczbą uczestników | `Uczestnicy_ogółem`, `Uczestnicy`, `Uczestniczki` | `uczestnicy` |
| Liczby jako liczby całkowite | `2.002000000000000e+003` | `2002` |
| Numer edycji jako liczba | „XIV” | `14` |
| Czas jako sekundy | „02:19:23” | `8363` |
| Czas z doklejoną datą | „1900-01-01T00:12:29” | `749` |
| Liczby zapisane jako tekst | „1” | `1` |
| Usunięcie zbędnych spacji | „Mołdawia ” | „Mołdawia” |
| Poprawa literówek w nazwach krajów | „Wegry” | „Węgry” |
| Ujednolicenie pisowni nazwisk (słownik poprawek) | „Hillary Kiptum Maiyo Kimaiyo” | „Hilary Kiptum Maiyo Kimaiyo” |
| Oznaczenie roku bez biegu | „brak wydarzenia” lub pusty wiersz | `czy_odbyla_sie = 0` |
| Jeden kraj na zawodnika | Mołdawia (5 razy), Ukraina (1 raz) | kraj podawany najczęściej: Mołdawia |
| Tekst „bez pomiaru czasu” | wpis w kolumnie z narodowością | brak zwycięzcy dla tej edycji |
| Rozdzielenie kobiet i mężczyzn | dwie grupy kolumn w jednym wierszu | dwa wiersze w tabeli `zwyciestwo` |
| Uzupełnienie dystansu i kategorii | brak w większości tabel | słownik biegów w projekcie |
| Uzupełnienie kontynentu | brak w źródle | słownik krajów w projekcie |

**Load – ładowanie.** Dane trafiają do tabel w kolejności wynikającej z kluczy obcych: `kategoria`, `bieg`, `kraj`, `zawodnik`, `edycja`, `zwyciestwo`.

**Kontrola po załadowaniu.** Skrypt sprawdza, że:

- liczba edycji w bazie zgadza się z liczbą wierszy w plikach źródłowych,
- w każdej edycji, w której podano wszystkie trzy liczby, kobiety i mężczyźni sumują się do liczby uczestników,
- każde zwycięstwo wskazuje istniejącą edycję i istniejącego zawodnika.

Rozbieżności są wypisywane w raporcie z ładowania. Po załadowaniu baza zawiera 203 edycje (167 odbytych), 308 zwycięstw, 183 zawodników i 17 krajów.

# 6. Algorytmy analityczne

## 6.1. Miary

Każde pytanie z punktu 1.1 ma swoją miarę i swój wykres.

| Pytanie | Miara | Sposób obliczenia | Wykres |
|---|---|---|---|
| 1. Frekwencja | liczba uczestników; zmiana rok do roku | suma uczestników wybranych biegów w roku; (uczestnicy w roku − uczestnicy w poprzednim roku) / uczestnicy w poprzednim roku | słupkowy: lata i suma uczestników; poziomy słupkowy: ranking biegów w ostatnim roku |
| 2. Udział kobiet | udział kobiet w %; zmiana w punktach procentowych | kobiety / uczestnicy × 100 | dwie kropki na bieg: pierwsza i ostatnia edycja |
| 3. Zwycięzcy | liczba zwycięstw według kraju i zawodnika | zliczenie wierszy tabeli `zwyciestwo` | poziomy słupkowy: kraje; tabela: zawodnicy z więcej niż jednym zwycięstwem |
| 4. Czasy zwycięzców | czas zwycięzcy; trend | regresja liniowa czasu względem roku | punktowy z linią trendu, osobno dla kobiet i mężczyzn |
| 5. Wpływ pandemii | ostatnia edycja w stosunku do 2019 r. | uczestnicy w ostatniej edycji / uczestnicy w 2019 r. × 100 | poziomy słupkowy z linią 100% |
| 6. Wzrost biegów | średni roczny wzrost | (ostatnia edycja / pierwsza edycja)^(1 / liczba lat) − 1 | tabela, tylko biegi z co najmniej 5 edycjami |

Lata, w których bieg się nie odbył, nie są liczone jako zero. Zmiana rok do roku jest liczona do poprzedniego roku, w którym bieg się odbył. Udział kobiet nie obejmuje biegu tylko dla kobiet, bo z definicji miałby 100%.

Nad każdym wykresem jest jedno zdanie z wnioskiem, liczone z wybranych danych, np. „39 340 osób w 2026 r., 55 razy więcej niż w 2002 r.”. Po zmianie filtrów zdanie zmienia się razem z wykresem.

## 6.2. Filtrowanie danych

Pasek filtrów jest na górze strony:

- biegi – przyciski do zaznaczania dowolnego zestawu z 12 biegów; domyślnie zaznaczone są wszystkie imprezy z kategorii „bieg”;
- lata – suwak od 2002 do 2026;
- zwycięzcy – wszyscy, kobiety albo mężczyźni; dotyczy wykresów zwycięzców i czasów;
- wyróżniony bieg – jeden bieg, który jest wyróżniony kolorem na wszystkich wykresach.

Wyróżnienie działa jak filtr krzyżowy w narzędziach BI: po wybraniu biegu wskaźniki liczą się tylko dla niego, na wykresie lat jego część jest pokazana na tle sumy wszystkich biegów, wykres krajów pokazuje tylko jego zwycięzców, a wykres czasów przełącza się na ten bieg. Na pozostałych wykresach ten bieg jest kolorowy, a reszta szara. Bieg można wybrać z listy albo kliknąć jego słupek w rankingu biegów.

Przykład: kliknięcie „Bieg Nocny” pokazuje, że w 2026 r. wystartowało w nim 7 484 osób (19% wszystkich uczestników), że kobiety stanowią 45,8% uczestników i że w tym biegu najczęściej wygrywają Polacy.

## 6.3. Trend czasów zwycięzców

Trend jest wyznaczany metodą najmniejszych kwadratów: do punktów (rok, czas zwycięzcy w sekundach) dopasowywana jest prosta. Jej nachylenie mówi, o ile sekund średnio zmienia się czas zwycięzcy co rok. Wartość ujemna oznacza, że zwycięzcy biegają coraz szybciej. Trend jest liczony osobno dla kobiet i mężczyzn, gdy bieg ma czasy z co najmniej dwóch lat.

## 6.4. Najważniejsze wyniki

- Cracovia Maraton: 718 uczestników w 2002 r. i 6 670 w 2026 r.; udział kobiet wzrósł z 4,0% do 19,2%.
- Cracovia Półmaraton Królewski jest największym biegiem: 3 740 uczestników w 2014 r. i 16 154 w 2026 r.
- W Biegu Nocnym kobiety stanowią już 45,8% uczestników (33,1% w 2014 r.).
- W 2020 r. nie odbył się żaden bieg. W 2021 r. wróciły tylko dwa: Cracovia Półmaraton Królewski i Bieg Trzech Kopców.

# 7. Interfejs użytkownika

Aplikacja jest dashboardem na jednym ekranie, bez zakładek. Od góry:

1. **Pasek filtrów** – biegi, lata, klasyfikacja zwycięzców i wyróżniony bieg (punkt 6.2).
2. **Pięć wskaźników** – uczestnicy i udział kobiet w ostatnim roku ze zmianą do poprzedniego roku (zielona strzałka w górę, czerwona w dół), liczba odbytych edycji, rekord frekwencji i kraj z największą liczbą zwycięstw.
3. **Siatka sześciu wykresów** w ramkach, każdy z tytułem i jednym zdaniem z wnioskiem:
    - uczestnicy w kolejnych latach,
    - biegi według frekwencji w ostatnim roku (kliknięcie słupka wyróżnia bieg),
    - udział kobiet w pierwszej i ostatniej edycji każdego biegu,
    - zwycięstwa według kraju,
    - czasy zwycięzców z linią trendu,
    - ostatnia edycja jako procent roku 2019.
4. **Sekcja „Dane”** (rozwijana) – tabela edycji z pobraniem CSV, najczęstsi zwycięzcy i średni roczny wzrost biegów.

Kolor ma jedno znaczenie: wyróżnia to, o czym mówi wniosek albo wybrany bieg. Pozostałe dane są szare. Po najechaniu kursorem na wykres pojawia się dokładna wartość.

![Górna część ekranu: filtry, wskaźniki, frekwencja i ranking biegów](img/app-dashboard-gora.png)

![Dolna część ekranu: udział kobiet, zwycięzcy według kraju, czasy zwycięzców i powrót po pandemii](img/app-dashboard-dol.png)

![Ten sam ekran po kliknięciu „Bieg Nocny”: wskaźniki liczą się dla tego biegu, a na wykresach jest on wyróżniony](img/app-wyroznienie.png)

![Rozwinięta sekcja „Dane” z tabelą edycji i najczęstszymi zwycięzcami](img/app-dane.png)

# 8. Instrukcja użytkownika

## 8.1. Wykonanie analizy

1. Otwórz aplikację w przeglądarce: <https://biegi.178.104.224.109.sslip.io>.
2. Na pasku filtrów zaznacz biegi, które chcesz analizować. Kliknięcie przycisku biegu dodaje go albo usuwa.
3. Suwakiem „Lata” ustaw zakres lat.
4. Odczytaj wskaźniki pod paskiem filtrów. Strzałka przy liczbie pokazuje zmianę do poprzedniego roku.
5. Przeczytaj zdania z wnioskami nad wykresami. Najedź kursorem na wykres, żeby zobaczyć dokładne wartości.
6. Kliknij bieg na wykresie „Biegi według frekwencji” albo wybierz go w polu „Wyróżniony bieg”, żeby zobaczyć ten bieg na tle pozostałych.
7. Wróć do widoku wszystkich biegów, wybierając „Wszystkie biegi” w polu „Wyróżniony bieg”.
8. Przełącznikiem „Zwycięzcy” ogranicz wykresy zwycięzców i czasów do kobiet albo mężczyzn.
9. Rozwiń sekcję „Dane”, żeby zobaczyć tabelę edycji i pobrać ją jako plik CSV.

## 8.2. Typowe problemy

- Komunikat „Dla wybranych filtrów nie ma żadnej odbytej edycji”: wybrane biegi nie odbyły się w wybranych latach. Zaznacz więcej biegów albo poszerz zakres lat.
- Napis „Żaden z wybranych biegów nie odbył się w 2019 r. i później” na wykresie pandemii: wybrane biegi powstały po 2019 r. (np. Krakowski Bieg Kobiet), więc nie ma z czym porównać.
- Napis „Brak czasów zwycięzców dla wybranych filtrów” na wykresie czasów: źródło nie podaje czasów dla wybranych biegów (np. Cracovia Walkathon odbywa się bez pomiaru czasu).
- Wykres czasów pokazuje inny bieg niż wyróżniony: wyróżniony bieg nie ma czasów zwycięzców, więc wykres pokazuje Cracovia Maraton.
- Pusty rok na wykresie uczestników: w tym roku żaden z wybranych biegów się nie odbył (szare pole „pandemia” to lata 2020–2021).
- Strona długo się wczytuje przy pierwszym otwarciu: aplikacja uruchamia się na serwerze. Kolejne zmiany filtrów działają od razu.

# 9. Instalacja i konfiguracja

## 9.1. Wymagania

- System operacyjny macOS, Linux lub Windows.
- Python 3.11 lub nowszy oraz narzędzie `uv`, które instaluje biblioteki z pliku `uv.lock`.
- Przeglądarka internetowa.
- Dostęp do internetu – tylko do pobrania bibliotek i danych z portalu.
- Do uruchomienia na serwerze: Docker oraz serwer WWW z obsługą HTTPS (w projekcie: Caddy).

## 9.2. Instalacja lokalna

```bash
git clone https://github.com/MiloszFilimowski/krakow-biegi.git
cd krakow-biegi
uv sync                               # instaluje biblioteki
uv run python -m biegi.etl --download # pobiera dane z portalu i buduje bazę
uv run streamlit run app.py           # otwiera aplikację w przeglądarce
```

Polecenie `uv run python -m biegi.etl` bez `--download` buduje bazę z plików zapisanych wcześniej w folderze `data/raw`. Repozytorium zawiera te pliki i gotową bazę, więc aplikację można uruchomić także bez dostępu do portalu.

## 9.3. Wdrożenie na serwerze

Aplikacja działa na serwerze w kontenerze Docker. Kontener nasłuchuje tylko lokalnie (port 3105), a z internetu udostępnia go serwer Caddy przez HTTPS. Caddy sam uzyskuje i odnawia certyfikat.

```bash
git clone https://github.com/MiloszFilimowski/krakow-biegi.git /srv/krakow-biegi
cd /srv/krakow-biegi
docker compose up -d --build
```

Wpis w konfiguracji serwera Caddy:

```
biegi.178.104.224.109.sslip.io {
    encode zstd gzip
    reverse_proxy 127.0.0.1:3105
}
```

Adres korzysta z usługi sslip.io, która zamienia nazwę zawierającą adres IP na ten adres. Nie wymaga własnej domeny, ale działa tylko dopóki serwer ma ten sam adres IP.

## 9.4. Aktualizacja danych

Gdy miasto opublikuje wyniki z kolejnego roku, wystarczy ponownie uruchomić proces ETL z opcją `--download`, zapisać zmiany w repozytorium i na serwerze wykonać `git pull` oraz `docker compose up -d --build`. Nowy bieg dodaje się jednym wpisem w słowniku biegów w pliku `biegi/sources.py`.

# 10. Bezpieczeństwo

- Aplikacja nie zbiera danych od użytkowników: nie ma logowania, formularzy ani przesyłania plików.
- Aplikacja korzysta wyłącznie z danych publicznych, udostępnionych przez Urząd Miasta Krakowa do swobodnego wykorzystania. Nie przetwarza danych wrażliwych.
- Aplikacja tylko odczytuje bazę danych. Bazę zmienia wyłącznie proces ETL uruchamiany przez administratora.
- Proces ETL zapisuje dane do bazy zapytaniami z parametrami, a nie przez sklejanie tekstu zapytania, więc dane ze źródła nie mogą zmienić zapytania SQL.
- Dane z portalu są traktowane wyłącznie jako dane: są sprawdzane (np. odpowiedź bez pola z danymi jest odrzucana) i nigdy nie są wykonywane jako kod.
- Połączenie z aplikacją jest szyfrowane (HTTPS, certyfikat odnawiany automatycznie).
- Kontener z aplikacją nie jest dostępny bezpośrednio z internetu i ma ograniczoną pamięć oraz moc procesora.
- Wysyłanie statystyk użycia Streamlit jest wyłączone.

# 11. Testy

Projekt ma 68 testów automatycznych (pytest). Uruchamia się je poleceniem `uv run pytest`. Wybrane scenariusze:

| ID | Scenariusz | Oczekiwany rezultat |
|---|---|---|
| T-01 | Odczyt numeru edycji zapisanego cyframi rzymskimi | „XIV” daje 14, „brak wydarzenia” daje brak numeru. |
| T-02 | Odczyt czasu w dwóch formatach ze źródła | „02:19:23” daje 8363 s, „1900-01-01T00:12:29” daje 749 s. |
| T-03 | Ujednolicenie pisowni zawodnika | „Hillary Kiptum Maiyo Kimaiyo” i „Hilary Kiptum Maiyo Kimaiyo” to jedna osoba z 7 zwycięstwami. |
| T-04 | Rok oznaczony jako „brak wydarzenia” | Edycja zostaje w bazie jako nieodbyta, bez uczestników i zwycięzców. |
| T-05 | Tabela Krakowskiego Biegu Kobiet o innym układzie | Dystans, data i zwyciężczyni są odczytane poprawnie. |
| T-06 | Pełny proces ETL na danych z portalu | Baza ma 203 edycje i 12 biegów, jedyną uwagą jest zawodniczka podana przy dwóch krajach. |
| T-07 | Zgodność liczb ze źródłem | Cracovia Maraton: 718 uczestników w 2002 r. i 6 670 w 2026 r. |
| T-08 | Widok z miarami | Udział kobiet w Cracovia Maratonie 2026 wynosi 19,2%, zmiana do 2025 r. +5,4%. |
| T-09 | Zmiana rok do roku przy przerwie w biegu | Lata bez biegu są pominięte, zmiana jest liczona do poprzedniej odbytej edycji. |
| T-10 | Udział biegów w łącznej frekwencji | Udziały w każdym roku sumują się do 100%. |
| T-11 | Trend czasów zwycięzców | Nachylenie prostej jest zgodne z obliczeniem kontrolnym; przy jednym roku trend nie jest liczony. |
| T-12 | Udział kobiet bez biegu tylko dla kobiet | Bieg, w którym startują tylko kobiety, nie podnosi udziału kobiet we wskaźniku. |
| T-13 | Zmiana do poprzedniego roku we wskaźnikach | Lata bez biegu są pominięte; przy jednym roku zmiana nie jest pokazywana. |

Wszystkie 68 testów przechodzi. Dodatkowo aplikację sprawdzono w przeglądarce Chrome pod adresem publicznym: wszystkie wykresy wyświetlają się bez błędów, a kliknięcie biegu w rankingu wyróżnia go na wszystkich wykresach.

# 12. Utrzymanie i historia zmian

## 12.1. Utrzymanie

Kod jest przechowywany w publicznym repozytorium na GitHubie. Po każdej zmianie należy uruchomić testy, a na serwerze pobrać zmiany i przebudować kontener (punkt 9.3). Dane aktualizuje się według punktu 9.4, najlepiej raz w roku, po opublikowaniu przez miasto wyników z kolejnego sezonu.

## 12.2. Historia wersji

| Wersja | Data | Zmiany |
|---|---|---|
| 1.0.0 | 12.12.2026 | Pierwsze wydanie: proces ETL, baza danych, aplikacja z sześcioma analizami w zakładkach, wdrożenie na serwerze. |
| 1.1.0 | 12.12.2026 | Dashboard na jednym ekranie: pasek filtrów, wskaźniki ze zmianą rok do roku, siatka wykresów z wnioskami, wyróżnianie biegu kliknięciem, tabela danych z pobraniem CSV. |

## 12.3. Planowane rozszerzenia

- Automatyczne pobieranie danych z portalu raz w miesiącu.
- Eksport wykresów i pozostałych tabel do plików CSV i PDF.
- Mapa krajów zwycięzców.
- Wyniki wszystkich uczestników, jeśli miasto je udostępni – pozwoliłyby analizować np. średni czas i grupy wiekowe.
- Stały adres w domenie zamiast adresu opartego na IP serwera.
