import pygame
import os

_SHEET_YOL = os.path.join(os.path.dirname(__file__), "..", "..", "UI", "Font_Lief.png")

# Her karakterin font sayfasındaki kesin sınırları (x_start, x_end)
_COL_X = [
    (1, 7),   (11, 17),  (21, 28),  (31, 37),  (41, 48),  (51, 57),
    (61, 68), (71, 79),  (81, 89),  (91, 97),  (101,108), (111,118),
    (121,129),(131,138), (141,148), (151,158), (161,167), (171,177),
]

# Her satırın font sayfasındaki kesin sınırları (y_start, y_end)
_ROW_Y = [
    (2,  13),   # satır 0 — semboller
    (16, 28),   # satır 1 — rakamlar + noktalama
    (31, 41),   # satır 2 — büyük harf A–N
    (48, 57),   # satır 3 — büyük harf O–Z
    (63, 74),   # satır 4 — küçük harf a–n
    (76, 89),   # satır 5 — küçük harf o–z + özel
]

# Karakter → (satır, sütun) eşlemesi
_CHAR_MAP = {
    '.': (0, 0), '!': (0, 1), '?': (0, 2), '"': (0, 3), '&': (0, 4),
    '%': (0, 5), "'": (0, 6), '(': (0, 7), ')': (0, 8), '_': (0, 9),
    '+': (0,10), '-': (0,11), '=': (0,12), '*': (0,13),
    '0': (1, 0), '1': (1, 1), '2': (1, 2), '3': (1, 3), '4': (1, 4),
    '5': (1, 5), '6': (1, 6), '7': (1, 7), '8': (1, 8), '9': (1, 9),
    ':': (1,10), ';': (1,11), ',': (1,12),
    'A': (2, 0), 'B': (2, 1), 'C': (2, 2), 'D': (2, 3), 'E': (2, 4),
    'F': (2, 5), 'G': (2, 6), 'H': (2, 7), 'I': (2, 8), 'J': (2, 9),
    'K': (2,10), 'L': (2,11), 'M': (2,12), 'N': (2,13), 'Ü': (2,15),
    'O': (3, 0), 'P': (3, 1), 'Q': (3, 2), 'R': (3, 3), 'S': (3, 4),
    'T': (3, 5), 'U': (3, 6), 'V': (3, 7), 'W': (3, 8), 'X': (3, 9),
    'Y': (3,10), 'Z': (3,11),
    'a': (4, 0), 'b': (4, 1), 'c': (4, 2), 'd': (4, 3), 'e': (4, 4),
    'f': (4, 5), 'g': (4, 6), 'h': (4, 7), 'i': (4, 8), 'j': (4, 9),
    'k': (4,10), 'l': (4,11), 'm': (4,12), 'n': (4,13),
    'o': (5, 0), 'p': (5, 1), 'q': (5, 2), 'r': (5, 3), 's': (5, 4),
    't': (5, 5), 'u': (5, 6), 'v': (5, 7), 'w': (5, 8), 'x': (5, 9),
    'y': (5,10), 'z': (5,11),
}

# Türkçe karakter normalleştirme
_TR_NORM = {
    'İ': 'I', 'ı': 'i', 'Ş': 'S', 'ş': 's',
    'Ğ': 'G', 'ğ': 'g', 'Ç': 'C', 'ç': 'c',
    'Ö': 'O', 'ö': 'o',
}

_BOSLUK  = 5   # boşluk karakteri genişliği (native px)
_GAP     = 1   # karakterler arası boşluk (px)

_sheet  = None
_cache  = {}   # (ch, olcek, renk) → Surface


def _hazirla():
    global _sheet
    if _sheet is None:
        _sheet = pygame.image.load(_SHEET_YOL).convert()


def _harf(ch, olcek, renk):
    key = (ch, olcek, renk)
    if key in _cache:
        return _cache[key]

    _hazirla()
    if ch not in _CHAR_MAP:
        _cache[key] = None
        return None

    satir, sutun = _CHAR_MAP[ch]
    y0, y1 = _ROW_Y[satir]
    x0, x1 = _COL_X[sutun]
    w = x1 - x0 + 1
    h = y1 - y0 + 1

    yuzey = pygame.Surface((w, h), pygame.SRCALPHA)
    for py in range(h):
        for px in range(w):
            pix = _sheet.get_at((x0 + px, y0 + py))
            if pix[0] < 128:          # siyah piksel = karakter
                yuzey.set_at((px, py), (renk[0], renk[1], renk[2], 255))

    if olcek != 1:
        yuzey = pygame.transform.scale(yuzey, (w * olcek, h * olcek))

    _cache[key] = yuzey
    return yuzey


def _norm(ch):
    return _TR_NORM.get(ch, ch)


def genislik(metin, olcek=2):
    """Metnin piksel genişliğini döner."""
    _hazirla()
    toplam = 0
    for ch in metin:
        n = _norm(ch)
        if n == ' ':
            toplam += _BOSLUK * olcek + _GAP
        elif n in _CHAR_MAP:
            _, sutun = _CHAR_MAP[n]
            x0, x1 = _COL_X[sutun]
            toplam += (x1 - x0 + 1) * olcek + _GAP
    return max(0, toplam - _GAP)


def ciz(yuzey, metin, x, y, renk=(255, 255, 255), olcek=2):
    """Metni yüzeye (x, y) konumuna çizer."""
    cx = x
    for ch in metin:
        n = _norm(ch)
        if n == ' ':
            cx += _BOSLUK * olcek + _GAP
            continue
        surf = _harf(n, olcek, renk)
        if surf is None:
            cx += _BOSLUK * olcek + _GAP
            continue
        yuzey.blit(surf, (cx, y))
        cx += surf.get_width() + _GAP


def ciz_ortala(yuzey, metin, y, renk=(255, 255, 255), olcek=2):
    """Metni yatayda ortalayarak çizer."""
    w = genislik(metin, olcek)
    x = (yuzey.get_width() - w) // 2
    ciz(yuzey, metin, x, y, renk, olcek)
