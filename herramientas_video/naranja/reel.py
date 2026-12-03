"""1.50 el kilo: reel narrado (voz El Faraón) sobre la naranja de Veracruz. Casi todo son gráficas animadas
(sin créditos de IA nuevos), más la huerta generada y escenas que ya existían.
Uso: python3 reel.py <trabajo: voz_palabras.json> <fuentes> <raíz repo> <scratch caravana> [tiempos de vista previa]"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
J, FD, R, CAR = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
OFF = 0.3
END = 124.5
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (236, 92, 72); DARK = (34, 20, 10)
ORANGE = (247, 140, 30); GREEN = (150, 205, 120); BG = (22, 14, 8)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def pop(u):   # pequeño rebote
    u = min(1, max(0, u)); return 1 + 0.12 * math.sin(u * math.pi) if u < 1 else 1
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
ANT = lambda s: F("Anton-Regular.ttf", s)
HOOK = ANT(94); HOOK2 = F("LilitaOne-Regular.ttf", 66); MID = ANT(64)
LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400); CAP = F("LilitaOne-Regular.ttf", 70); STK = ANT(62)
SERIF = F("PlayfairDisplay.ttf", 64, 600); Q = F("Oswald.ttf", 50, 500); SMALL = F("Oswald.ttf", 38, 500)

def load(path, extra=1.12):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB"); sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
IMG = {"huerta": load(f"{R}/herramientas_video/naranja/n01_huerta_amanecer.png"),
       "huerta_b": load(f"{R}/herramientas_video/naranja/n01_huerta_amanecer.png", 1.7),
       "huerta_c": load(f"{R}/herramientas_video/naranja/n01_huerta_amanecer.png", 1.45),
       "cansado": load(f"{CAR}/p10_campesino_cansado.png")}
def blurred(k, dark=0.62): return Image.blend(IMG[k].filter(ImageFilter.GaussianBlur(22)), Image.new("RGB", IMG[k].size, (14, 8, 4)), dark)
BL = {k: blurred(k) for k in ("huerta",)}
def kb(img, u, z1=1.08, px=0, py=0):
    z = 1 + (z1 - 1) * ease(u); vw, vh = img.width / 1.12 / z, img.height / 1.12 / z
    cx = img.width / 2 + px * (img.width - vw) / 2 * (ease(u) - 0.5) * 0.9; cy = img.height / 2 + py * (img.height - vh) / 2 * (ease(u) - 0.5) * 0.9
    return img.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.5 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2), 0.4, 1)
SH = (VIG * (1 - (np.clip((yy - 1250) / 520, 0, 1) * 0.6 + np.clip((420 - yy) / 420, 0, 1) * 0.4)))[..., None]
WARM = np.array([1.05, 1.0, 0.94], np.float32); rng = np.random.default_rng(11)
GRAIN = [rng.normal(0, 6, (H, W, 1)).astype(np.float32) for _ in range(6)]
def grade(im, n, shade=True):
    a = np.asarray(im, np.float32) * WARM * (SH if shade else VIG[..., None]) + GRAIN[n % 6]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")

# --- dibujos: naranja y vasos de jugo ---
def make_orange(d=220):
    s = 4; D = d * s; im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    y, x = np.mgrid[0:D, 0:D].astype(np.float32); r = D * 0.44; cx, cy = D / 2, D * 0.54
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2); hl = np.sqrt((x - cx + r * 0.35) ** 2 + (y - cy + r * 0.4) ** 2)
    base = np.array(ORANGE, np.float32); shade = np.clip(1.15 - dist / r * 0.45, 0.55, 1.2)[..., None]
    col = base * shade + np.clip(1 - hl / (r * 0.55), 0, 1)[..., None] * 90
    tex = (np.sin(x / 9) * np.sin(y / 9))[..., None] * 6
    a = np.clip((r - dist) * 1.5, 0, 255)
    arr = np.dstack([np.clip(col + tex, 0, 255), a]).astype(np.uint8); im = Image.fromarray(arr, "RGBA")
    dr = ImageDraw.Draw(im); lx, ly = cx + r * 0.05, cy - r * 0.98
    dr.ellipse([lx - D * 0.025, ly - D * 0.02, lx + D * 0.025, ly + D * 0.03], fill=(90, 60, 20, 255))
    dr.polygon([(lx, ly), (lx + D * 0.22, ly - D * 0.12), (lx + D * 0.08, ly + D * 0.02)], fill=(70, 150, 60, 255))
    return im.resize((d, d), Image.LANCZOS)
OR = {d: make_orange(d) for d in (60, 90, 130, 260)}
def glass(fill_cols, w=200, h=320):
    s = 3; im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    poly = [(10 * s, 10 * s), ((w - 10) * s, 10 * s), ((w - 28) * s, (h - 10) * s), (28 * s, (h - 10) * s)]
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    liq = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(liq); top = 60 * s; n = len(fill_cols)
    for i, c in enumerate(fill_cols):
        y0 = top + (h * s - top) * i / n; y1 = top + (h * s - top) * (i + 1) / n
        dl.rectangle([0, y0, w * s, y1], fill=c + (240,))
    liq = liq.filter(ImageFilter.GaussianBlur(14 * s / 3)); im.paste(liq, (0, 0), Image.composite(liq, Image.new("RGBA", im.size), m).getchannel("A"))
    d.line(poly + [poly[0]], fill=(255, 255, 255, 200), width=5 * s)
    d.line([(30 * s, 30 * s), (44 * s, (h - 40) * s)], fill=(255, 255, 255, 110), width=7 * s)
    return im.resize((w, h), Image.LANCZOS)
GL = {"naranja": glass([(250, 150, 30)]), "zanahoria": glass([(250, 150, 30), (240, 105, 25)]), "papaya": glass([(250, 150, 30), (246, 120, 80)])}

class Clip:
    def __init__(self, path, dur):
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
        cd = float(p.stdout.strip()); slow = max(1.0, dur / (cd - 0.05))
        vf = f"setpts={slow:.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None
    def next(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombytes("RGB", (W, H), b)
        return self.last

def sticker(im, text, k, y=300, col=CREAM):
    lines = text.split("|"); font = STK if max(len(x) for x in lines) < 26 else ANT(52)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); bb = [d0.textbbox((0, 0), x, font=font) for x in lines]
    lh = max(b - t_ for l, t_, r, b in bb) + 14; wmax = max(r - l for l, t_, r, b in bb)
    s = Image.new("RGBA", (wmax + 70, lh * len(lines) + 30), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=22, fill=col + (255,))
    for j, x in enumerate(lines): ds.text((s.width / 2, 15 + lh * j + lh / 2), x, font=font, fill=DARK, anchor="mm")
    s = s.rotate(-2, resample=Image.BICUBIC, expand=True); s.putalpha(s.getchannel("A").point(lambda p: int(p * k)))
    im.alpha_composite(s, (int((W - s.width) / 2), int(y - 30 * (1 - k))))
def base(t, n, k="huerta"): return grade(kb(BL[k], min(1, t / 8), 1.04), n, False)
def txt(d, xy, s, font, col, a=255, anchor="mm", stroke=0):
    d.text(xy, s, font=font, fill=col + (int(a),), anchor=anchor, stroke_width=stroke, stroke_fill=(20, 10, 4, int(a)))
def src(d, s, a=200): txt(d, (W / 2, 1880), s, SRC, SOFT, a)
def paste_c(im, spr, x, y, sc=1.0, a=1.0):
    if sc <= 0.01 or a <= 0.01: return
    s = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR) if sc != 1 else spr.copy()
    if a < 1: s.putalpha(s.getchannel("A").point(lambda p: int(p * a)))
    im.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))

# --- escenas gráficas ---
RNG = np.random.default_rng(3); DROP = [(RNG.uniform(260, 820), RNG.uniform(0, 2.2), RNG.uniform(0.8, 1.2)) for _ in range(46)]
def g_tonelada(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    d.rounded_rectangle([200, 820, 880, 1260], radius=18, outline=SOFT + (230,), width=8)          # caja / reja
    for j in range(1, 4): d.line([(200, 820 + 110 * j), (880, 820 + 110 * j)], fill=SOFT + (110,), width=4)
    for k, (x, t0, s) in enumerate(DROP):
        u = (t - t0) / 0.7
        if u <= 0: continue
        row = k // 9; ty = 1200 - row * 70 - (k % 2) * 20
        y = -100 + (ty + 100) * min(1, ease(u) ** 0.7); paste_c(im, OR[90], x, y, s)
    a = 255 * ease((t - 0.5) / 0.4)
    txt(d, (W / 2, 520), "1 TONELADA DE NARANJA", MID, CREAM, a)
    txt(d, (W / 2, 660), "= 1,500 MXN", ANT(120), GOLD, 255 * ease((t - 1.8) / 0.4))
    src(d, "Precio de referencia, naranja para jugo, Martínez de la Torre, Ver. (24 nov 2026) · Excélsior")
    return im
def g_kilo(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    paste_c(im, OR[260], W / 2, 640, pop(t / 0.5))
    txt(d, (W / 2, 900), "EL KILO", MID, CREAM, a)
    v = 1.5 * ease((t - 0.2) / 0.9)
    txt(d, (W / 2, 1080), f"${v:.2f}", ANT(220), GOLD, a); txt(d, (W / 2, 1220), "pesos mexicanos", LAB, CREAM, a)
    return im
def g_cuentas(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 420), "DE CADA TONELADA (MXN)", MID, CREAM, 255 * ease(t / 0.3))
    x0, x1 = 140, 940; y = 560; full = x1 - x0
    d.rounded_rectangle([x0, y, x1, y + 110], radius=16, fill=GOLD + (255,)); txt(d, (W / 2, y + 55), "LES PAGAN  1,500", ANT(64), DARK)
    u1 = ease((t - 1.1) / 0.6); u2 = ease((t - 2.9) / 0.6); u3 = ease((t - 5.0) / 0.5)
    y2 = 760
    if u1:
        w1 = full * 1000 / 1500 * u1; d.rounded_rectangle([x0, y2, x0 + w1, y2 + 110], radius=16, fill=RED + (255,))
        if u1 > 0.9: txt(d, (x0 + w1 / 2, y2 + 55), "− 1,000 CORTE", ANT(54), CREAM)
    if u2:
        w2 = full * 300 / 1500 * u2; xs = x0 + full * 1000 / 1500; d.rounded_rectangle([xs, y2, xs + w2, y2 + 110], radius=16, fill=(200, 120, 60, 255))
        if u2 > 0.9: txt(d, (xs + w2 / 2, y2 - 34), "− 300 FLETE", ANT(46), CREAM)
    if u3:
        xs = x0 + full * 1300 / 1500; d.rounded_rectangle([xs, y2, x1, y2 + 110], radius=16, fill=GREEN + (255,))
        txt(d, (W / 2, 1050), "LES QUEDAN", MID, CREAM, 255 * u3)
        txt(d, (W / 2, 1200), "200 MXN", ANT(int(190 * pop((t - 5.0) / 0.5))), GREEN, 255 * u3)
        txt(d, (W / 2, 1320), "por tonelada", LAB, CREAM, 255 * u3)
    src(d, "Cálculo de los productores · Excélsior / Proccyt (1 dic 2026)")
    return im
def g_antes(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); txt(d, (W / 2, 520), "…Y TODAVÍA FALTA PAGAR:", MID, CREAM, 255 * ease(t / 0.3))
    for j, s in enumerate(["FERTILIZANTE", "FUMIGACIÓN", "LIMPIA DE LA HUERTA"]):
        a = ease((t - 0.3 - j * 0.55) / 0.3); txt(d, (W / 2, 700 + 150 * j), s, ANT(int(90 * pop((t - 0.3 - j * 0.55) / 0.4))), GOLD, 255 * a)
    return im
def g_profeco(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 480), "EN LA TIENDA, EL KILO DE", MID, CREAM, a); txt(d, (W / 2, 560), "NARANJA PARA JUGO", MID, CREAM, a)
    v = 24.47 * ease((t - 1.2) / 1.6)
    txt(d, (W / 2, 790), f"${v:.2f}", ANT(230), RED, 255 * ease((t - 1.0) / 0.3)); txt(d, (W / 2, 940), "pesos mexicanos · promedio nacional", LAB, CREAM, a)
    txt(d, (W / 2, 1060), "(al productor le pagan $1.50)", SMALL, SOFT, 255 * ease((t - 3.2) / 0.4))
    src(d, "Fuente: Profeco, monitoreo del 17 al 20 de noviembre de 2026")
    return im
def g_16(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 400), "PARA PAGAR ESTO…", MID, CREAM, a)
    paste_c(im, OR[130], W / 2, 560, pop(t / 0.5)); txt(d, (W / 2, 680), "1 kg en la tienda = 24.47 MXN", SMALL, CREAM, a)
    txt(d, (W / 2, 800), "…EL PRODUCTOR VENDE", MID, CREAM, 255 * ease((t - 1.0) / 0.3))
    for k in range(16):
        tk = 1.3 + k * 0.17; u = (t - tk) / 0.3
        if u > 0: paste_c(im, OR[90], 225 + (k % 4) * 210, 930 + (k // 4) * 120, pop(u) * min(1, ease(u) * 1.2))
    txt(d, (W / 2, 1450), "16 KILOS", ANT(int(150 * pop((t - 4.2) / 0.5))), GOLD, 255 * ease((t - 4.0) / 0.3))
    src(d, "Cálculo propio: 24.47 ÷ 1.50 ≈ 16")
    return im
CH = [("dic 24", 5.43), ("sep 25", 2.42), ("jun 26", 1.33), ("sep 26", 1.51), ("nov 26", 1.36)]
def g_chart(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 420), "PRECIO MUNDIAL DEL JUGO", MID, CREAM, a); txt(d, (W / 2, 495), "de naranja (dólares por libra)", LAB, SOFT, a)
    x0, x1, y0, y1 = 170, 910, 640, 1240
    d.line([(x0, y1), (x1, y1)], fill=SOFT + (160,), width=3)
    pts = [(x0 + (x1 - x0) * i / (len(CH) - 1), y1 - (y1 - y0) * v / 5.8) for i, (_, v) in enumerate(CH)]
    u = ease((t - 0.5) / 2.2) * (len(pts) - 1)
    for i in range(len(pts) - 1):
        f = min(1, max(0, u - i))
        if f <= 0: break
        xa, ya = pts[i]; xb, yb = pts[i + 1]; d.line([(xa, ya), (xa + (xb - xa) * f, ya + (yb - ya) * f)], fill=RED + (255,), width=12)
    for i, (lab, v) in enumerate(CH):
        if u >= i - 0.01:
            x, y = pts[i]; d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=CREAM + (255,))
            txt(d, (x, y - 50), f"{v:.2f}", F("Oswald.ttf", 40, 600), CREAM); txt(d, (x, y1 + 45), lab, SMALL, SOFT)
    b = 255 * ease((t - 2.9) / 0.4); txt(d, (W / 2, 1430), "MÁS DE −60 %", ANT(int(140 * pop((t - 2.9) / 0.5))), RED, b)
    src(d, "Futuros del jugo de naranja (ICE) · Investing.com / The Traders Spread")
    return im
def g_antes_hoy(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 430), "LA TONELADA DE NARANJA PARA JUGO", ANT(54), CREAM, a)
    x0, x1 = 160, 920; full = x1 - x0
    txt(d, (x0, 600), "HACE UN AÑO (2025)", LAB, SOFT, a, "lm")
    w = full * ease((t - 0.3) / 0.8); d.rounded_rectangle([x0, 640, x0 + w, 760], radius=16, fill=GOLD + (255,))
    txt(d, (W / 2, 700), "5,000 – 6,000 MXN", ANT(66), DARK, 255 * ease((t - 0.9) / 0.3))
    b = ease((t - 4.8) / 0.4)
    txt(d, (x0, 900), "HOY (NOV 2026)", LAB, SOFT, 255 * b, "lm")
    if b: d.rounded_rectangle([x0, 940, x0 + full * 1500 / 5500 * b, 1060], radius=16, fill=RED + (255,))
    txt(d, (x0 + full * 1500 / 5500 + 30, 1000), "1,500 MXN", ANT(66), RED, 255 * ease((t - 5.2) / 0.3), "lm")
    src(d, "Fuentes: Agricultura vía Avi Veracruz (2025) · Excélsior (nov 2026)")
    return im
def g_veracruz(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 430), "VERACRUZ PRODUCE", MID, CREAM, a)
    cx, cy, r = W / 2, 840, 290; u = ease((t - 0.3) / 1.2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 44, 30, 255))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * 0.533 * u, fill=ORANGE + (255,))
    txt(d, (cx, cy), f"{53.3 * u:.1f} %", ANT(130), CREAM, a, stroke=4)
    txt(d, (W / 2, 1230), "de la naranja de México", LAB, CREAM, a)
    txt(d, (W / 2, 1320), "2.57 millones de toneladas (2024)", SMALL, GOLD, 255 * ease((t - 1.4) / 0.4))
    src(d, "Fuente: Milenio con datos oficiales de producción 2024")
    return im
def person(d, x, y, s, col):
    d.ellipse([x - 9 * s, y - 30 * s, x + 9 * s, y - 12 * s], fill=col); d.rounded_rectangle([x - 13 * s, y - 9 * s, x + 13 * s, y + 22 * s], radius=int(7 * s), fill=col)
def g_empleos(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 440), "LOS CÍTRICOS EN VERACRUZ", MID, CREAM, a)
    txt(d, (W / 2, 590), "+10,000", ANT(150), GOLD, a); txt(d, (W / 2, 700), "empleos directos", LAB, CREAM, a)
    k = int(80 * ease((t - 3.4) / 1.6))
    for i in range(k): person(d, 170 + (i % 10) * 82, 840 + (i // 10) * 70, 1.4, (ORANGE if i < 10 else CREAM) + (230,))
    b = 255 * ease((t - 4.6) / 0.4); txt(d, (W / 2, 1470), "~80,000 personas dependen de ellos", LAB, GOLD, b)
    src(d, "Estimación de un reporte de Álamo, Ver. (marzo 2026) · La Opinión")
    return im
def g_cinco(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 470), "PARA QUE SALGA, NECESITAN", MID, CREAM, a)
    txt(d, (W / 2, 700), "$5", ANT(int(260 * pop(t / 0.5))), GREEN, a); txt(d, (W / 2, 860), "pesos mexicanos por kilo", LAB, CREAM, a)
    txt(d, (W / 2, 1010), "HOY LES PAGAN $1.50", ANT(70), RED, 255 * ease((t - 1.4) / 0.3))
    src(d, "Citricultores de Álamo, Ver. (oct 2026) · Excélsior / Tierra Fértil")
    return im
def g_tienda(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    for k in range(9): paste_c(im, OR[130], 300 + (k % 3) * 240 + (k // 3) * 40, 1080 - (k // 3) * 90, min(1, ease((t - k * 0.06) / 0.3)))
    sw = math.sin(t * 3) * 6; tag = Image.new("RGBA", (360, 200), (0, 0, 0, 0)); dt = ImageDraw.Draw(tag)
    dt.rounded_rectangle([0, 0, 359, 199], radius=20, fill=CREAM + (255,)); dt.ellipse([22, 86, 50, 114], fill=DARK + (255,))
    dt.text((205, 100), "$ ?", font=ANT(120), fill=RED, anchor="mm"); tag = tag.rotate(sw, resample=Image.BICUBIC, expand=True)
    paste_c(im, tag, W / 2, 680, pop(t / 0.5), ease(t / 0.3))
    txt(d, (W / 2, 470), "Y EN LA TIENDA…", MID, CREAM, 255 * ease(t / 0.3))
    return im
def g_mundo(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); cx, cy, r = W / 2, 900, 250
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD + (230,), width=6)
    for k in (-0.5, 0, 0.5): d.line([(cx - r * math.sqrt(1 - k * k), cy + r * k), (cx + r * math.sqrt(1 - k * k), cy + r * k)], fill=GOLD + (120,), width=3)
    ph = t * 0.8
    for k in range(-2, 3):
        rx = r * abs(math.cos(ph + k * 0.6)); d.ellipse([cx - rx, cy - r, cx + rx, cy + r], outline=GOLD + (110,), width=3)
    paste_c(im, OR[130], cx, cy, pop(t / 0.5))
    txt(d, (W / 2, 470), "SE PAGA SEGÚN EL PRECIO", MID, CREAM, 255 * ease(t / 0.3))
    txt(d, (W / 2, 1300), "DEL JUGO EN EL MUNDO", ANT(84), GOLD, 255 * ease((t - 1.0) / 0.4))
    return im
def g_anios(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 520), "UNA HUERTA", MID, CREAM, 255 * ease(t / 0.3)); txt(d, (W / 2, 610), "NO SE CUIDA SOLA", MID, CREAM, 255 * ease(t / 0.3))
    g = ease((t - 0.8) / 2.6); x, yb = W / 2, 1320
    d.rectangle([x - 18, yb - 380 * g, x + 18, yb], fill=(110, 70, 35, 255))
    if g > 0.3:
        rr = 230 * ease((g - 0.3) / 0.7); d.ellipse([x - rr, yb - 380 * g - rr, x + rr, yb - 380 * g + rr * 0.8], fill=(60, 120, 50, 255))
        for k in range(7):
            a = k * 0.9; paste_c(im, OR[60], x + math.cos(a) * rr * 0.6, yb - 380 * g + math.sin(a) * rr * 0.45, min(1, ease((t - 2.6 - k * 0.1) / 0.3)))
    d.line([(160, yb), (920, yb)], fill=SOFT + (180,), width=4)
    txt(d, (W / 2, 1430), "TARDA AÑOS EN DAR FRUTO", ANT(72), GOLD, 255 * ease((t - 1.6) / 0.4))
    txt(d, (W / 2, 1530), "y se paga antes de cosechar", LAB, CREAM, 255 * ease((t - 2.4) / 0.4))
    return im
def g_frase(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 640), "EL PRECIO LO DECIDE", MID, CREAM, 255 * ease(t / 0.3)); txt(d, (W / 2, 740), "EL MERCADO DEL MUNDO…", MID, CREAM, 255 * ease(t / 0.3))
    b = 255 * ease((t - 2.4) / 0.4)
    txt(d, (W / 2, 920), "…PERO EL TRABAJO", ANT(84), GOLD, b); txt(d, (W / 2, 1030), "LO PONE EL QUE SIEMBRA", ANT(84), GOLD, b)
    return im
def g_jugos(t, n, end=False):
    im = base(t, n); d = ImageDraw.Draw(im)
    items = [("naranja", "NARANJA", 0.2), ("zanahoria", "CON ZANAHORIA", 4.2 if not end else 0.5), ("papaya", "CON PAPAYA", 6.5 if not end else 0.8)]
    for j, (k, lab, t0) in enumerate(items):
        u = ease((t - t0) / 0.5)
        if u <= 0: continue
        x = 230 + j * 310; y = (820 if not end else 1180) + 60 * (1 - u)
        paste_c(im, GL[k], x, y, pop((t - t0) / 0.5), u); txt(d, (x, y + 210), lab, F("Oswald.ttf", 36, 600), CREAM, 255 * u)
        paste_c(im, OR[60], x + 70, y - 150, 1, u)
    if not end: txt(d, (W / 2, 470), "TU JUGO NATURAL…", MID, CREAM, 255 * ease(t / 0.3))
    return im
def g_reconocer(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 620), "NO TODAS LAS TEMPORADAS", ANT(70), CREAM, 255 * ease(t / 0.3)); txt(d, (W / 2, 710), "SON IGUALES…", ANT(70), CREAM, 255 * ease(t / 0.3))
    b = 255 * ease((t - 2.1) / 0.4)
    txt(d, (W / 2, 880), "RECONOCER SU TRABAJO", ANT(84), GOLD, b); txt(d, (W / 2, 990), "ES EN TODO TIEMPO", ANT(84), GOLD, b)
    return im
def g_end(t, n):
    im = g_jugos(t + 2, n, True); d = ImageDraw.Draw(im); k = 255 * ease(t / 0.5)
    for j, line in enumerate(["Y tú…", "¿cómo te tomas", "tu jugo?"]):
        txt(d, (W / 2, 420 + 96 * j), line, SERIF, (GOLD if j else CREAM), k)
    k2 = 255 * ease((t - 3) / 0.8); d.line([(W / 2 - 160, 1480), (W / 2 + 160, 1480)], fill=GOLD + (int(k2),), width=3)
    txt(d, (W / 2, 1550), "Sin campo no hay comida.", Q, GOLD, k2)
    txt(d, (W / 2, 1830), "Escenas recreadas con IA · Cifras en pesos mexicanos (MXN)", SRC, SOFT, 200 * ease((t - 4) / 0.8))
    return im

G = {"tonelada": g_tonelada, "kilo": g_kilo, "cuentas": g_cuentas, "antes": g_antes, "profeco": g_profeco, "16": g_16, "chart": g_chart,
     "antes_hoy": g_antes_hoy, "veracruz": g_veracruz, "empleos": g_empleos, "cinco": g_cinco, "frase": g_frase, "jugos": g_jugos,
     "reconocer": g_reconocer, "end": g_end, "tienda": g_tienda, "mundo": g_mundo, "anios": g_anios}
# (inicio, fin, tipo, recurso, movimiento)
SHOTS = [
    (0.0, 3.0, "img", "huerta", (1.10, 0, 1)), (3.0, 7.8, "g", "tonelada", None), (7.8, 10.8, "g", "kilo", None),
    (10.8, 12.8, "vid", "k5_campesino_madrugada.mp4", None), (12.8, 13.8, "img", "huerta_c", (1.05, 1, 0)), (13.8, 20.2, "g", "cuentas", None),
    (20.2, 22.4, "img", "huerta_b", (1.06, 1, 0)), (22.4, 26.6, "g", "antes", None), (26.6, 28.9, "g", "tienda", None),
    (28.9, 34.6, "g", "profeco", None), (34.6, 41.1, "g", "16", None), (41.1, 44.4, "img", "huerta_c", (1.10, -1, 1)),
    (44.4, 49.8, "g", "mundo", None), (49.8, 55.6, "g", "chart", None), (55.6, 63.3, "g", "antes_hoy", None),
    (63.3, 66.7, "g", "veracruz", None), (66.7, 73.9, "g", "empleos", None), (73.9, 78.5, "g", "cinco", None),
    (78.5, 80.5, "img", "cansado", (1.08, 0, 1)), (80.5, 84.1, "img", "huerta_b", (1.10, -1, 1)), (84.1, 89.3, "g", "anios", None),
    (89.3, 94.3, "g", "frase", None), (94.3, 103.0, "g", "jugos", None),
    (103.0, 108.1, "img", "huerta", (1.10, 1, 1)), (108.1, 113.4, "g", "reconocer", None), (113.4, 115.6, "img", "huerta_c", (1.08, 0, -1)),
    (115.6, END, "g", "end", None)]
TAGS = [(41.3, 44.3, "¿EN CUÁNTO COMPRASTE|EL KILO DE NARANJA?", GOLD, 300), (80.8, 84.2, "ALGUNOS PLATICAN|DEJAR DE ENTREGAR FRUTA", CREAM, 300),
        (103.2, 108.0, "NO SE DIO POR VENCIDO", GOLD, 300), (113.5, 115.5, "SIN CAMPO NO HAY COMIDA", GOLD, 300)]
NOCAP = {"mundo", "anios", "tonelada", "kilo", "cuentas", "profeco", "16", "chart", "antes_hoy", "veracruz", "empleos", "cinco", "frase", "reconocer", "end"}
KEYS = {"mexicanos.", "tonelada", "naranja.", "cincuenta", "centavos", "corte,", "flete.", "doscientos", "profeco,", "dieciséis", "kilos.",
        "desplomó:", "sesenta", "mitad", "ochenta", "cinco", "vencido,", "trabajo", "siembra.", "comida.", "zanahoria", "papaya?", "papaya…", "naranja,"}
WORDS = [(w["w"], w["s"] + OFF, w["e"] + OFF) for w in json.load(open(f"{J}/voz_palabras.json"))]
CAPS, cur = [], []
for k, (w, s, e) in enumerate(WORDS):
    cur.append((w, s, e)); gap = WORDS[k + 1][1] - e if k + 1 < len(WORDS) else 9
    if len(cur) >= 4 or w[-1] in ",.?:…" or gap > 0.4: CAPS.append(cur); cur = []
if cur: CAPS.append(cur)
def caption(im, t):
    for i, c in enumerate(CAPS):
        a, b = c[0][1], c[-1][2]; nxt = CAPS[i + 1][0][1] if i + 1 < len(CAPS) else b + 0.6
        if not (a - 0.05 <= t < min(nxt, b + 0.6)): continue
        d = ImageDraw.Draw(im); wd = [d.textlength(w, font=CAP) for w, _, _ in c]; gap = 20; lines, ln, cw = [], [], 0
        for k2, x in enumerate(wd):
            if ln and cw + gap + x > 940: lines.append(ln); ln, cw = [], 0
            ln.append(k2); cw += (gap if cw else 0) + x
        lines.append(ln); y = 1600 - (len(lines) - 1) * 44
        for ln in lines:
            x = (W - (sum(wd[k2] for k2 in ln) + gap * (len(ln) - 1))) / 2
            for k2 in ln:
                w, s, _ = c[k2]
                if t >= s - 0.05:
                    u = ease((t - s + 0.05) / 0.12); col = GOLD if w.lower().strip('¿') in KEYS else CREAM
                    d.text((x, y + int(10 * (1 - u))), w, font=CAP, fill=col + (int(255 * u),), stroke_width=6, stroke_fill=(20, 10, 4, int(230 * u)))
                x += wd[k2] + gap
            y += 86
        break

CLIPS = {}
def get_clip(i):
    if i not in CLIPS:
        a, b, kind, arg, _ = SHOTS[i]; CLIPS.clear(); CLIPS[i] = Clip(f"{CAR}/{arg}", b - a)
    return CLIPS[i].next()
PREV = {"last": None}
def frame(t, n):
    for i, (a, b, kind, arg, mv) in enumerate(SHOTS):
        if a <= t < b: break
    u = (t - a) / (b - a); tt = t - a
    if kind == "vid": im = grade(get_clip(i), n)
    elif kind == "img":
        z, px, py = mv
        if b - a > 2.6 and int(tt / 1.6) % 2 == 1: z, px = z * 1.12, (-px if px else 1)
        im = grade(kb(IMG[arg], u, z, px, py), n)
    else: im = G[arg](tt, n)
    if i > 0 and tt < 0.18 and PREV["last"] is not None: im = Image.blend(PREV["last"], im, ease(tt / 0.18))
    if tt >= 0.18: PREV["last"] = im.copy()
    if t < 3.0:
        d = ImageDraw.Draw(im); k = 255 * (1 - ease((t - 2.7) / 0.3))
        txt(d, (W / 2, 240), "1,500 PESOS MEXICANOS…", HOOK, GOLD, k, stroke=7); txt(d, (W / 2, 360), "¿por una tonelada?", HOOK2, CREAM, k, stroke=5)
    for a2, b2, text, col, y in TAGS:
        if a2 <= t < b2: sticker(im, text, ease((t - a2) / 0.25) * (1 - ease((t - (b2 - 0.2)) / 0.2)), y, col)
    if not (kind == "g" and arg in NOCAP): caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 5:
        for ts in sys.argv[5].split(","): frame(float(ts), 0).save(f"{J}/prev_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)): o.write(frame(n / FPS, n).tobytes())
