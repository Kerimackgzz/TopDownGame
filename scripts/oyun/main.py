import pygame
import sys
import random
import os

from oyuncu      import Oyuncu
from dusman      import dusman_olustur
from collectible import kalpleri_olustur
from yesil_karakter import YesilKarakter, YesilCameo
import bitmap_font as bf

pygame.init()

OYUN_EN   = 800
OYUN_BOY  = 600
KARE_HIZI = 60
REKOR_BASLANGIC = 50
YESIL_SURE = KARE_HIZI * 30
YESIL_CAN  = 20
ASTHAR_TEST_MODU = False
ASTHAR_PANEL_SURE = 120
_REKOR_YOL = os.path.join(os.path.dirname(__file__), "rekor.txt")

oyun_yuzeyi = pygame.Surface((OYUN_EN, OYUN_BOY))
TAM_EKRAN   = False

def rekor_yukle():
    try:
        with open(_REKOR_YOL, "r", encoding="utf-8") as dosya:
            return max(REKOR_BASLANGIC, int(dosya.read().strip()))
    except (OSError, ValueError):
        return REKOR_BASLANGIC

def rekor_kaydet(deger):
    try:
        with open(_REKOR_YOL, "w", encoding="utf-8") as dosya:
            dosya.write(str(deger))
    except OSError:
        pass

def ekran_ayarla(tam_ekran):
    global ekran
    ekran = pygame.display.set_mode(
        (0, 0) if tam_ekran else (OYUN_EN, OYUN_BOY),
        pygame.FULLSCREEN if tam_ekran else 0
    )

ekran_ayarla(TAM_EKRAN)
pygame.display.set_caption("Topdown Oyun")
saat = pygame.time.Clock()

_olcek_cache = {}

def ekrana_aktar():
    w, h = ekran.get_size()
    s    = min(w / OYUN_EN, h / OYUN_BOY)
    tw, th = int(OYUN_EN * s), int(OYUN_BOY * s)
    ekran.fill((0, 0, 0))
    if (tw, th) not in _olcek_cache:
        _olcek_cache.clear()
        _olcek_cache[(tw, th)] = pygame.Surface((tw, th))
    hedef = _olcek_cache[(tw, th)]
    pygame.transform.scale(oyun_yuzeyi, (tw, th), hedef)
    ekran.blit(hedef, ((w - tw) // 2, (h - th) // 2))

# ─── PANEL ───────────────────────────────────────
_PANEL_YOL   = os.path.join(os.path.dirname(__file__), "..", "..", "UI", "panels_2.png")
_PANEL_BOYUT = 440
_PANEL_IC_BOS = 48
_panel       = None

def _panel_yukle():
    global _panel
    try:
        raw    = pygame.image.load(_PANEL_YOL).convert()
        kaynak = pygame.Surface((120, 120))
        kaynak.blit(raw, (0, 0), (0, 0, 120, 120))
        _panel = pygame.transform.scale(kaynak, (_PANEL_BOYUT, _PANEL_BOYUT))
        _panel.set_colorkey((0, 0, 0))
    except Exception:
        _panel = pygame.Surface((_PANEL_BOYUT, _PANEL_BOYUT), pygame.SRCALPHA)

def panel_konum():
    return ((OYUN_EN - _PANEL_BOYUT) // 2,
            (OYUN_BOY - _PANEL_BOYUT) // 2)

def panel_ciz():
    oyun_yuzeyi.blit(_panel, panel_konum())

def panel_yazi(metin, y, renk=(255, 255, 255), olcek=2):
    max_en = _PANEL_BOYUT - _PANEL_IC_BOS * 2
    while olcek > 1 and bf.genislik(metin, olcek=olcek) > max_en:
        olcek -= 1
    x = (OYUN_EN - bf.genislik(metin, olcek=olcek)) // 2
    bf.ciz(oyun_yuzeyi, metin, x, y, renk, olcek=olcek)

# ─── SES ─────────────────────────────────────────
SFX_YOL  = os.path.join(os.path.dirname(__file__), "..", "..", "sfx")
SES_DUZEYLERI = {
    "kalp": 0.12,
    "dash": 0.12,
    "mavi_carpma": 0.18,
    "tema": 0.22,
    "agartha": 0.28,
}
kalp_ses = pygame.mixer.Sound(os.path.join(SFX_YOL, "kalpToplamaSFX.mp3"))
dash_ses = pygame.mixer.Sound(os.path.join(SFX_YOL, "kirmiziKarakterDashSFX.mp3"))
mavi_carpma_ses = pygame.mixer.Sound(os.path.join(SFX_YOL, "maviCarpma.mp3"))
AGARTHA_YOL = os.path.join(SFX_YOL, "agartha.mp3")
kalp_ses.set_volume(SES_DUZEYLERI["kalp"])
dash_ses.set_volume(SES_DUZEYLERI["dash"])
mavi_carpma_ses.set_volume(SES_DUZEYLERI["mavi_carpma"])

_TEMALAR = [
    os.path.join(SFX_YOL, "temaSarki1.mp3"),
    os.path.join(SFX_YOL, "temaSarki2.mp3"),
    os.path.join(SFX_YOL, "temaSarki3.mp3"),
]
_aktif_tema = -1

def muzik_baslat():
    global _aktif_tema
    secenekler = [i for i in range(len(_TEMALAR)) if i != _aktif_tema]
    _aktif_tema = random.choice(secenekler)
    pygame.mixer.music.load(_TEMALAR[_aktif_tema])
    pygame.mixer.music.set_volume(SES_DUZEYLERI["tema"])
    pygame.mixer.music.play(-1)

muzik_baslat()

# ─── YUZEN +1 ────────────────────────────────────
_BG      = (210, 210, 210)
_plus_sf = None

def _plus_surf():
    global _plus_sf
    if _plus_sf is None:
        w = max(bf.genislik("+1", olcek=2), 4)
        _plus_sf = pygame.Surface((w, 30))
        _plus_sf.fill(_BG)
        bf.ciz(_plus_sf, "+1", 0, 2, (20, 20, 20), olcek=2)
        _plus_sf.set_colorkey(_BG)
    return _plus_sf

class YuzenMesaj:
    SURE = 55
    def __init__(self, x, y):
        self.x = float(x); self.y = float(y); self.yas = 0
    def guncelle(self):
        t = self.yas / self.SURE
        self.y -= 1.6 * (1.0 - t * 0.8)
        self.yas += 1
    def ciz(self, yuzey):
        alpha = int(255 * max(0.0, 1.0 - (self.yas / self.SURE) * 1.5))
        if alpha <= 0:
            return
        s = _plus_surf().copy()
        s.set_colorkey(_BG)
        s.set_alpha(alpha)
        yuzey.blit(s, (int(self.x) - s.get_width() // 2, int(self.y)))
    @property
    def bitti(self):
        return self.yas >= self.SURE

yuzen_mesajlar = []

# ─── UI ──────────────────────────────────────────
def bar_ciz(x, y, en, boy, deger, maksimum, dolu_renk, bos_renk):
    K = 2
    pygame.draw.rect(oyun_yuzeyi, (0, 0, 0),  (x-K, y-K, en+K*2, boy+K*2))
    pygame.draw.rect(oyun_yuzeyi, bos_renk,    (x, y, en, boy))
    dolu = int(en * max(0, deger) / maksimum)
    if dolu > 0:
        pygame.draw.rect(oyun_yuzeyi, dolu_renk, (x, y, dolu, boy))

# ─── ROUND SISTEMI ───────────────────────────────
ROUND_NO     = 1
dusmanlar    = []
kalpler      = []
spawn_sayac  = 0
round_bitti  = False
gecis_sayac  = 0
GECIS_SURE   = 150
oyun_bitti   = False
olum_sayac   = 0
OLUM_SURE    = 180
toplam_kalp  = 0
max_rekor    = rekor_yukle()
yeni_rekor   = False
yesil_olay   = False
yesil_sayac  = 0
yesil_karakter = None
yesil_mesaj  = ""
yesil_siradaki = False
yesil_cameo = None
yesil_cameo_gorundu = False
yesil_cameo_sayac = 0
yesil_panel = False
yesil_panel_sayac = 0
_yesil_cooldown = 0
_tema_yeniden_baslasin = False
_round_hiz   = 4.0
_round_hasar = 15
_round_aralik= 65
_kalan_kalp  = 0

def _round_degerleri_hesapla():
    global _round_hiz, _round_hasar, _round_aralik
    _round_hiz    = min(4.0 + (ROUND_NO - 1) * 0.6, 12.0)
    _round_hasar  = min(15   + (ROUND_NO - 1) * 5,  40)
    _round_aralik = max(65   - (ROUND_NO - 1) * 7,  22)

def round_baslat():
    global dusmanlar, kalpler, spawn_sayac, round_bitti, gecis_sayac, _kalan_kalp
    global _yesil_cooldown, yesil_siradaki, yesil_cameo, yesil_cameo_gorundu
    global yesil_cameo_sayac
    _round_degerleri_hesapla()
    sayi        = 8 + ROUND_NO * 3 + random.randint(0, 4)
    dusmanlar   = []
    kalpler     = kalpleri_olustur(OYUN_EN, OYUN_BOY, sayi)
    _kalan_kalp = sayi
    spawn_sayac = 0
    round_bitti = False
    if _yesil_cooldown > 0:
        _yesil_cooldown -= 1
    yesil_siradaki = "oyuncu" in globals() and yesil_olay_olmali()
    yesil_cameo = None
    yesil_cameo_gorundu = not yesil_siradaki
    if yesil_siradaki:
        min_saniye = 1 if ASTHAR_TEST_MODU else 3
        max_saniye = 3 if ASTHAR_TEST_MODU else 8
        yesil_cameo_sayac = random.randint(KARE_HIZI * min_saniye, KARE_HIZI * max_saniye)
    else:
        yesil_cameo_sayac = 0

def yesil_olay_olmali():
    if _yesil_cooldown > 0:
        return False
    can_orani = oyuncu.can / oyuncu.MAX_CAN
    if ASTHAR_TEST_MODU:
        olasilik = 0.70
        if can_orani < 0.50:
            olasilik += 0.20
        if can_orani < 0.25:
            olasilik += 0.05
        return random.random() < min(olasilik, 0.95)

    olasilik = 0.035
    if can_orani < 0.50:
        olasilik += 0.10
    if can_orani < 0.25:
        olasilik += 0.10
    return random.random() < min(olasilik, 0.25)

def yesil_panel_baslat():
    global yesil_panel, yesil_panel_sayac, yesil_mesaj, dusmanlar, kalpler, _kalan_kalp
    yesil_panel = True
    yesil_panel_sayac = ASTHAR_PANEL_SURE
    yesil_mesaj = "ASTHAR SHERAN"
    dusmanlar = []
    kalpler = []
    _kalan_kalp = 0

def yesil_olay_baslat():
    global yesil_olay, yesil_sayac, yesil_karakter, yesil_mesaj, yesil_siradaki
    global yesil_panel, yesil_panel_sayac, yesil_cameo, yesil_cameo_gorundu
    global dusmanlar, kalpler, _kalan_kalp
    yesil_olay = True
    yesil_sayac = YESIL_SURE
    yesil_karakter = YesilKarakter(OYUN_EN, OYUN_BOY)
    yesil_mesaj = ""
    yesil_siradaki = False
    yesil_panel = False
    yesil_panel_sayac = 0
    yesil_cameo = None
    yesil_cameo_gorundu = True
    dusmanlar = []
    kalpler = []
    _kalan_kalp = 0
    pygame.mixer.music.stop()
    pygame.mixer.music.load(AGARTHA_YOL)
    pygame.mixer.music.set_volume(SES_DUZEYLERI["agartha"])
    pygame.mixer.music.play(0, 16.0)

def yesil_olay_bitir():
    global yesil_olay, yesil_karakter, round_bitti, gecis_sayac, yesil_mesaj
    global _yesil_cooldown, _tema_yeniden_baslasin
    yesil_olay = False
    yesil_karakter = None
    oyuncu.can = min(oyuncu.MAX_CAN, oyuncu.can + YESIL_CAN)
    yesil_mesaj = f"ASTHAR SHERAN SANA {YESIL_CAN} CAN VERDI"
    round_bitti = True
    gecis_sayac = GECIS_SURE + 90
    _yesil_cooldown = 2 if ASTHAR_TEST_MODU else 5
    _tema_yeniden_baslasin = True
    pygame.mixer.music.fadeout(500)

def rekoru_guncelle():
    global max_rekor, yeni_rekor
    if toplam_kalp > max_rekor:
        max_rekor = toplam_kalp
        yeni_rekor = True
        rekor_kaydet(max_rekor)

def oyunu_sifirla():
    global ROUND_NO, toplam_kalp, oyun_bitti, olum_sayac, yeni_rekor, oyuncu
    global yesil_olay, yesil_sayac, yesil_karakter, yesil_mesaj, _yesil_cooldown
    global _tema_yeniden_baslasin, yesil_siradaki, yesil_cameo, yesil_cameo_gorundu
    global yesil_cameo_sayac, yesil_panel, yesil_panel_sayac
    ROUND_NO = 1
    toplam_kalp = 0
    oyun_bitti = False
    olum_sayac = 0
    yeni_rekor = False
    yesil_olay = False
    yesil_sayac = 0
    yesil_karakter = None
    yesil_mesaj = ""
    yesil_siradaki = False
    yesil_cameo = None
    yesil_cameo_gorundu = False
    yesil_cameo_sayac = 0
    yesil_panel = False
    yesil_panel_sayac = 0
    _yesil_cooldown = 0
    _tema_yeniden_baslasin = False
    oyuncu = Oyuncu(OYUN_EN, OYUN_BOY, KARE_HIZI)
    yuzen_mesajlar.clear()
    round_baslat(); muzik_baslat()

oyuncu = Oyuncu(OYUN_EN, OYUN_BOY, KARE_HIZI)
round_baslat()
_panel_yukle()

# ─── GAME LOOP ───────────────────────────────────
while True:

    olaylar         = pygame.event.get()
    keydown_olaylar = [o for o in olaylar if o.type == pygame.KEYDOWN]

    for olay in olaylar:
        if olay.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if olay.type == pygame.KEYDOWN:
            if olay.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            if olay.key == pygame.K_F11:
                TAM_EKRAN = not TAM_EKRAN
                ekran_ayarla(TAM_EKRAN)
                _olcek_cache.clear()

    # Oyun bitti
    if oyun_bitti:
        olum_sayac -= 1
        if olum_sayac <= 0:
            oyunu_sifirla()
            continue
        oyun_yuzeyi.fill((15, 5, 5))
        bf.ciz_ortala(oyun_yuzeyi, "OYUN BITTI",
                      OYUN_BOY // 2 - 110, (220, 60, 60), olcek=4)
        if yeni_rekor:
            bf.ciz_ortala(oyun_yuzeyi, "YENI REKOR!",
                          OYUN_BOY // 2 - 45, (255, 220, 80), olcek=3)
        bf.ciz_ortala(oyun_yuzeyi, f"SENIN SKORUN: {toplam_kalp}",
                      OYUN_BOY // 2 + 5, (180, 180, 180), olcek=2)
        bf.ciz_ortala(oyun_yuzeyi, f"MAX REKOR: {max_rekor}",
                      OYUN_BOY // 2 + 35, (180, 180, 100), olcek=2)
        bf.ciz_ortala(oyun_yuzeyi, f"ROUND: {ROUND_NO}",
                      OYUN_BOY // 2 + 65, (160, 160, 160), olcek=2)
        bf.ciz_ortala(oyun_yuzeyi, "YENIDEN BASLIYOR...",
                      OYUN_BOY // 2 + 105, (120, 120, 120), olcek=2)
        ekrana_aktar(); pygame.display.flip(); saat.tick(KARE_HIZI)
        continue

    # Asthar gelmeden onceki panel
    if yesil_panel:
        yesil_panel_sayac -= 1
        if yesil_panel_sayac <= 0:
            yesil_olay_baslat()
            continue

        oyun_yuzeyi.fill((20, 20, 20))
        panel_ciz()
        panel_yazi(f"ROUND {ROUND_NO}",
                   OYUN_BOY // 2 - 105, (100, 220, 100), olcek=3)
        panel_yazi("TAMAMLANDI!",
                   OYUN_BOY // 2 - 55, (100, 220, 100), olcek=3)
        panel_yazi("ASTHAR SHERAN",
                   OYUN_BOY // 2 + 15, (140, 240, 150), olcek=3)
        panel_yazi("GELIYOR...",
                   OYUN_BOY // 2 + 75, (180, 180, 180), olcek=2)
        ekrana_aktar(); pygame.display.flip(); saat.tick(KARE_HIZI)
        continue

    # Yesil karakter sifa olayi
    if yesil_olay:
        yesil_sayac -= 1
        tuslar = pygame.key.get_pressed()
        oyuncu.guncelle(tuslar, keydown_olaylar)
        if oyuncu.dash_basladi:
            dash_ses.play()
        if yesil_karakter is not None:
            yesil_karakter.guncelle(oyuncu.x + 48, oyuncu.y + 48)

        if yesil_sayac <= 0:
            yesil_olay_bitir()
            continue

        oyun_yuzeyi.fill((32, 48, 36))
        oyuncu.ciz(oyun_yuzeyi)
        if yesil_karakter is not None:
            yesil_karakter.ciz(oyun_yuzeyi)

        bar_ciz(20, 20, 160, 18, oyuncu.can, oyuncu.MAX_CAN,
                (50, 200, 50), (160, 30, 30))
        bar_ciz(OYUN_EN - 180, 20, 160, 18, oyuncu.enerji, oyuncu.MAX_ENERJI,
                (255, 175, 0), (70, 45, 0))
        bf.ciz_ortala(oyun_yuzeyi, "ASTHAR SHERAN",
                      28, (140, 240, 150), olcek=2)
        ekrana_aktar(); pygame.display.flip(); saat.tick(KARE_HIZI)
        continue

    # Round bitti
    if round_bitti:
        gecis_sayac -= 1
        if gecis_sayac <= 0:
            ROUND_NO += 1; round_baslat()
            if _tema_yeniden_baslasin:
                _tema_yeniden_baslasin = False
                muzik_baslat()
            yesil_mesaj = ""
            continue
        oyun_yuzeyi.fill((20, 20, 20))
        panel_ciz()
        panel_yazi(f"ROUND {ROUND_NO}",
                   OYUN_BOY // 2 - 105, (100, 220, 100), olcek=3)
        panel_yazi("TAMAMLANDI!",
                   OYUN_BOY // 2 - 55, (100, 220, 100), olcek=3)
        if yesil_mesaj:
            panel_yazi("ASTHAR SHERAN",
                       OYUN_BOY // 2 + 8, (140, 240, 150), olcek=2)
            panel_yazi(f"SANA {YESIL_CAN} CAN VERDI",
                       OYUN_BOY // 2 + 38, (140, 240, 150), olcek=2)
            panel_yazi(f"ROUND {ROUND_NO + 1}",
                       OYUN_BOY // 2 + 92, (180, 180, 180), olcek=2)
            panel_yazi("BASLIYOR...",
                       OYUN_BOY // 2 + 122, (180, 180, 180), olcek=2)
        else:
            panel_yazi(f"ROUND {ROUND_NO + 1}",
                       OYUN_BOY // 2 + 35, (180, 180, 180), olcek=2)
            panel_yazi("BASLIYOR...",
                       OYUN_BOY // 2 + 68, (180, 180, 180), olcek=2)
        ekrana_aktar(); pygame.display.flip(); saat.tick(KARE_HIZI)
        continue

    # Oyuncu
    tuslar = pygame.key.get_pressed()
    oyuncu.guncelle(tuslar, keydown_olaylar)
    if oyuncu.dash_basladi:
        dash_ses.play()

    # Spawn
    spawn_sayac -= 1
    if spawn_sayac <= 0:
        dusmanlar.append(dusman_olustur(OYUN_EN, OYUN_BOY,
                                        hiz=_round_hiz, hasar=_round_hasar,
                                        round_no=ROUND_NO))
        spawn_sayac = _round_aralik

    for d in dusmanlar:
        d.guncelle(OYUN_EN, OYUN_BOY)
    dusmanlar = [d for d in dusmanlar if d.canli]

    for k in kalpler:
        k.guncelle()

    if yesil_siradaki and not yesil_cameo_gorundu:
        yesil_cameo_sayac -= 1
        if yesil_cameo_sayac <= 0:
            yesil_cameo = YesilCameo(OYUN_EN, OYUN_BOY)
            yesil_cameo_gorundu = True

    if yesil_cameo is not None:
        yesil_cameo.guncelle()
        if yesil_cameo.bitti:
            yesil_cameo = None

    # Carpisma
    oyuncu_hb = oyuncu.hitbox()
    for d in dusmanlar[:]:
        if d.hitbox().colliderect(oyuncu_hb):
            if oyuncu.hasar_al(d.hasar):
                if getattr(d, "carpma_sesi", "") == "mavi":
                    mavi_carpma_ses.play()
                dusmanlar.remove(d)

    for k in kalpler:
        if not k.toplandi and k.hitbox().colliderect(oyuncu_hb):
            k.toplandi = True; _kalan_kalp -= 1; toplam_kalp += 1
            rekoru_guncelle()
            kalp_ses.play()
            yuzen_mesajlar.append(YuzenMesaj(oyuncu.x + 48, oyuncu.y - 10))

    if oyuncu.oldu and not oyun_bitti:
        oyun_bitti = True; olum_sayac = OLUM_SURE
        pygame.mixer.music.fadeout(800)

    if _kalan_kalp == 0 and not round_bitti and not yesil_olay and not yesil_panel:
        if yesil_siradaki:
            yesil_panel_baslat()
        else:
            round_bitti = True; gecis_sayac = GECIS_SURE

    # Ciz
    oyun_yuzeyi.fill((40, 40, 40))
    for k in kalpler: k.ciz(oyun_yuzeyi)
    for d in dusmanlar: d.ciz(oyun_yuzeyi)
    if yesil_cameo is not None:
        yesil_cameo.ciz(oyun_yuzeyi)
    oyuncu.ciz(oyun_yuzeyi)

    bar_ciz(20, 20, 160, 18, oyuncu.can, oyuncu.MAX_CAN,
            (50, 200, 50), (160, 30, 30))
    bar_ciz(OYUN_EN - 180, 20, 160, 18, oyuncu.enerji, oyuncu.MAX_ENERJI,
            (255, 175, 0), (70, 45, 0))

    bf.ciz_ortala(oyun_yuzeyi, f"ROUND {ROUND_NO}",
                  8, (220, 220, 220), olcek=2)
    bf.ciz_ortala(oyun_yuzeyi, f"KALP: {_kalan_kalp}-{len(kalpler)}",
                  34, (220, 100, 100), olcek=2)

    t_metin = f"TOPLAM: {toplam_kalp}"
    bf.ciz(oyun_yuzeyi, t_metin,
           OYUN_EN - bf.genislik(t_metin, olcek=2) - 16, OYUN_BOY - 32,
           (180, 180, 100), olcek=2)

    r_metin = f"MAX REKOR: {max_rekor}"
    bf.ciz(oyun_yuzeyi, r_metin, 16, OYUN_BOY - 32,
           (180, 180, 100), olcek=2)

    for m in yuzen_mesajlar:
        m.guncelle(); m.ciz(oyun_yuzeyi)
    yuzen_mesajlar[:] = [m for m in yuzen_mesajlar if not m.bitti]

    ekrana_aktar()
    pygame.display.flip()
    saat.tick(KARE_HIZI)
