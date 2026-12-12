---
title: "Analiza frekwencji krakowskich imprez biegowych"
subtitle: "Aplikacja analityczna – projekt i dokumentacja"
author: "Miłosz Filimowski"
date: "grudzień 2026"
lang: pl
---

# 1. Cel projektu

Celem projektu było zbudowanie aplikacji, która analizuje frekwencję i wyniki imprez biegowych organizowanych w Krakowie w latach 2002–2026. Aplikacja pobiera dane z miejskiego portalu Otwarte Dane Kraków, porządkuje je w jednej bazie danych i pokazuje wyniki analiz na interaktywnych wykresach.

Dokument opisuje wymagania, źródła danych, trzy modele danych (pojęciowy, logiczny i fizyczny), proces przetwarzania danych, sposób ich analizy oraz gotową aplikację.

# 2. Wymagania biznesowe

- Aplikacja ma zawierać dane o krakowskich imprezach biegowych: liczbę uczestników (ogółem, kobiet i mężczyzn) oraz zwycięzców, ich kraje i czasy.
- Dane mają pochodzić z jednego źródła: portalu Otwarte Dane Kraków (Urząd Miasta Krakowa, dostawca danych: Zarząd Infrastruktury Sportowej w Krakowie).
- Aplikacja ma odpowiadać na pytania:
    1. Jak zmieniała się liczba uczestników każdego biegu w kolejnych latach?
    2. Jak zmieniał się udział kobiet wśród uczestników?
    3. Z jakich krajów pochodzą zwycięzcy i którzy zawodnicy wygrywali wielokrotnie?
    4. Czy zwycięzcy biegają coraz szybciej?
    5. Jak pandemia COVID-19 wpłynęła na biegi i czy frekwencja wróciła do poziomu z 2019 roku?
    6. Które biegi rosną najszybciej i jaki mają udział w łącznej liczbie uczestników?
- Odbiorcami są organizator biegów, urząd miasta oraz osoby zainteresowane bieganiem w Krakowie.
- Użytkownik ma móc wybrać bieg, zakres lat i klasyfikację (kobiety lub mężczyźni), a wykresy mają się od razu przeliczać.

# 3. Wymagania techniczne

- Aplikacja webowa uruchamiana w przeglądarce, bez instalowania czegokolwiek po stronie użytkownika.
- Całość działa na systemach macOS, Windows i Linux.
- Dane po pobraniu są zapisywane lokalnie, więc aplikacja działa także wtedy, gdy portal miasta jest niedostępny.
- Proces pobierania i ładowania danych można powtórzyć jednym poleceniem (np. po dodaniu przez miasto wyników z kolejnego roku).

| Warstwa | Narzędzie | Rola |
|---|---|---|
| Pobranie danych | Python (biblioteka `requests`) | odczyt tabel z API portalu |
| Przetwarzanie (ETL) | Python (biblioteka `pandas`) | czyszczenie, ujednolicenie, ładowanie |
| Baza danych | SQLite | przechowywanie danych w modelu relacyjnym |
| Analiza | SQL (widoki) i `pandas` | obliczanie miar |
| Prezentacja | Streamlit i Plotly | strona z filtrami i wykresami |

# 4. Źródła danych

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

## Ocena jakości danych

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

# 5. Model pojęciowy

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

# 6. Model logiczny

W modelu logicznym związek „wygrywa” (wiele do wielu) staje się osobną tabelą `zwyciestwo`. Każda tabela ma klucz główny (PK), a powiązania są zapisane kluczami obcymi (FK).

![Model logiczny – tabele i powiązania](img/model-logiczny.png)

## Tabela `kategoria`

| Kolumna | Opis |
|---|---|
| id_kategorii (PK) | identyfikator kategorii |
| nazwa | bieg, rolki, wózki i handbike, nordic walking |

## Tabela `bieg`

| Kolumna | Opis |
|---|---|
| id_biegu (PK) | identyfikator biegu |
| id_kategorii (FK) | kategoria biegu |
| nazwa | np. Cracovia Maraton |
| impreza | wydarzenie, w ramach którego bieg się odbywa, np. weekend Cracovia Maratonu |
| tabela_zrodlowa | nazwa tabeli w API portalu, z której pochodzą dane |

## Tabela `edycja`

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

## Tabela `zwyciestwo`

| Kolumna | Opis |
|---|---|
| id_zwyciestwa (PK) | identyfikator |
| id_edycji (FK) | wygrana edycja |
| id_zawodnika (FK) | zwycięzca |
| klasyfikacja | K – kobiety, M – mężczyźni |
| czas_s | czas zwycięzcy w sekundach |

## Tabela `zawodnik`

| Kolumna | Opis |
|---|---|
| id_zawodnika (PK) | identyfikator zawodnika |
| id_kraju (FK) | reprezentowany kraj |
| imie_nazwisko | imię i nazwisko po ujednoliceniu pisowni |

## Tabela `kraj`

| Kolumna | Opis |
|---|---|
| id_kraju (PK) | identyfikator kraju |
| nazwa | nazwa kraju |
| kontynent | kontynent (słownik dodany w projekcie, nie pochodzi ze źródła) |

# 7. Model fizyczny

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

# 8. Proces ETL

Proces ETL (Extract, Transform, Load) pobiera dane z portalu, porządkuje je i ładuje do bazy. Uruchamia się go jednym poleceniem i można go powtarzać: za każdym razem buduje bazę od nowa z tych samych plików źródłowych, więc wynik jest zawsze taki sam.

**Extract – pobranie.** Skrypt odczytuje 12 tabel z API portalu i zapisuje każdą bez zmian jako plik JSON w folderze `data/raw`. Surowe pliki zostają jako dowód, co dokładnie przyszło ze źródła.

**Transform – przekształcenie.** Reguły odpowiadają problemom opisanym w rozdziale 4:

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

# 9. Sposób analizy danych

Każde pytanie z rozdziału 2 ma swoją miarę i swój wykres.

| Pytanie | Miara | Sposób obliczenia | Wykres |
|---|---|---|---|
| 1. Frekwencja | liczba uczestników; zmiana rok do roku | (uczestnicy w roku − uczestnicy rok wcześniej) / uczestnicy rok wcześniej | liniowy: lata i liczba uczestników, osobna linia dla każdego biegu |
| 2. Udział kobiet | udział kobiet w % | kobiety / uczestnicy × 100 | liniowy: lata i udział kobiet |
| 3. Zwycięzcy | liczba zwycięstw według kraju, kontynentu i zawodnika | zliczenie wierszy tabeli `zwyciestwo` | słupkowy: kraje; tabela: zawodnicy z więcej niż jednym zwycięstwem |
| 4. Czasy zwycięzców | czas zwycięzcy; trend; rekord trasy | regresja liniowa czasu względem roku; minimum czasu | punktowy z linią trendu, osobno dla kobiet i mężczyzn |
| 5. Wpływ COVID-19 | frekwencja po przerwie w stosunku do 2019 r. | uczestnicy w roku / uczestnicy w 2019 r. × 100 | słupkowy: lata 2019–2026 jako % poziomu z 2019 r. |
| 6. Porównanie biegów | udział biegu w łącznej frekwencji; średni roczny wzrost | uczestnicy biegu / suma uczestników w roku; (ostatni rok / pierwszy rok)^(1 / liczba lat) − 1 | słupkowy skumulowany: lata i suma uczestników z podziałem na biegi |

Najważniejsze wyniki analizy:

- Cracovia Maraton: 718 uczestników w 2002 r. i 6 670 w 2026 r.; udział kobiet wzrósł z 4,0% do 19,2%.
- Cracovia Półmaraton Królewski jest największym biegiem: 3 740 uczestników w 2014 r. i 16 154 w 2026 r.
- W Biegu Nocnym kobiety stanowią już 45,8% uczestników (33,1% w 2014 r.).
- W 2020 r. nie odbył się żaden bieg. W 2021 r. wróciły tylko dwa: Cracovia Półmaraton Królewski i Bieg Trzech Kopców.

# 10. Aplikacja

Aplikacja jest jedną stroną z panelem filtrów (bieg, zakres lat, klasyfikacja) i sześcioma zakładkami, po jednej na każde pytanie:

1. **Frekwencja** – liczba uczestników w kolejnych latach i zmiana rok do roku.
2. **Kobiety i mężczyźni** – udział kobiet w kolejnych latach.
3. **Zwycięzcy** – kraje i kontynenty zwycięzców, zawodnicy z wieloma zwycięstwami.
4. **Czasy** – czasy zwycięzców z linią trendu i rekordami trasy.
5. **COVID-19** – przerwa w latach 2020–2021 i powrót frekwencji.
6. **Porównanie biegów** – udział biegów w łącznej frekwencji i tempo wzrostu.

Nad zakładkami znajdują się cztery liczby podsumowujące wybrany zakres: łączna liczba uczestników, liczba odbytych edycji, rekordowa frekwencja i udział kobiet w ostatnim roku.

Zrzuty ekranu pokazują aplikację z domyślnymi filtrami: wszystkie imprezy z kategorii „bieg”, lata 2002–2026.

![Okno aplikacji: filtry po lewej, liczby podsumowujące i zakładki](img/app-okno.png)

![Zakładka „Frekwencja”: w latach bez biegu linia jest przerwana](img/app-frekwencja.png)

![Zakładka „Kobiety i mężczyźni”: udział kobiet w każdym biegu](img/app-kobiety.png)

![Zakładka „Zwycięzcy”: zwycięstwa według kraju i zawodnicy z wieloma zwycięstwami](img/app-zwyciezcy.png)

![Zakładka „Czasy”: Cracovia Maraton, rekordy trasy i linia trendu](img/app-czasy.png)

![Zakładka „COVID-19”: frekwencja jako procent poziomu z 2019 r.](img/app-covid.png)

![Zakładka „Porównanie biegów”: łączna frekwencja z podziałem na biegi](img/app-porownanie.png)

# 11. Uruchomienie

Do uruchomienia potrzebny jest Python oraz narzędzie `uv`, które instaluje biblioteki.

```bash
uv sync                               # instaluje biblioteki
uv run python -m biegi.etl --download # pobiera dane z portalu i buduje bazę
uv run streamlit run app.py           # otwiera aplikację w przeglądarce
uv run pytest                         # uruchamia testy (59)
```

Polecenie `uv run python -m biegi.etl` bez `--download` buduje bazę z plików zapisanych wcześniej w folderze `data/raw`.

# 12. Zakres wykonanych prac

| Część | Wynik |
|---|---|
| Projekt | wymagania, model pojęciowy, logiczny i fizyczny, opis ETL i analiz (rozdziały 2–9) |
| Proces ETL | skrypt pobierający 12 tabel z portalu, czyszczący dane i budujący bazę |
| Baza danych | plik `biegi.db`: 203 edycje, 308 zwycięstw, 183 zawodników, 17 krajów |
| Aplikacja | strona z filtrami i sześcioma zakładkami z wykresami (rozdział 10) |
| Testy | 59 testów automatycznych: czyszczenie danych, budowa bazy, obliczenia miar |

# 13. Podsumowanie

Projekt opiera się na otwartych danych miasta Krakowa o dwunastu imprezach biegowych z lat 2002–2026. Dane źródłowe są niejednolite, dlatego główną częścią pracy było ich uporządkowanie w jednym modelu relacyjnym: kategoria, bieg, edycja, zwycięstwo, zawodnik i kraj. Na tak przygotowanej bazie aplikacja odpowiada na sześć pytań o frekwencję, udział kobiet, zwycięzców, czasy, wpływ pandemii i porównanie biegów.

Rozwiązanie jest łatwe do rozwijania: po opublikowaniu przez miasto wyników z kolejnego roku wystarczy ponownie uruchomić proces ETL, a po dodaniu nowego biegu – dopisać jeden wiersz w słowniku biegów.
