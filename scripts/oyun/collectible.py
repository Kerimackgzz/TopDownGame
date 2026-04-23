import pygame
import os
import random

KARE_EN      = 16
KARE_BOY     = 16
OLCEK        = 3
SPRITE_BOYUT = KARE_EN * OLCEK   # 48 px
KARE_SAYISI  = 5

KENAR   = 60   # ekran kenarından minimum uzaklık
UST_BOS = 60   # UI barı için üstten boşluk

ISIK_ARALIK_MIN = 180   # 3 sn — ışınlanma arası minimum
ISIK_ARALIK_MAX = 420   # 7 sn — ışınlanma arası maksimum

_SHEET_YOL = os.path.join(
    os.path.dirname(__file__), "..", "..", "heart", "heart2.png"
)
_kareler = []

def _hazirla():
    global _kareler
    if _kareler:
        return
    sheet = pygame.image.load(_SHEET_YOL).convert_alpha()
    for i in range(KARE_SAYISI):
        kare = pygame.Surface((KARE_EN, KARE_BOY), pygame.SRCALPHA)
        kare.blit(sheet, (0, 0), (i * KARE_EN, 0, KARE_EN, KARE_BOY))
        _kareler.append(pygame.transform.scale(kare, (SPRITE_BOYUT, SPRITE_BOYUT)))


class Kalp:
    GECIS      = 10   # animasyon hızı
    FLASH_SURE = 14   # ışınlanma öncesi yanıp sönme süresi (frame)

    def __init__(self, x, y, oyun_en, oyun_boy):
        _hazirla()
        self.x         = float(x)
        self.y         = float(y)
        self._oyun_en  = oyun_en
        self._oyun_boy = oyun_boy
        self.frame     = 0
        self._sayac    = 0
        self.toplandi  = False
        # Her kalp farklı zamanda ışınlanır
        self._isik_sayac  = random.randint(ISIK_ARALIK_MIN, ISIK_ARALIK_MAX)
        self._flash_sayac = 0   # 0 = normal, >0 = teleport öncesi flash

    def guncelle(self):
        if self.toplandi:
            return

        # Nabız animasyonu
        self._sayac += 1
        if self._sayac >= self.GECIS:
            self._sayac = 0
            self.frame  = (self.frame + 1) % KARE_SAYISI

        # Işınlanma sayacı
        if self._flash_sayac > 0:
            self._flash_sayac -= 1
            if self._flash_sayac == 0:
                # Işınlan: yeni rastgele konum
                sb = SPRITE_BOYUT
                self.x = float(random.randint(KENAR, self._oyun_en  - sb - KENAR))
                self.y = float(random.randint(UST_BOS, self._oyun_boy - sb - KENAR))
                self._isik_sayac = random.randint(ISIK_ARALIK_MIN, ISIK_ARALIK_MAX)
        else:
            self._isik_sayac -= 1
            if self._isik_sayac <= 0:
                self._flash_sayac = self.FLASH_SURE   # flash başlat

    def ciz(self, yuzey):
        if self.toplandi:
            return
        # Flash sırasında her 2 framede bir görünmez — teleport sinyali
        if self._flash_sayac > 0 and (self._flash_sayac // 2) % 2 == 0:
            return
        yuzey.blit(_kareler[self.frame], (int(self.x), int(self.y)))

    def hitbox(self):
        # Sprite görselinden biraz küçük — fazla hassas olmadan gerçekçi toplama
        k = 10
        return pygame.Rect(int(self.x) + k, int(self.y) + k,
                           SPRITE_BOYUT - k * 2, SPRITE_BOYUT - k * 2)


def kalpleri_olustur(oyun_en, oyun_boy, sayi):
    _hazirla()
    sb = SPRITE_BOYUT
    return [
        Kalp(
            random.randint(KENAR, oyun_en  - sb - KENAR),
            random.randint(UST_BOS, oyun_boy - sb - KENAR),
            oyun_en, oyun_boy
        )
        for _ in range(sayi)
    ]
