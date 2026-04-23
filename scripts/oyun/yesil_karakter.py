import pygame
import os
import random
import math

KARE_EN      = 32
KARE_BOY     = 32
OLCEK        = 6
SPRITE_BOYUT = KARE_EN * OLCEK   # 192 px
MINI_OLCEK   = 2
MINI_BOYUT   = KARE_EN * MINI_OLCEK   # 64 px

KALP_KARE_EN      = 16
KALP_KARE_BOY     = 16
KALP_KARE_SAYISI  = 5
KALP_BOYUT        = 28

_SHEET_YOL = os.path.join(
    os.path.dirname(__file__),
    "..", "..",
    "karakterler", "YesilKarakter",
    "prototype_character_green.png"
)
_KALP_YOL = os.path.join(os.path.dirname(__file__), "..", "..", "heart", "heart2.png")

_sheet = None
_anim  = {}
_mini_anim = {}
_kalp_kareler = []


def _kare_kes(sheet, satir, sutun, boyut=SPRITE_BOYUT, flip=False):
    kare = pygame.Surface((KARE_EN, KARE_BOY), pygame.SRCALPHA)
    kare.blit(sheet, (0, 0), (sutun * KARE_EN, satir * KARE_BOY, KARE_EN, KARE_BOY))
    if flip:
        kare = pygame.transform.flip(kare, True, False)
    return pygame.transform.scale(kare, (boyut, boyut))


def _animasyonlari_yukle(sheet, boyut):
    return {
        "asagi":  [_kare_kes(sheet, 3, s, boyut)            for s in range(4)],
        "sag":    [_kare_kes(sheet, 4, s, boyut)            for s in range(4)],
        "sol":    [_kare_kes(sheet, 4, s, boyut, flip=True) for s in range(4)],
        "yukari": [_kare_kes(sheet, 5, s, boyut)            for s in range(4)],
    }


def _hazirla():
    global _sheet, _anim, _mini_anim
    if _sheet is not None:
        return

    _sheet = pygame.image.load(_SHEET_YOL).convert_alpha()
    _anim = _animasyonlari_yukle(_sheet, SPRITE_BOYUT)
    _mini_anim = _animasyonlari_yukle(_sheet, MINI_BOYUT)


def _kalpleri_hazirla():
    if _kalp_kareler:
        return
    sheet = pygame.image.load(_KALP_YOL).convert_alpha()
    for i in range(KALP_KARE_SAYISI):
        kare = pygame.Surface((KALP_KARE_EN, KALP_KARE_BOY), pygame.SRCALPHA)
        kare.blit(sheet, (0, 0), (i * KALP_KARE_EN, 0, KALP_KARE_EN, KALP_KARE_BOY))
        _kalp_kareler.append(pygame.transform.scale(kare, (KALP_BOYUT, KALP_BOYUT)))


class EstetikKalp:
    SURE = 105
    GECIS = 8

    def __init__(self, x, y):
        _kalpleri_hazirla()
        self.x = float(x)
        self.y = float(y)
        self.dx = random.uniform(-0.45, 0.45)
        self.dy = random.uniform(0.25, 0.85)
        self.yas = 0
        self.frame = random.randrange(KALP_KARE_SAYISI)
        self._sayac = 0

    def guncelle(self):
        self.x += self.dx
        self.y += self.dy
        self.yas += 1
        self._sayac += 1
        if self._sayac >= self.GECIS:
            self._sayac = 0
            self.frame = (self.frame + 1) % KALP_KARE_SAYISI

    def ciz(self, yuzey):
        alpha = int(210 * max(0.0, 1.0 - self.yas / self.SURE))
        if alpha <= 0:
            return
        kalp = _kalp_kareler[self.frame].copy()
        kalp.set_alpha(alpha)
        yuzey.blit(kalp, (int(self.x), int(self.y)))

    @property
    def bitti(self):
        return self.yas >= self.SURE


class YesilKarakter:
    HIZ         = 4.6
    KARE_GECIS  = 4
    KENAR_BOS   = 24
    HEDEF_SURE  = 90
    KACMA_MESAFE = 270

    def __init__(self, oyun_en, oyun_boy):
        _hazirla()
        _kalpleri_hazirla()
        self.oyun_en  = oyun_en
        self.oyun_boy = oyun_boy
        self.x = float(random.randint(80, oyun_en - SPRITE_BOYUT - 80))
        self.y = float(random.randint(80, oyun_boy - SPRITE_BOYUT - 80))
        self.hedef_x = self.x
        self.hedef_y = self.y
        self.yon = "asagi"
        self.frame = 0
        self._sayac = 0
        self._yas = 0
        self._kalp_sayac = 0
        self.kalp_izi = []
        self._hedef_sayac = 0
        self._hedef_sec()

    def _hedef_sec(self):
        self.hedef_x = float(random.randint(
            self.KENAR_BOS,
            self.oyun_en - SPRITE_BOYUT - self.KENAR_BOS
        ))
        self.hedef_y = float(random.randint(
            70,
            self.oyun_boy - SPRITE_BOYUT - self.KENAR_BOS
        ))
        self._hedef_sayac = random.randint(self.HEDEF_SURE // 2, self.HEDEF_SURE)

    def _hedefe_sinirla(self):
        self.hedef_x = max(
            self.KENAR_BOS,
            min(self.oyun_en - SPRITE_BOYUT - self.KENAR_BOS, self.hedef_x)
        )
        self.hedef_y = max(
            70,
            min(self.oyun_boy - SPRITE_BOYUT - self.KENAR_BOS, self.hedef_y)
        )

    def _oyuncudan_kac(self, oyuncu_x, oyuncu_y):
        merkez_x = self.x + SPRITE_BOYUT / 2
        merkez_y = self.y + SPRITE_BOYUT / 2
        dx = merkez_x - oyuncu_x
        dy = merkez_y - oyuncu_y
        mesafe = math.sqrt(dx * dx + dy * dy)
        if mesafe <= 0 or mesafe > self.KACMA_MESAFE:
            return False

        dx /= mesafe
        dy /= mesafe
        kacis_gucu = self.KACMA_MESAFE - mesafe + 120
        self.hedef_x = self.x + dx * kacis_gucu + random.uniform(-55, 55)
        self.hedef_y = self.y + dy * kacis_gucu + random.uniform(-55, 55)
        self._hedefe_sinirla()
        self._hedef_sayac = random.randint(24, 46)
        return True

    def guncelle(self, oyuncu_x=None, oyuncu_y=None):
        self._yas += 1
        self._hedef_sayac -= 1
        self._kalp_sayac -= 1

        if oyuncu_x is not None and oyuncu_y is not None:
            if self._oyuncudan_kac(oyuncu_x, oyuncu_y):
                self._hedef_sayac = min(self._hedef_sayac, 34)

        dx = self.hedef_x - self.x
        dy = self.hedef_y - self.y
        mesafe = math.sqrt(dx * dx + dy * dy)

        if mesafe < 12 or self._hedef_sayac <= 0:
            self._hedef_sec()
            dx = self.hedef_x - self.x
            dy = self.hedef_y - self.y
            mesafe = math.sqrt(dx * dx + dy * dy)

        if mesafe > 0:
            self.x += dx / mesafe * self.HIZ
            self.y += dy / mesafe * self.HIZ
            if abs(dx) >= abs(dy):
                self.yon = "sag" if dx > 0 else "sol"
            else:
                self.yon = "asagi" if dy > 0 else "yukari"

        if self._kalp_sayac <= 0:
            self.kalp_izi.append(EstetikKalp(
                self.x + SPRITE_BOYUT * 0.45 + random.uniform(-12, 12),
                self.y + SPRITE_BOYUT * 0.70 + random.uniform(-8, 12)
            ))
            self._kalp_sayac = 9

        for kalp in self.kalp_izi:
            kalp.guncelle()
        self.kalp_izi[:] = [kalp for kalp in self.kalp_izi if not kalp.bitti]

        self._sayac += 1
        if self._sayac >= self.KARE_GECIS:
            self._sayac = 0
            self.frame = (self.frame + 1) % 4

    def ciz(self, yuzey):
        for kalp in self.kalp_izi:
            kalp.ciz(yuzey)
        kare = _anim[self.yon][self.frame]
        aci = math.sin(self._yas * 0.18) * 8
        donmus = pygame.transform.rotate(kare, aci)
        merkez = (int(self.x) + SPRITE_BOYUT // 2, int(self.y) + SPRITE_BOYUT // 2)
        rect = donmus.get_rect(center=merkez)
        yuzey.blit(donmus, rect)


class YesilCameo:
    HIZ = 5.8
    KARE_GECIS = 5

    def __init__(self, oyun_en, oyun_boy):
        _hazirla()
        self.oyun_en = oyun_en
        self.oyun_boy = oyun_boy
        self.y = float(random.randint(95, oyun_boy - MINI_BOYUT - 70))
        self.dx = random.choice([-1, 1])
        self.x = float(-MINI_BOYUT - 20 if self.dx > 0 else oyun_en + 20)
        self.yon = "sag" if self.dx > 0 else "sol"
        self.frame = 0
        self._sayac = 0
        self._yas = 0

    def guncelle(self):
        self.x += self.dx * self.HIZ
        self._yas += 1
        self._sayac += 1
        if self._sayac >= self.KARE_GECIS:
            self._sayac = 0
            self.frame = (self.frame + 1) % 4

    def ciz(self, yuzey):
        kare = _mini_anim[self.yon][self.frame]
        aci = math.sin(self._yas * 0.35) * 11
        donmus = pygame.transform.rotate(kare, aci)
        merkez = (int(self.x) + MINI_BOYUT // 2, int(self.y) + MINI_BOYUT // 2)
        rect = donmus.get_rect(center=merkez)
        yuzey.blit(donmus, rect)

    @property
    def bitti(self):
        return self.x < -MINI_BOYUT * 2 or self.x > self.oyun_en + MINI_BOYUT * 2
