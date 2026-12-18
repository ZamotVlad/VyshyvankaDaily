"""Знак дня: дата -> унікальна розетка хрестиком (1900-01-01..2100-12-31)."""

from datetime import date

THREADS = {
    "red": "#B3261E",
    "black": "#231C18",
    "gold": "#C9A227",
    "green": "#2E6B3A",
    "bordo": "#7D0F18",
    "blue": "#2A4F8A",
}
THIRD = [
    "gold",
    "gold",
    "black",
    "green",
    "red",
    "gold",
    "gold",
    "gold",
    "black",
    "red",
    "red",
    "gold",
]
PAIRS = [
    ("red", "black"),
    ("black", "red"),
    ("red", "gold"),
    ("bordo", "gold"),
    ("black", "gold"),
    ("blue", "red"),
    ("red", "blue"),
    ("green", "red"),
    ("red", "green"),
    ("blue", "gold"),
    ("black", "green"),
    ("bordo", "black"),
]
CENTER = [
    lambda a, b: (2 if a == 0 else 1) if b == 0 and a <= 2 else 0,
    lambda a, b: 1 if a + b == 2 else 2 if a == 0 else 0,
    lambda a, b: (2 if a + b == 0 else 1) if a + b <= 2 else 0,
    lambda a, b: (2 if a == 0 else 1) if a <= 1 else 0,
    lambda a, b: 1 if a == 1 and b == 0 else 2 if a == 1 and b == 1 else 1 if a == 0 else 0,
    lambda a, b: (2 if a == 0 else 1) if a == b and a <= 2 else 0,
    lambda a, b: (2 if a == 0 else 1) if (b == 0 or a == b) and a <= 2 else 0,
    lambda a, b: 1 if a == 2 else 2 if a == 0 else 0,
    lambda a, b: 1 if a + b == 2 else 2 if b == 0 and a == 1 else 0,
    lambda a, b: 1 if a == 2 and b in (0, 2) else 2 if a == 0 else 0,
]
RAYS = [
    lambda a, b: (2 if a == 8 else 1) if b == 0 and 3 <= a <= 8 else 0,
    lambda a, b: 1 if b == 0 and a in (3, 5, 7) else 0,
    lambda a, b: 1 if (b == 0 and 3 <= a <= 8) or (b == 1 and a in (5, 7)) else 0,
    lambda a, b: 1 if b == 1 and 3 <= a <= 7 else 0,
    lambda a, b: (
        2 if a == 7 and b == 0 else 1 if (b == 0 and 3 <= a <= 5) or abs(a - 7) + b == 1 else 0
    ),
    lambda a, b: 1 if (b == 0 and 3 <= a <= 5) or (a == 6 and b == 1) or (a >= 7 and b == 2) else 0,
    lambda a, b: 2 if a == 8 and b == 0 else 1 if b == 0 and a in (3, 4, 6) else 0,
    lambda a, b: 1 if (b == 0 and 3 <= a <= 7) or (b == 1 and a in (4, 7)) else 0,
    lambda a, b: 1 if abs(a - 4) + b == 1 or abs(a - 7) + b == 1 else 0,
    lambda a, b: 1 if (b == 0 and 3 <= a <= 8) or (b == 1 and a == 7) or (b == 2 and a == 6) else 0,
]
DIAG = [
    lambda a, b: a == b and 3 <= a <= 5,
    lambda a, b: a == b and a in (3, 5),
    lambda a, b: (a == b and 3 <= a <= 4) or (a == 5 and b == 4),
    lambda a, b: (a, b) in ((6, 5), (5, 4), (5, 5)),
    lambda a, b: a == 5 and b >= 3,
    lambda a, b: a == b and 3 <= a <= 6,
    lambda a, b: (a == b and a >= 4) or (a == 6 and b == 4),
    lambda a, b: (a, b) in ((4, 4), (5, 3), (5, 5)),
]
FRAME = [
    lambda a, b: False,
    lambda a, b: a == 8 and b >= 4 and b % 2 == 0,
    lambda a, b: a == 8 and b >= 6,
    lambda a, b: (a, b) in ((8, 4), (7, 5)),
    lambda a, b: (a == 8 and b >= 4 and b % 2 == 0) or (a == 7 and b >= 3 and b % 2 == 1),
    lambda a, b: (a, b) in ((8, 7), (7, 6)),
    lambda a, b: (a, b) in ((8, 8), (8, 5)),
    lambda a, b: (a == 8 and b in (4, 5)) or (a == 7 and b in (6, 7)),
]
SIZES = (len(CENTER), len(RAYS), len(DIAG), len(FRAME), len(PAIRS))
TOTAL = 1
for _n in SIZES:
    TOTAL *= _n
EPOCH, LAST = date(1900, 1, 1), date(2100, 12, 31)
MUL, ADD = 48271, 12345


def parts(day: date) -> tuple:
    if not EPOCH <= day <= LAST:
        raise ValueError(day)
    k = ((day - EPOCH).days * MUL + ADD) % TOTAL
    out = []
    for n in SIZES:
        out.append(k % n)
        k //= n
    return tuple(out)


def zone(a, b):
    return 0 if a <= 2 else 1 if b <= 2 else 2 if a <= 6 else 3


def grid(p) -> list[list[str | None]]:
    ci, ri, di, fi, pi = p
    c1, c2 = (THREADS[k] for k in PAIRS[pi])
    c3 = THREADS[THIRD[pi]]
    rows = []
    for y in range(-10, 11):
        row = []
        for x in range(-10, 11):
            a, b = max(abs(x), abs(y)), min(abs(x), abs(y))
            col = None
            if a >= 9:
                # постійна восьмикутна рамка-медальйон
                if (a == 10 and b <= 6 and b % 2 == 0) or (
                    a + b == 16 and a >= 8 and b >= 6 and (a - b) % 2 == 0
                ):
                    col = c3
            else:
                z = zone(a, b)
                if z < 2:
                    v = (CENTER[ci] if z == 0 else RAYS[ri])(a, b)
                    col = c2 if v == 2 else c1 if v == 1 else None
                elif z == 2:
                    col = c2 if DIAG[di](a, b) else None
                else:
                    col = c3 if FRAME[fi](a, b) else None
            row.append(col)
        rows.append(row)
    return rows


def svg(g, label: str = "") -> str:
    """Знак як SVG для сервера (блок на головній): два стібки на хрестик."""
    s, n = 10, len(g)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -8 {n * s + 16} {n * s + 16}"'
        + (f' role="img" aria-label="{label}">' if label else ' aria-hidden="true">')
        + '<g stroke-linecap="round" stroke-width="2.9">'
    ]
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c:
                X, Y = x * s, y * s
                out.append(
                    f'<path d="M{X + 8.5} {Y + 1.5}L{X + 1.5} {Y + 8.5}"'
                    f' stroke="{c}" opacity=".75"/>'
                    f'<path d="M{X + 1.5} {Y + 1.5}L{X + 8.5} {Y + 8.5}" stroke="{c}"/>'
                )
    out.append("</g></svg>")
    return "".join(out)


def number(day: date) -> int:
    """Порядковий номер знака серед усіх днів (1..73 414)."""
    return (day - EPOCH).days + 1


DAYS_TOTAL = (LAST - EPOCH).days + 1
