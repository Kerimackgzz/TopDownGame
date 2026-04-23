import pygame
import os
import math

KARE_EN      = 32
KARE_BOY     = 32
OLCEK        = 3
SPRITE_BOYUT = KARE_EN * OLCEK   # 96 px

_SHEET_YOL = os.path.join(
    os.path.dirname(__file__), "..", "..",
    "karakterler", "KirmiziKarakter", "prototype_character_red.png"
)

def _kare_kes(sheet, satir, sutun, flip=False):
    kare = pygame.Surface((KARE_EN, KARE_BOY), pygame.SRCALPHA)
    kare.blit(sheet, (0, 0), (sutun * KARE_EN, satir * KARE_BOY, KARE_EN, KARE_BOY))
    if flip:
        kare = pygame.transform.flip(kare, True, False)
    return pygame.transform.scale(kare, (SPRITE_BOYUT, SPRITE_BOYUT))

def _animasyonlari_yukle(sheet):
    idle = {
        "asagi":  [_kare_kes(sheet, 0, s)            for s in range(2)],
        "sag":    [_kare_kes(sheet, 1, s)            for s in range(2)],
        "sol":    [_kare_kes(sheet, 1, s, flip=True) for s in range(2)],
        "yukari": [_kare_kes(sheet, 2, s)            for s in range(2)],
    }
    yurus = {
        "asagi":  [_kare_kes(sheet, 3, s)            for s in range(4)],
        "sag":    [_kare_kes(sheet, 4, s)            for s in range(4)],
        "sol":    [_kare_kes(sheet, 4, s, flip=True) for s in range(4)],
        "yukari": [_kare_kes(sheet, 5, s)            for s in range(4)],
    }
    return idle, yurus


class Oyuncu:
    HAREKET_HIZI = 3
    DASH_HIZI    = 13
    DASH_SURE    = 10     # kısa, hızlı bir atılış
    MAX_CAN      = 100
    MAX_ENERJI   = 100
    HASAR_KORUMA = 90
    YURUS_GECIS  = 8
    IDLE_GECIS   = 40

    YON_VEC = {
        "asagi":  ( 0,  1),
        "yukari": ( 0, -1),
        "sol":    (-1,  0),
        "sag":    ( 1,  0),
    }

    def __init__(self, oyun_en, oyun_boy, kare_hizi):
        self.oyun_en  = oyun_en
        self.oyun_boy = oyun_boy

        sheet = pygame.image.load(_SHEET_YOL).convert_alpha()
        self._idle, self._yurus = _animasyonlari_yukle(sheet)

        self.x   = float(oyun_en  // 2 - SPRITE_BOYUT // 2)
        self.y   = float(oyun_boy // 2 - SPRITE_BOYUT // 2)
        self.yon = "asagi"

        self.can    = float(self.MAX_CAN)
        self.enerji = float(self.MAX_ENERJI)
        self._enerji_dolum = self.MAX_ENERJI / (3 * kare_hizi)

        self._dash_kalan     = 0
        self._dash_dx        = 0.0   # dash yön vektörü (çapraz dahil)
        self._dash_dy        = 0.0
        self.dash_basladi    = False  # main.py ses için: 1 frame True olur
        self._hareket_oluyor = False

        self._yurus_frame = 0
        self._idle_frame  = 0
        self._yurus_sayac = 0
        self._idle_sayac  = 0
        self._hasar_sayac = 0
        self._mevcut_kare = self._idle["asagi"][0]

    def guncelle(self, tuslar, keydown_olaylar):
        self._dash_kontrol(keydown_olaylar, tuslar)
        self._hareket(tuslar)
        self._animasyon_guncelle()
        if self._hasar_sayac > 0:
            self._hasar_sayac -= 1

    def ciz(self, yuzey):
        if self._hasar_sayac == 0 or (self._hasar_sayac // 5) % 2 == 0:
            yuzey.blit(self._mevcut_kare, (int(self.x), int(self.y)))

    def hasar_al(self, miktar):
        if self._hasar_sayac > 0:
            return False
        self.can = max(0, self.can - miktar)
        self._hasar_sayac = self.HASAR_KORUMA
        return True

    def hitbox(self):
        k = 32
        return pygame.Rect(int(self.x) + k, int(self.y) + k,
                           SPRITE_BOYUT - k * 2, SPRITE_BOYUT - k * 2)

    @property
    def oldu(self):
        return self.can <= 0

    def _dash_kontrol(self, keydown_olaylar, tuslar):
        self.dash_basladi = False
        for ov in keydown_olaylar:
            if ov.key == pygame.K_SPACE:
                if self.enerji >= self.MAX_ENERJI and self._dash_kalan == 0:
                    # Basılı tuşlardan dash yönü hesapla (çapraz destekli)
                    dx, dy = 0.0, 0.0
                    if tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]: dx += 1
                    if tuslar[pygame.K_LEFT]  or tuslar[pygame.K_a]: dx -= 1
                    if tuslar[pygame.K_DOWN]  or tuslar[pygame.K_s]: dy += 1
                    if tuslar[pygame.K_UP]    or tuslar[pygame.K_w]: dy -= 1

                    if dx == 0 and dy == 0:
                        # Hiç tuş basılı değil → son baktığı yöne dash at
                        dx, dy = self.YON_VEC[self.yon]
                    else:
                        # Normalize: çaprazda hız 1.0 kalır
                        mag = math.sqrt(dx * dx + dy * dy)
                        dx, dy = dx / mag, dy / mag

                    self._dash_dx    = dx
                    self._dash_dy    = dy
                    self._dash_kalan = self.DASH_SURE
                    self.enerji      = 0.0
                    self.dash_basladi = True

    def _hareket(self, tuslar):
        if self._dash_kalan > 0:
            self.x += self._dash_dx * self.DASH_HIZI
            self.y += self._dash_dy * self.DASH_HIZI
            self._dash_kalan    -= 1
            self._hareket_oluyor = True
        else:
            self._hareket_oluyor = False
            if tuslar[pygame.K_DOWN]  or tuslar[pygame.K_s]:
                self.y += self.HAREKET_HIZI; self.yon = "asagi";  self._hareket_oluyor = True
            if tuslar[pygame.K_UP]    or tuslar[pygame.K_w]:
                self.y -= self.HAREKET_HIZI; self.yon = "yukari"; self._hareket_oluyor = True
            if tuslar[pygame.K_LEFT]  or tuslar[pygame.K_a]:
                self.x -= self.HAREKET_HIZI; self.yon = "sol";    self._hareket_oluyor = True
            if tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]:
                self.x += self.HAREKET_HIZI; self.yon = "sag";    self._hareket_oluyor = True
            if self.enerji < self.MAX_ENERJI:
                self.enerji = min(self.MAX_ENERJI, self.enerji + self._enerji_dolum)

        self.x = max(0, min(self.oyun_en  - SPRITE_BOYUT, self.x))
        self.y = max(0, min(self.oyun_boy - SPRITE_BOYUT, self.y))

    def _animasyon_guncelle(self):
        if self._hareket_oluyor:
            self._idle_frame = 0; self._idle_sayac = 0
            self._yurus_sayac += 1
            if self._yurus_sayac >= self.YURUS_GECIS:
                self._yurus_sayac = 0
                self._yurus_frame = (self._yurus_frame + 1) % 4
            self._mevcut_kare = self._yurus[self.yon][self._yurus_frame]
        else:
            self._yurus_frame = 0; self._yurus_sayac = 0
            self._idle_sayac += 1
            if self._idle_sayac >= self.IDLE_GECIS:
                self._idle_sayac = 0
                self._idle_frame = (self._idle_frame + 1) % 2
            self._mevcut_kare = self._idle[self.yon][self._idle_frame]
