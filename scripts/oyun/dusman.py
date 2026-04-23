import pygame
import os
import random
import math

KARE_EN      = 32
KARE_BOY     = 32
OLCEK        = 3
SPRITE_BOYUT = KARE_EN * OLCEK   # 96 px
MAVI_OLCEK   = 6
MAVI_BOYUT   = KARE_EN * MAVI_OLCEK   # 192 px

_SHEET_YOL = os.path.join(
    os.path.dirname(__file__),
    "..", "..",
    "karakterler", "SariKarakter",
    "prototype_character_yellow.png"
)

_MAVI_SHEET_YOL = os.path.join(
    os.path.dirname(__file__),
    "..", "..",
    "karakterler", "MaviKarakter",
    "prototype_character_blue.png"
)

def _kare_kes(sheet, satir, sutun, boyut=SPRITE_BOYUT, flip=False):
    kare = pygame.Surface((KARE_EN, KARE_BOY), pygame.SRCALPHA)
    kare.blit(sheet, (0, 0), (sutun * KARE_EN, satir * KARE_BOY, KARE_EN, KARE_BOY))
    if flip:
        kare = pygame.transform.flip(kare, True, False)
    return pygame.transform.scale(kare, (boyut, boyut))

_sheet = None
_anim  = {}
_mavi_sheet = None
_mavi_anim  = {}

def _sheet_hazirla():
    global _sheet, _anim
    if _sheet is not None:
        return
    _sheet = pygame.image.load(_SHEET_YOL).convert_alpha()
    _anim = {
        "asagi":  [_kare_kes(_sheet, 3, s)            for s in range(4)],
        "sag":    [_kare_kes(_sheet, 4, s)            for s in range(4)],
        "sol":    [_kare_kes(_sheet, 4, s, flip=True) for s in range(4)],
        "yukari": [_kare_kes(_sheet, 5, s)            for s in range(4)],
    }

def _mavi_sheet_hazirla():
    global _mavi_sheet, _mavi_anim
    if _mavi_sheet is not None:
        return
    _mavi_sheet = pygame.image.load(_MAVI_SHEET_YOL).convert_alpha()
    _mavi_anim = {
        "asagi":  [_kare_kes(_mavi_sheet, 3, s, MAVI_BOYUT)            for s in range(4)],
        "sag":    [_kare_kes(_mavi_sheet, 4, s, MAVI_BOYUT)            for s in range(4)],
        "sol":    [_kare_kes(_mavi_sheet, 4, s, MAVI_BOYUT, flip=True) for s in range(4)],
        "yukari": [_kare_kes(_mavi_sheet, 5, s, MAVI_BOYUT)            for s in range(4)],
    }

_FRAME_SAYISI = 4   # tüm yürüyüş animasyonlarında 4 kare var


class Dusman:
    KARE_GECIS = 6
    _SINIR     = SPRITE_BOYUT + 60   # ekranı bu kadar aşınca silinir

    def __init__(self, x, y, dx, dy, yon, hiz=4, hasar=15):
        _sheet_hazirla()
        self.x      = float(x)
        self.y      = float(y)
        self.dx     = dx
        self.dy     = dy
        self.yon    = yon
        self.hiz    = hiz
        self.hasar  = hasar   # oyuncuya çarptığında verilen hasar
        self.frame  = 0
        self._sayac = 0
        self.canli  = True

    def guncelle(self, oyun_en, oyun_boy):
        self.x += self.dx * self.hiz
        self.y += self.dy * self.hiz

        self._sayac += 1
        if self._sayac >= self.KARE_GECIS:
            self._sayac = 0
            self.frame  = (self.frame + 1) % _FRAME_SAYISI

        if (self.x < -self._SINIR or self.x > oyun_en  + self._SINIR or
                self.y < -self._SINIR or self.y > oyun_boy + self._SINIR):
            self.canli = False

    def ciz(self, yuzey):
        yuzey.blit(_anim[self.yon][self.frame], (int(self.x), int(self.y)))

    def hitbox(self):
        k = 32
        return pygame.Rect(int(self.x) + k, int(self.y) + k,
                           SPRITE_BOYUT - k * 2, SPRITE_BOYUT - k * 2)


class MaviDusman:
    KARE_GECIS = 5
    _SINIR     = MAVI_BOYUT + 100

    def __init__(self, x, y, dx, dy, yon, hiz=6, hasar=35):
        _mavi_sheet_hazirla()
        self.x      = float(x)
        self.y      = float(y)
        self.dx     = dx
        self.dy     = dy
        self.yon    = yon
        self.hiz    = hiz
        self.hasar  = hasar
        self.carpma_sesi = "mavi"
        self.frame  = 0
        self._sayac = 0
        self.canli  = True

    def guncelle(self, oyun_en, oyun_boy):
        self.x += self.dx * self.hiz
        self.y += self.dy * self.hiz

        self._sayac += 1
        if self._sayac >= self.KARE_GECIS:
            self._sayac = 0
            self.frame  = (self.frame + 1) % _FRAME_SAYISI

        if (self.x < -self._SINIR or self.x > oyun_en  + self._SINIR or
                self.y < -self._SINIR or self.y > oyun_boy + self._SINIR):
            self.canli = False

    def ciz(self, yuzey):
        yuzey.blit(_mavi_anim[self.yon][self.frame], (int(self.x), int(self.y)))

    def hitbox(self):
        k = 74
        return pygame.Rect(int(self.x) + k, int(self.y) + k,
                           MAVI_BOYUT - k * 2, MAVI_BOYUT - k * 2)


def _yon_bul(dx, dy):
    if abs(dx) >= abs(dy):
        return "sag" if dx > 0 else "sol"
    return "asagi" if dy > 0 else "yukari"


def _mavi_olasilik(round_no):
    if round_no < 2:
        return 0.0
    return min(0.14 + (round_no - 2) * 0.07, 0.55)


def mavi_dusman_olustur(oyun_en, oyun_boy, hiz=4, hasar=15):
    sb = MAVI_BOYUT
    kenar = random.choice(["sol_ust", "sag_ust", "sol_alt", "sag_alt"])

    if kenar == "sol_ust":
        x = random.randint(-sb * 2, -sb)
        y = random.randint(-sb * 2, -sb)
        hedef_x = random.randint(oyun_en // 2, oyun_en + sb)
        hedef_y = random.randint(oyun_boy // 2, oyun_boy + sb)
    elif kenar == "sag_ust":
        x = random.randint(oyun_en, oyun_en + sb)
        y = random.randint(-sb * 2, -sb)
        hedef_x = random.randint(-sb, oyun_en // 2)
        hedef_y = random.randint(oyun_boy // 2, oyun_boy + sb)
    elif kenar == "sol_alt":
        x = random.randint(-sb * 2, -sb)
        y = random.randint(oyun_boy, oyun_boy + sb)
        hedef_x = random.randint(oyun_en // 2, oyun_en + sb)
        hedef_y = random.randint(-sb, oyun_boy // 2)
    else:
        x = random.randint(oyun_en, oyun_en + sb)
        y = random.randint(oyun_boy, oyun_boy + sb)
        hedef_x = random.randint(-sb, oyun_en // 2)
        hedef_y = random.randint(-sb, oyun_boy // 2)

    dx = hedef_x - x
    dy = hedef_y - y
    mag = math.sqrt(dx * dx + dy * dy)
    mavi_hiz = min(hiz * 1.18 + 0.8, 14.0)
    mavi_hasar = min(int(hasar * 1.1 + 6), 55)
    return MaviDusman(x, y, dx / mag, dy / mag, _yon_bul(dx, dy),
                      hiz=mavi_hiz, hasar=mavi_hasar)


def dusman_olustur(oyun_en, oyun_boy, hiz=4, hasar=15, round_no=1):
    """
    Rastgele kenar + konum + açıdan düşman oluşturur.
    yatay/dikey ağırlıklı — çapraz daha seyrek.
    """
    if random.random() < _mavi_olasilik(round_no):
        return mavi_dusman_olustur(oyun_en, oyun_boy, hiz=hiz, hasar=hasar)

    sb  = SPRITE_BOYUT
    tip = random.choice(["yatay", "yatay", "dikey", "dikey", "capraz"])

    if tip == "yatay":
        y = random.randint(sb, oyun_boy - sb * 2)
        if random.random() < 0.5:
            return Dusman(oyun_en, y, -1, 0, "sol",   hiz=hiz, hasar=hasar)
        else:
            return Dusman(-sb,     y,  1, 0, "sag",   hiz=hiz, hasar=hasar)

    elif tip == "dikey":
        x = random.randint(sb, oyun_en - sb * 2)
        if random.random() < 0.5:
            return Dusman(x, -sb,      0,  1, "asagi",  hiz=hiz, hasar=hasar)
        else:
            return Dusman(x, oyun_boy, 0, -1, "yukari", hiz=hiz, hasar=hasar)

    else:
        # Çapraz — rastgele kenar noktası, 30-60° arası açı
        aci   = math.radians(random.uniform(30, 60))
        kenar = random.choice(["ust", "alt", "sol_k", "sag_k"])

        if kenar == "ust":
            x, y  = random.randint(0, oyun_en - sb), -sb
            dx    = math.cos(aci) * random.choice([-1, 1])
            dy    = math.sin(aci)
            yon   = "sag" if dx > 0 else "sol"
        elif kenar == "alt":
            x, y  = random.randint(0, oyun_en - sb), oyun_boy
            dx    = math.cos(aci) * random.choice([-1, 1])
            dy    = -math.sin(aci)
            yon   = "sag" if dx > 0 else "sol"
        elif kenar == "sol_k":
            x, y  = -sb, random.randint(0, oyun_boy - sb)
            dx    = math.sin(aci)
            dy    = math.cos(aci) * random.choice([-1, 1])
            yon   = "sag"
        else:
            x, y  = oyun_en, random.randint(0, oyun_boy - sb)
            dx    = -math.sin(aci)
            dy    = math.cos(aci) * random.choice([-1, 1])
            yon   = "sol"

        mag = math.sqrt(dx * dx + dy * dy)
        return Dusman(x, y, dx / mag, dy / mag, yon, hiz=hiz, hasar=hasar)
