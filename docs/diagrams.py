"""Rysuje dwa diagramy do dokumentacji: model pojęciowy (notacja Chena) i model logiczny."""

from pathlib import Path

OUT_DIR = Path(__file__).parent / "img"
FONT = "font-family='Helvetica, Arial, sans-serif'"
STROKE = "stroke='#1f2937' stroke-width='1.5'"

ENTITY_W, ENTITY_H = 124, 50
OVAL_RX, OVAL_RY = 58, 21
DIAMOND_W, DIAMOND_H = 58, 34
CONCEPTUAL_TOP = 150


def svg_page(width, height, body, top=0):
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height - top}' "
        f"viewBox='0 {top} {width} {height - top}'>"
        f"<rect y='{top}' width='{width}' height='{height - top}' fill='white'/>{''.join(body)}</svg>"
    )


def line(a, b):
    return f"<line x1='{a[0]}' y1='{a[1]}' x2='{b[0]}' y2='{b[1]}' {STROKE}/>"


def text(x, y, label, size=13, weight="normal", underline=False, anchor="middle", fill="#111827"):
    decoration = " text-decoration='underline'" if underline else ""
    return (
        f"<text x='{x}' y='{y}' {FONT} font-size='{size}' font-weight='{weight}' "
        f"text-anchor='{anchor}' dominant-baseline='central' fill='{fill}'{decoration}>{label}</text>"
    )


def entity(pos, label):
    x, y = pos
    return (
        f"<rect x='{x - ENTITY_W / 2}' y='{y - ENTITY_H / 2}' width='{ENTITY_W}' height='{ENTITY_H}' "
        f"fill='#dbeafe' {STROKE}/>" + text(x, y, label, 14, "bold")
    )


def oval(pos, label, is_key=False):
    x, y = pos
    return (
        f"<ellipse cx='{x}' cy='{y}' rx='{OVAL_RX}' ry='{OVAL_RY}' fill='#fefce8' {STROKE}/>"
        + text(x, y, label, 13, underline=is_key)
    )


def diamond(pos, label):
    x, y = pos
    points = f"{x - DIAMOND_W},{y} {x},{y - DIAMOND_H} {x + DIAMOND_W},{y} {x},{y + DIAMOND_H}"
    return f"<polygon points='{points}' fill='#fde68a' {STROKE}/>" + text(x, y, label, 13)


def conceptual_model():
    row = 300
    entities = {
        "KATEGORIA": (80, row),
        "BIEG": (350, row),
        "EDYCJA": (620, row),
        "ZAWODNIK": (920, row),
        "KRAJ": (920, 530),
    }
    wins = (770, row)
    relations = [
        ("obejmuje", (215, row), "KATEGORIA", "BIEG", "1", "N"),
        ("ma", (485, row), "BIEG", "EDYCJA", "1", "N"),
        ("wygrywa", wins, "EDYCJA", "ZAWODNIK", "N", "M"),
        ("reprezentuje", (920, 420), "ZAWODNIK", "KRAJ", "N", "1"),
    ]
    participants = (590, 410)
    attributes = [
        (entities["KATEGORIA"], (80, 190), "nazwa kategorii", True),
        (entities["BIEG"], (265, 190), "nazwa biegu", True),
        (entities["BIEG"], (384, 190), "impreza", False),
        (entities["EDYCJA"], (503, 190), "rok", True),
        (entities["EDYCJA"], (622, 190), "numer edycji", False),
        (entities["EDYCJA"], (460, 410), "dystans", False),
        (entities["EDYCJA"], participants, "uczestnicy", False),
        (entities["EDYCJA"], (720, 410), "czy się odbyła", False),
        (participants, (525, 490), "kobiety", False),
        (participants, (650, 490), "mężczyźni", False),
        (wins, (745, 190), "czas", False),
        (wins, (866, 190), "klasyfikacja", False),
        (entities["ZAWODNIK"], (987, 190), "imię i nazwisko", True),
        (entities["KRAJ"], (775, 500), "nazwa kraju", True),
        (entities["KRAJ"], (775, 565), "kontynent", False),
    ]

    lines, shapes, labels = [], [], []
    for owner, pos, label, is_key in attributes:
        lines.append(line(owner, pos))
        shapes.append(oval(pos, label, is_key))
    for label, pos, left, right, card_left, card_right in relations:
        start, end = entities[left], entities[right]
        lines += [line(start, pos), line(pos, end)]
        shapes.append(diamond(pos, label))
        if start[1] == end[1]:
            labels.append(text(start[0] + ENTITY_W / 2 + 8, row - 12, card_left, 13, "bold"))
            labels.append(text(end[0] - ENTITY_W / 2 - 8, row - 12, card_right, 13, "bold"))
        else:
            labels.append(text(start[0] + 14, start[1] + ENTITY_H / 2 + 14, card_left, 13, "bold"))
            labels.append(text(end[0] + 14, end[1] - ENTITY_H / 2 - 14, card_right, 13, "bold"))
    shapes += [entity(pos, label) for label, pos in entities.items()]
    return svg_page(1060, 610, lines + shapes + labels, top=CONCEPTUAL_TOP)


TABLES = {
    "kategoria": ((40, 30), ["id_kategorii PK", "nazwa"]),
    "bieg": ((350, 30), ["id_biegu PK", "id_kategorii FK", "nazwa", "impreza", "tabela_zrodlowa"]),
    "edycja": (
        (660, 30),
        [
            "id_edycji PK",
            "id_biegu FK",
            "rok",
            "numer_edycji",
            "nazwa_wydarzenia",
            "data_wydarzenia",
            "dystans_m",
            "czy_odbyla_sie",
            "uczestnicy",
            "mezczyzni",
            "kobiety",
        ],
    ),
    "kraj": ((40, 370), ["id_kraju PK", "nazwa", "kontynent"]),
    "zawodnik": ((350, 370), ["id_zawodnika PK", "id_kraju FK", "imie_nazwisko"]),
    "zwyciestwo": (
        (660, 370),
        ["id_zwyciestwa PK", "id_edycji FK", "id_zawodnika FK", "klasyfikacja", "czas_s"],
    ),
}
TABLE_W, HEADER_H, ROW_H = 220, 30, 22


def table_box(name):
    (x, y), columns = TABLES[name]
    height = HEADER_H + ROW_H * len(columns) + 6
    parts = [
        f"<rect x='{x}' y='{y}' width='{TABLE_W}' height='{height}' fill='white' {STROKE}/>",
        f"<rect x='{x}' y='{y}' width='{TABLE_W}' height='{HEADER_H}' fill='#dbeafe' {STROKE}/>",
        text(x + TABLE_W / 2, y + HEADER_H / 2, name, 14, "bold"),
    ]
    for index, column in enumerate(columns):
        row_y = y + HEADER_H + ROW_H * index + ROW_H / 2 + 3
        column_name, _, mark = column.partition(" ")
        parts.append(text(x + 12, row_y, column_name, 12, anchor="start", underline=mark == "PK"))
        if mark:
            parts.append(text(x + TABLE_W - 12, row_y, mark, 11, "bold", anchor="end", fill="#1d4ed8"))
    return "".join(parts)


def table_edge(name, side):
    (x, y), columns = TABLES[name]
    height = HEADER_H + ROW_H * len(columns) + 6
    return {
        "left": (x, y + HEADER_H / 2),
        "right": (x + TABLE_W, y + HEADER_H / 2),
        "top": (x + TABLE_W / 2, y),
        "bottom": (x + TABLE_W / 2, y + height),
    }[side]


def logical_model():
    links = [
        ("kategoria", "right", "bieg", "left"),
        ("bieg", "right", "edycja", "left"),
        ("edycja", "bottom", "zwyciestwo", "top"),
        ("kraj", "right", "zawodnik", "left"),
        ("zawodnik", "right", "zwyciestwo", "left"),
    ]
    body = []
    for one, one_side, many, many_side in links:
        start, end = table_edge(one, one_side), table_edge(many, many_side)
        body.append(line(start, end))
        if start[1] == end[1]:
            body.append(text(start[0] + 12, start[1] - 11, "1", 13, "bold"))
            body.append(text(end[0] - 12, end[1] - 11, "N", 13, "bold"))
        else:
            body.append(text(start[0] + 12, start[1] + 12, "1", 13, "bold"))
            body.append(text(end[0] + 12, end[1] - 12, "N", 13, "bold"))
    body += [table_box(name) for name in TABLES]
    return svg_page(920, 530, body)


def main():
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "model-pojeciowy.svg").write_text(conceptual_model(), encoding="utf-8")
    (OUT_DIR / "model-logiczny.svg").write_text(logical_model(), encoding="utf-8")


if __name__ == "__main__":
    main()
