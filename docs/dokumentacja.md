---
title: "Analiza frekwencji krakowskich imprez biegowych"
subtitle: "Dokumentacja aplikacji analitycznej"
author: "Miłosz Filimowski"
date: "12.12.2026"
lang: pl
---

| | |
|---|---|
| Wersja dokumentu | 1.0 |
| Wersja aplikacji | 1.0.0 |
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
- prezentowanie wyników na wykresach liniowych, słupkowych i punktowych oraz w tabelach.

## 1.4. Ograniczenia

- Źródło podaje dane roczne: jedna edycja biegu to jeden wiersz z liczbą uczestników i zwycięzcami. Aplikacja nie zawiera wyników wszystkich biegaczy, więc nie analizuje np. średniego czasu uczestników.
- Dystanse biegów i kontynenty krajów nie występują w źródle. Zostały uzupełnione w słowniku w kodzie projektu (`biegi/sources.py`).
- Cracovia Maraton Rim Push ma w źródle liczbę uczestników tylko dla 3 z 22 lat, więc jego wyniki są niepełne.
- Dane aktualizuje się, uruchamiając ponownie proces ETL (punkt 9.4). Aplikacja nie pobiera ich sama.
- Aplikacja nie ma kont użytkowników ani eksportu wyników do pliku.

# 2. Wymagania funkcjonalne

| ID | Wymaganie | Opis |
|---|---|---|
| WF-01 | Pobranie danych | Proces ETL pobiera 12 tabel z API portalu Otwarte Dane Kraków i zapisuje je bez zmian w folderze `data/raw`. |
| WF-02 | Przygotowanie danych | Proces ETL czyści dane, ujednolica je i ładuje do bazy SQLite, a na koniec sprawdza ich spójność. |
| WF-03 | Filtry | Użytkownik wybiera biegi, zakres lat i klasyfikację zwycięzców (wszyscy, kobiety, mężczyźni). Wszystkie wykresy przeliczają się od razu. |
| WF-04 | Podsumowanie | Aplikacja pokazuje łączną liczbę uczestników, liczbę odbytych edycji, rekord frekwencji i udział kobiet w ostatnim roku. |
| WF-05 | Frekwencja | Aplikacja pokazuje liczbę uczestników w kolejnych latach i zmianę do poprzedniej edycji. |
| WF-06 | Udział kobiet | Aplikacja pokazuje udział kobiet w każdym biegu oraz łączną liczbę kobiet i mężczyzn. |
| WF-07 | Zwycięzcy | Aplikacja pokazuje liczbę zwycięstw według kraju i kontynentu oraz listę zawodników z więcej niż jednym zwycięstwem. |
| WF-08 | Czasy | Dla wybranego biegu aplikacja pokazuje czasy zwycięzców, linię trendu, rekord trasy i tempo zmiany czasu w sekundach na rok. |
| WF-09 | COVID-19 | Aplikacja pokazuje frekwencję od 2019 r. jako procent poziomu z 2019 r. i wymienia biegi, które nie odbyły się w latach 2020–2021. |
| WF-10 | Porównanie biegów | Aplikacja pokazuje łączną frekwencję z podziałem na biegi i średni roczny wzrost każdego biegu. |
| WF-11 | Brak danych | Gdy wybrane filtry nie obejmują żadnych danych, aplikacja wyświetla komunikat z podpowiedzią zamiast pustego wykresu. |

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
| Interfejs | Streamlit 1.68 | strona z filtrami, zakładkami i tabelami |
| Wykresy | Plotly 7.2 | interaktywne wykresy |
| Testy | pytest | testy automatyczne |
| Wdrożenie | Docker, serwer Caddy | uruchomienie na serwerze i połączenie HTTPS |

## 4.2. Schemat działania

1. Proces ETL pobiera 12 tabel z API portalu Otwarte Dane Kraków.
2. Surowe tabele są zapisywane bez zmian w folderze `data/raw`.
3. Proces ETL czyści dane, ujednolica je i ładuje do bazy `data/biegi.db`, a następnie sprawdza ich spójność.
4. Użytkownik otwiera aplikację w przeglądarce.
5. Aplikacja odczytuje dane z bazy.
6. Użytkownik wybiera filtry i zakładkę z analizą.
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
| `app.py` | interfejs użytkownika: filtry, podsumowanie i zakładki |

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
| 1. Frekwencja | liczba uczestników; zmiana rok do roku | (uczestnicy w roku − uczestnicy rok wcześniej) / uczestnicy rok wcześniej | liniowy: lata i liczba uczestników, osobna linia dla każdego biegu |
| 2. Udział kobiet | udział kobiet w % | kobiety / uczestnicy × 100 | liniowy: lata i udział kobiet |
| 3. Zwycięzcy | liczba zwycięstw według kraju, kontynentu i zawodnika | zliczenie wierszy tabeli `zwyciestwo` | słupkowy: kraje; tabela: zawodnicy z więcej niż jednym zwycięstwem |
| 4. Czasy zwycięzców | czas zwycięzcy; trend; rekord trasy | regresja liniowa czasu względem roku; minimum czasu | punktowy z linią trendu, osobno dla kobiet i mężczyzn |
| 5. Wpływ COVID-19 | frekwencja po przerwie w stosunku do 2019 r. | uczestnicy w roku / uczestnicy w 2019 r. × 100 | słupkowy: lata 2019–2026 jako % poziomu z 2019 r. |
| 6. Porównanie biegów | udział biegu w łącznej frekwencji; średni roczny wzrost | uczestnicy biegu / suma uczestników w roku; (ostatni rok / pierwszy rok)^(1 / liczba lat) − 1 | słupkowy skumulowany: lata i suma uczestników z podziałem na biegi |

Lata, w których bieg się nie odbył, nie są liczone jako zero. Zmiana rok do roku jest liczona do poprzedniej odbytej edycji, a na wykresach liniowych w takich latach linia jest przerwana.

## 6.2. Filtrowanie danych

Użytkownik wybiera w panelu po lewej stronie:

- biegi – dowolny zestaw z 12 biegów; domyślnie wybrane są wszystkie imprezy z kategorii „bieg”;
- zakres lat – od 2002 do 2026;
- klasyfikację zwycięzców – wszyscy, kobiety albo mężczyźni; dotyczy zakładek „Zwycięzcy” i „Czasy”.

Przykład: wybranie tylko Cracovia Maratonu i lat 2014–2026 pokazuje frekwencję, udział kobiet i zwycięzców maratonu z tych lat.

## 6.3. Trend czasów zwycięzców

Trend jest wyznaczany metodą najmniejszych kwadratów: do punktów (rok, czas zwycięzcy w sekundach) dopasowywana jest prosta. Jej nachylenie mówi, o ile sekund średnio zmienia się czas zwycięzcy co rok. Wartość ujemna oznacza, że zwycięzcy biegają coraz szybciej. Trend jest liczony osobno dla kobiet i mężczyzn, gdy bieg ma czasy z co najmniej dwóch lat.

## 6.4. Najważniejsze wyniki

- Cracovia Maraton: 718 uczestników w 2002 r. i 6 670 w 2026 r.; udział kobiet wzrósł z 4,0% do 19,2%.
- Cracovia Półmaraton Królewski jest największym biegiem: 3 740 uczestników w 2014 r. i 16 154 w 2026 r.
- W Biegu Nocnym kobiety stanowią już 45,8% uczestników (33,1% w 2014 r.).
- W 2020 r. nie odbył się żaden bieg. W 2021 r. wróciły tylko dwa: Cracovia Półmaraton Królewski i Bieg Trzech Kopców.

# 7. Interfejs użytkownika

Aplikacja jest jedną stroną. Po lewej stronie znajduje się panel filtrów (punkt 6.2). Na górze strony są cztery liczby podsumowujące wybrany zakres: łączna liczba uczestników, liczba odbytych edycji, rekord frekwencji i udział kobiet w ostatnim roku. Pod nimi jest sześć zakładek, po jednej na każde pytanie:

1. **Frekwencja** – liczba uczestników w kolejnych latach i zmiana do poprzedniej edycji.
2. **Kobiety i mężczyźni** – udział kobiet w każdym biegu oraz łączna liczba kobiet i mężczyzn.
3. **Zwycięzcy** – zwycięstwa według kraju i kontynentu, zawodnicy z wieloma zwycięstwami.
4. **Czasy** – wybór biegu, rekordy trasy, tempo zmiany czasu i wykres czasów z linią trendu.
5. **COVID-19** – frekwencja jako procent poziomu z 2019 r. i lista biegów, które się nie odbyły.
6. **Porównanie biegów** – łączna frekwencja z podziałem na biegi i tabela tempa wzrostu.

Po najechaniu kursorem na wykres pojawia się dokładna wartość. Gdy filtry nie obejmują żadnych danych, zamiast wykresu pojawia się komunikat, co zmienić.

Zrzuty ekranu pokazują aplikację z domyślnymi filtrami: wszystkie imprezy z kategorii „bieg”, lata 2002–2026.

![Okno aplikacji: filtry po lewej, liczby podsumowujące i zakładki](img/app-okno.png)

![Zakładka „Frekwencja”: w latach bez biegu linia jest przerwana](img/app-frekwencja.png)

![Zakładka „Kobiety i mężczyźni”: udział kobiet w każdym biegu](img/app-kobiety.png)

![Zakładka „Zwycięzcy”: zwycięstwa według kraju i zawodnicy z wieloma zwycięstwami](img/app-zwyciezcy.png)

![Zakładka „Czasy”: Cracovia Maraton, rekordy trasy i linia trendu](img/app-czasy.png)

![Zakładka „COVID-19”: frekwencja jako procent poziomu z 2019 r.](img/app-covid.png)

![Zakładka „Porównanie biegów”: łączna frekwencja z podziałem na biegi](img/app-porownanie.png)

# 8. Instrukcja użytkownika

## 8.1. Wykonanie analizy

1. Otwórz aplikację w przeglądarce: <https://biegi.178.104.224.109.sslip.io>.
2. W panelu po lewej stronie wybierz biegi, które chcesz porównać. Bieg usuwa się krzyżykiem przy jego nazwie, a dodaje z listy rozwijanej.
3. Suwakiem „Lata” ustaw zakres lat.
4. Odczytaj cztery liczby podsumowujące na górze strony.
5. Wybierz zakładkę z pytaniem, które Cię interesuje.
6. Najedź kursorem na wykres, aby zobaczyć dokładne wartości. Kliknięcie nazwy biegu w legendzie ukrywa go na wykresie.
7. W zakładce „Czasy” wybierz z listy bieg, którego czasy chcesz zobaczyć.
8. W zakładkach „Zwycięzcy” i „Czasy” możesz ograniczyć wyniki do kobiet albo mężczyzn opcją „Klasyfikacja zwycięzców”.

## 8.2. Typowe problemy

- Komunikat „Dla wybranych filtrów nie ma żadnej odbytej edycji”: wybrane biegi nie odbyły się w wybranych latach. Dodaj biegi albo poszerz zakres lat.
- Komunikat „Żaden z wybranych biegów nie odbył się w 2019 r.” w zakładce „COVID-19”: wybrane biegi powstały po 2019 r. (np. Krakowski Bieg Kobiet), więc nie ma z czym porównać. Dodaj bieg, który odbył się w 2019 r.
- Komunikat „Brak czasów zwycięzców” w zakładce „Czasy”: źródło nie podaje czasów dla wybranych biegów (np. Cracovia Walkathon odbywa się bez pomiaru czasu).
- Przerwa w linii na wykresie: w tym roku bieg się nie odbył, najczęściej w latach 2020–2021.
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

Projekt ma 59 testów automatycznych (pytest). Uruchamia się je poleceniem `uv run pytest`. Wybrane scenariusze:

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

Wszystkie 59 testów przechodzi. Dodatkowo aplikację sprawdzono w przeglądarce Chrome: wszystkie zakładki wyświetlają wykresy bez błędów, zarówno uruchomione lokalnie, jak i pod adresem publicznym.

# 12. Utrzymanie i historia zmian

## 12.1. Utrzymanie

Kod jest przechowywany w publicznym repozytorium na GitHubie. Po każdej zmianie należy uruchomić testy, a na serwerze pobrać zmiany i przebudować kontener (punkt 9.3). Dane aktualizuje się według punktu 9.4, najlepiej raz w roku, po opublikowaniu przez miasto wyników z kolejnego sezonu.

## 12.2. Historia wersji

| Wersja | Data | Zmiany |
|---|---|---|
| 1.0.0 | 12.12.2026 | Pierwsze wydanie: proces ETL, baza danych, aplikacja z sześcioma analizami, wdrożenie na serwerze. |

## 12.3. Planowane rozszerzenia

- Automatyczne pobieranie danych z portalu raz w miesiącu.
- Eksport wykresów i tabel do plików CSV i PDF.
- Mapa krajów zwycięzców.
- Wyniki wszystkich uczestników, jeśli miasto je udostępni – pozwoliłyby analizować np. średni czas i grupy wiekowe.
- Stały adres w domenie zamiast adresu opartego na IP serwera.
