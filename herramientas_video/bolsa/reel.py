"""¿Por qué la bolsa se levanta… y el campo no? Reel narrado (voz El Faraón). Gráficas animadas en código, fotos reales de Roque
y pocas tomas reales de videos anteriores (2–3 s). Sin créditos de IA nuevos.
Uso: python3 reel.py <trabajo: voz_palabras.json> <fuentes> <raíz repo> <carpeta seg reales> [tiempos de vista previa]"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
J, FD, R, SEG = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
OFF = 0.3
END = 138.5
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (236, 92, 72); DARK = (34, 20, 10)
ORANGE = (247, 140, 30); GREEN = (130, 205, 120); GREY = (110, 100, 92); BROWN = (120, 80, 45)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def pop(u):
    u = min(1, max(0, u)); return 1 + 0.12 * math.sin(u * math.pi) if u < 1 else 1
def F(n, s, w=None):
    f = ImageFont.truetype(f"{FD}/{n}", s)
    if w: f.set_variation_by_axes([w])
    return f
ANT = lambda s: F("Anton-Regular.ttf", s)
HOOK = ANT(78); HOOK2 = F("LilitaOne-Regular.ttf", 66); MID = ANT(64)
LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400); CAP = F("LilitaOne-Regular.ttf", 70); STK = ANT(62)
SERIF = F("PlayfairDisplay.ttf", 64, 600); Q = F("Oswald.ttf", 50, 500); SMALL = F("Oswald.ttf", 38, 500)
MAT = f"{R}/herramientas_video/material_real/campo_vs_bolsa_2026-12-04"

def cover(im, extra=1.12):
    sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
def load(path, box=None, extra=1.12):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if box: im = im.crop(box)
    return cover(im, extra)
def band(path, box):   # foto horizontal: franja nítida al centro sobre la misma foto desenfocada
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB").crop(box)
    bg = cover(im, 1.0).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (14, 8, 4)), 0.35)
    fg = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    bg.paste(fg, (0, (H - fg.height) // 2 - 60)); return cover(bg, 1.12)
IMG = {"naranjas": load(f"{MAT}/03_naranjas_caja.jpg"), "naranjas_b": load(f"{MAT}/03_naranjas_caja.jpg", extra=1.5),
       "limones": load(f"{MAT}/01_limones_reja.jpg"), "aguacates": load(f"{MAT}/04_aguacates_caja.jpg"),
       "partidas": load(f"{MAT}/05_naranjas_partidas_recorte.jpg"),
       "puesto_izq": band(f"{MAT}/02_puesto_frutas_panoramica.jpg", (0, 0, 640, 576)),
       "puesto_der": band(f"{MAT}/02_puesto_frutas_panoramica.jpg", (830, 0, 1280, 576))}
BG = Image.blend(IMG["naranjas"].filter(ImageFilter.GaussianBlur(24)), Image.new("RGB", IMG["naranjas"].size, (14, 8, 4)), 0.72)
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
def base(t, n): return grade(kb(BG, min(1, t / 8), 1.04), n, False)
def txt(d, xy, s, font, col, a=255, anchor="mm", stroke=0):
    d.text(xy, s, font=font, fill=col + (int(max(0, min(255, a))),), anchor=anchor, stroke_width=stroke, stroke_fill=(20, 10, 4, int(max(0, min(255, a)))))
def src(d, s, a=200): txt(d, (W / 2, 1880), s, SRC, SOFT, a)
def paste_c(im, spr, x, y, sc=1.0, a=1.0):
    if sc <= 0.01 or a <= 0.01: return
    s = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR) if sc != 1 else spr.copy()
    if a < 1: s.putalpha(s.getchannel("A").point(lambda p: int(p * a)))
    im.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))
def make_fruit(d, col, leaf=True):
    s = 4; D = d * s; y, x = np.mgrid[0:D, 0:D].astype(np.float32); r = D * 0.44; cx, cy = D / 2, D * 0.54
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2); hl = np.sqrt((x - cx + r * 0.35) ** 2 + (y - cy + r * 0.4) ** 2)
    c = np.array(col, np.float32) * np.clip(1.15 - dist / r * 0.45, 0.55, 1.2)[..., None] + np.clip(1 - hl / (r * 0.55), 0, 1)[..., None] * 80
    im = Image.fromarray(np.dstack([np.clip(c, 0, 255), np.clip((r - dist) * 1.5, 0, 255)]).astype(np.uint8), "RGBA")
    if leaf:
        dr = ImageDraw.Draw(im); lx, ly = cx + r * 0.05, cy - r * 0.98
        dr.polygon([(lx, ly), (lx + D * 0.22, ly - D * 0.12), (lx + D * 0.08, ly + D * 0.02)], fill=(70, 150, 60, 255))
    return im.resize((d, d), Image.LANCZOS)
OR = {d: make_fruit(d, ORANGE) for d in (70, 130, 220)}; LIM = make_fruit(90, (120, 180, 60))
ROTTEN = make_fruit(220, (150, 128, 70), False)
_dr = ImageDraw.Draw(ROTTEN)
for _x, _y, _r in [(80, 100, 22), (140, 150, 16), (110, 170, 12), (150, 90, 10)]: _dr.ellipse([_x - _r, _y - _r, _x + _r, _y + _r], fill=(70, 90, 50, 255))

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

# ---------------- gráficas ----------------
def g_lineas(t, n):   # bolsa (cae y se levanta) contra naranja (cae y se queda)
    im = base(t, n); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 140, 940, 700, 1300
    d.line([(x0, y1), (x1, y1)], fill=SOFT + (150,), width=3)
    bol = [(0, 100), (0.18, 73), (0.45, 92), (0.7, 104), (1, 112)]; nar = [(0, 100), (0.3, 62), (0.55, 34), (0.8, 30), (1, 29)]
    def path(pts, u):
        P = [(x0 + (x1 - x0) * a, y1 - (y1 - y0) * v / 120) for a, v in pts]; out = [P[0]]; L = u * (len(P) - 1)
        for i in range(len(P) - 1):
            f = min(1, max(0, L - i))
            if f <= 0: break
            out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f))
        return out
    pb = path(bol, ease((t - 0.3) / 4.5))
    if len(pb) > 1: d.line(pb, fill=GREEN + (255,), width=12, joint="curve")
    d.ellipse([pb[-1][0] - 13, pb[-1][1] - 13, pb[-1][0] + 13, pb[-1][1] + 13], fill=GREEN + (255,))
    txt(d, (x0, 540), "BOLSA MEXICANA", LAB, GREEN, 255 * ease(t / 0.4), "lm")
    if t > 3.2: txt(d, (x0, 605), "cayó 27 %… y en 3 meses se levantó", SMALL, GREEN, 255 * ease((t - 3.2) / 0.4), "lm")
    if t > 6.1:
        pn = path(nar, ease((t - 6.1) / 3.6))
        if len(pn) > 1: d.line(pn, fill=ORANGE + (255,), width=12, joint="curve")
        d.ellipse([pn[-1][0] - 13, pn[-1][1] - 13, pn[-1][0] + 13, pn[-1][1] + 13], fill=ORANGE + (255,))
        txt(d, (x0, 1380), "NARANJA (tonelada)", LAB, ORANGE, 255 * ease((t - 6.1) / 0.4), "lm")
        txt(d, (W / 2, 1480), "UN AÑO EN EL SUELO", ANT(int(96 * pop((t - 8.8) / 0.5))), ORANGE, 255 * ease((t - 8.8) / 0.3))
    src(d, "Bolsa: ITAM / Funds Society (2020) · Naranja: Avi Veracruz (2025), Excélsior (nov 2026)", 180 * ease((t - 3) / 0.5))
    return im
def g_tonelada(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 440), "LA TONELADA DE NARANJA PARA JUGO", ANT(54), CREAM, a)
    x0, x1 = 160, 920; full = x1 - x0
    txt(d, (x0, 600), "HACE UN AÑO (2025)", LAB, SOFT, a, "lm")
    w = full * ease((t - 0.3) / 0.8); d.rounded_rectangle([x0, 640, x0 + w, 760], radius=16, fill=GOLD + (255,))
    txt(d, (W / 2, 700), "5,000 – 6,000 MXN", ANT(66), DARK, 255 * ease((t - 0.9) / 0.3))
    b = ease((t - 4.8) / 0.4); txt(d, (x0, 900), "HOY (NOV 2026)", LAB, SOFT, 255 * b, "lm")
    if b: d.rounded_rectangle([x0, 940, x0 + full * 1500 / 5500 * b, 1060], radius=16, fill=RED + (255,))
    txt(d, (x0 + full * 1500 / 5500 + 30, 1000), "1,500 MXN", ANT(66), RED, 255 * ease((t - 5.4) / 0.3), "lm")
    src(d, "Fuentes: Agricultura vía Avi Veracruz (2025) · Excélsior (nov 2026)")
    return im
def g_cafe(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 430), "CAFÉ ARÁBICA EN EL MUNDO", MID, CREAM, a); txt(d, (W / 2, 505), "dólares por libra", LAB, SOFT, a)
    yb = 1250; s = 120
    for j, (lab, v, col, t0) in enumerate([("RÉCORD · FEB 2025", 4.41, GOLD, 0.3), ("HOY · DIC 2026", 2.65, RED, 3.8)]):
        u = ease((t - t0) / 0.8); x = 330 + j * 420; h = v * s * u
        if u: d.rounded_rectangle([x - 110, yb - h, x + 110, yb], radius=14, fill=col + (255,))
        txt(d, (x, yb - h - 50), f"{v * u:.2f}", ANT(70), col, 255 * u); txt(d, (x, yb + 50), lab, SMALL, CREAM, 255 * u)
    txt(d, (W / 2, 1450), "CERCA DE −40 %", ANT(int(120 * pop((t - 4.6) / 0.5))), RED, 255 * ease((t - 4.6) / 0.3))
    src(d, "Contratos de café arábica en Nueva York · Qué Café / Expansión")
    return im
def g_cafe_mxn(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 520), "AL PRODUCTOR DE CAFÉ LE PAGAN", ANT(56), CREAM, a)
    txt(d, (W / 2, 700), "45 – 70 MXN", ANT(int(150 * pop(t / 0.5))), RED, a); txt(d, (W / 2, 820), "por kilo", LAB, CREAM, a)
    b = 255 * ease((t - 4.6) / 0.3)
    txt(d, (W / 2, 1000), "NECESITA", ANT(60), CREAM, b); txt(d, (W / 2, 1150), "110 – 120 MXN", ANT(int(130 * pop((t - 4.6) / 0.5))), GREEN, b)
    src(d, "Productores de arábica, noviembre 2026 · Crónica / Expansión")
    return im
CLOCK_C = (330, 900)
def g_espera(t, n):   # el inversionista espera / la naranja se pudre
    im = base(t, n); d = ImageDraw.Draw(im)
    d.line([(W / 2, 560), (W / 2, 1380)], fill=SOFT + (90,), width=3)
    txt(d, (W / 4, 500), "INVERSIONISTA", ANT(58), GREEN, 255 * ease(t / 0.3)); txt(d, (3 * W / 4, 500), "PRODUCTOR", ANT(58), ORANGE, 255 * ease(t / 0.3))
    cx, cy = W / 4, 880; r = 150; u = ease((t - 0.2) / 0.4)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM + (int(255 * u),), width=8)
    ang = t * 2.2; d.line([(cx, cy), (cx + math.sin(ang) * 110, cy - math.cos(ang) * 110)], fill=CREAM + (int(255 * u),), width=8)
    d.line([(cx, cy), (cx + math.sin(ang / 12) * 70, cy - math.cos(ang / 12) * 70)], fill=CREAM + (int(255 * u),), width=10)
    txt(d, (cx, 1130), "ESPERA", ANT(80), GREEN, 255 * ease((t - 3.0) / 0.3))
    rot = ease((t - 5.6) / 2.0)
    paste_c(im, OR[220], 3 * W / 4, 880, 1.5, (1 - rot) * ease((t - 0.2) / 0.4)); paste_c(im, ROTTEN, 3 * W / 4, 900, 1.5 - 0.18 * rot, rot)
    txt(d, (3 * W / 4, 1130), "NO ESPERA", ANT(70), ORANGE, 255 * ease((t - 4.7) / 0.3))
    txt(d, (3 * W / 4, 1230), "SE PUDRE", ANT(80), RED, 255 * ease((t - 5.9) / 0.3))
    return im
def tree(d, x, yb, s=1.0):
    d.rectangle([x - 16 * s, yb - 300 * s, x + 16 * s, yb], fill=BROWN + (255,)); r = 170 * s
    d.ellipse([x - r, yb - 300 * s - r, x + r, yb - 300 * s + r * 0.8], fill=(60, 120, 50, 255))
def g_clic(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 4, 500), "SU DINERO", ANT(58), GREEN, 255 * ease(t / 0.3)); txt(d, (3 * W / 4, 500), "SU HUERTA", ANT(58), ORANGE, 255 * ease((t - 1.6) / 0.3))
    d.line([(W / 2, 560), (W / 2, 1380)], fill=SOFT + (90,), width=3)
    px, py = W / 4, 900; d.rounded_rectangle([px - 95, py - 170, px + 95, py + 170], radius=26, outline=CREAM + (230,), width=7)
    pr = 1 - 0.15 * math.sin(min(1, max(0, (t - 0.4) / 0.3)) * math.pi)
    d.ellipse([px - 50 * pr, py + 20 - 50 * pr, px + 50 * pr, py + 20 + 50 * pr], fill=GREEN + (255,)); txt(d, (px, py + 20), "CLIC", ANT(30), DARK)
    for k in range(5):
        u = ((t - 0.6 - k * 0.15) % 2.0) / 1.2
        if 0 < u < 1 and t > 0.6: d.ellipse([px + 120 + u * 120 - 16, py - 120 - u * 260 - 16, px + 120 + u * 120 + 16, py - 120 - u * 260 + 16], fill=GOLD + (int(255 * (1 - u)),))
    txt(d, (W / 4, 1180), "se mueve con un clic", SMALL, CREAM, 255 * ease((t - 0.5) / 0.3))
    if t > 1.6:
        tree(d, 3 * W / 4, 1080, 0.85); d.line([(3 * W / 4 - 200, 1080), (3 * W / 4 + 200, 1080)], fill=BROWN + (255,), width=6)
        for k in range(6): paste_c(im, OR[70], 3 * W / 4 + math.cos(k) * 90, 830 + math.sin(k * 1.7) * 60, 0.7, ease((t - 2 - k * 0.08) / 0.3))
        txt(d, (3 * W / 4, 1180), "no se puede mover", SMALL, CREAM, 255 * ease((t - 2.0) / 0.3))
        txt(d, (3 * W / 4, 1260), "está a la vista", SMALL, GOLD, 255 * ease((t - 3.2) / 0.3))
    return im
CHECK = ["POR ESCRITO", "ALGUIEN LA VIGILA", "TE PUEDES QUEJAR"]; CUOTA = ["NADIE LA FIRMA", "NADIE LA VIGILA", "QUEJARSE CUESTA CARO"]
def mark(d, x, y, ok, a):
    if ok: d.line([(x - 22, y), (x - 6, y + 18), (x + 26, y - 20)], fill=GREEN + (int(a),), width=10)
    else: d.line([(x - 20, y - 20), (x + 20, y + 20)], fill=RED + (int(a),), width=10); d.line([(x - 20, y + 20), (x + 20, y - 20)], fill=RED + (int(a),), width=10)
def g_comision(t, n, cuota_times=None):
    im = base(t, n); d = ImageDraw.Draw(im)
    split = cuota_times is not None; xc = W / 4 + 10 if split else W / 2
    txt(d, (xc, 520), "COMISIÓN", ANT(76 if split else 96), GREEN, 255); txt(d, (xc, 600), "(inversionista)", SMALL, SOFT, 255)
    times = [0.0, 0.0, 0.0] if split else [2.2, 3.7, 4.8]
    for j, (s, t0) in enumerate(zip(CHECK, times)):
        a = 255 * ease((t - t0) / 0.3); y = 760 + j * 150
        mark(d, xc - (190 if split else 300), y, True, a); txt(d, (xc - (150 if split else 260), y), s, ANT(44 if split else 64), CREAM, a, "lm")
    if split:
        d.line([(W / 2 + 10, 480), (W / 2 + 10, 1300)], fill=SOFT + (90,), width=3)
        x2 = 3 * W / 4 + 10; txt(d, (x2, 520), "CUOTA", ANT(76), RED); txt(d, (x2, 600), "(productor)", SMALL, SOFT)
        for j, (s, t0) in enumerate(zip(CUOTA, cuota_times)):
            a = 255 * ease((t - t0) / 0.3); y = 760 + j * 150
            mark(d, x2 - 200, y, False, a); txt(d, (x2 - 160, y), s, ANT(40), CREAM, a, "lm")
    if not split: src(d, "Las casas de bolsa deben informar sus comisiones (CNBV) · quejas: CONDUSEF")
    return im
def g_cuota(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    bx, by = W / 2, 1080   # báscula
    d.rounded_rectangle([bx - 260, by, bx + 260, by + 60], radius=12, fill=(180, 180, 175, 255)); d.rectangle([bx - 30, by + 60, bx + 30, by + 200], fill=(150, 150, 145, 255))
    d.rounded_rectangle([bx - 160, by + 200, bx + 160, by + 330], radius=16, fill=(60, 60, 58, 255))
    kg = min(1.0, ease((t - 0.3) / 1.2)); txt(d, (bx, by + 265), f"{kg:.2f} kg", ANT(64), GREEN)
    for k in range(9):
        u = ease((t - 0.2 - k * 0.1) / 0.4); paste_c(im, LIM, bx - 180 + (k % 5) * 90, by - 40 - (k // 5) * 70 - 300 * (1 - u), 1, u)
    txt(d, (W / 2, 470), "POR CADA KILO COSECHADO", ANT(58), CREAM, a)
    txt(d, (W / 2, 640), "DE 1 A 6 MXN", ANT(int(130 * pop((t - 0.4) / 0.5))), RED, 255 * ease((t - 0.4) / 0.3))
    txt(d, (W / 2, 770), "de cuota al crimen", LAB, CREAM, 255 * ease((t - 1.0) / 0.3))
    src(d, "Fiscalía de Michoacán (2026), citada por La Razón y Expansión Política")
    return im
def truck(d, x, y, col, s=1.0):
    d.rounded_rectangle([x - 90 * s, y - 60 * s, x + 40 * s, y + 30 * s], radius=int(8 * s), fill=col)
    d.rounded_rectangle([x + 44 * s, y - 30 * s, x + 95 * s, y + 30 * s], radius=int(8 * s), fill=col)
    for wx in (-60, 10, 70): d.ellipse([x + (wx - 16) * s, y + 22 * s, x + (wx + 16) * s, y + 54 * s], fill=(30, 22, 16, 255))
def g_robos(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    txt(d, (W / 2, 450), "EN UN AÑO SE ROBARON", ANT(60), CREAM, a)
    txt(d, (W / 2, 620), "+7,000", ANT(int(170 * pop(t / 0.5))), GOLD, a); txt(d, (W / 2, 740), "vehículos de carga pesada", LAB, CREAM, a)
    for k in range(4):
        u = ease((t - 2.6 - k * 0.25) / 0.3); col = (RED if k < 3 else CREAM) + (int(255 * u),)
        truck(d, 210 + k * 220, 1000, col, 0.95)
    txt(d, (W / 2, 1200), "3 DE CADA 4, CON VIOLENCIA", ANT(int(74 * pop((t - 3.6) / 0.5))), RED, 255 * ease((t - 3.6) / 0.3))
    src(d, "Aseguradoras (AMIS, nov 2025–oct 2026) · Overhaul (3er trim. 2026)")
    return im
def person(d, x, y, s, col):
    d.ellipse([x - 9 * s, y - 30 * s, x + 9 * s, y - 12 * s], fill=col); d.rounded_rectangle([x - 13 * s, y - 9 * s, x + 13 * s, y + 22 * s], radius=int(7 * s), fill=col)
def g_seguro(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 430), "DE CADA 100 PRODUCTORES…", ANT(62), CREAM, 255 * ease(t / 0.3))
    k = int(100 * ease((t - 0.3) / 2.5)); grey = ease((t - 4.2) / 1.2)
    for i in range(k):
        g = i >= 2; col = GREEN if not g else tuple(int(GOLD[c] * (1 - grey) + GREY[c] * grey) for c in range(3))
        person(d, 150 + (i % 10) * 87, 590 + (i // 10) * 78, 1.35, col + (240,))
    txt(d, (W / 2, 1450), "98 SIEMBRAN SIN SEGURO", ANT(int(92 * pop((t - 4.4) / 0.5))), RED, 255 * ease((t - 4.4) / 0.3))
    txt(d, (W / 2, 1560), "Si se pierde la cosecha… se pierde todo.", LAB, CREAM, 255 * ease((t - 7.9) / 0.4))
    src(d, "INEGI, Censo Agropecuario 2022: 1.9 % de las unidades de producción tuvo seguro")
    return im
CR = np.random.default_rng(5); CRACKS = [[(CR.uniform(150, 930), CR.uniform(700, 1250))] for _ in range(14)]
for c in CRACKS:
    for _ in range(5): x, y = c[-1]; c.append((min(940, max(140, x + CR.uniform(-70, 70))), min(1280, max(680, y + CR.uniform(-50, 50)))))
def g_suelo(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); a = 255 * ease(t / 0.3)
    d.rounded_rectangle([120, 660, 960, 1300], radius=30, fill=(150, 110, 70, int(a)))
    u = ease((t - 1.5) / 2.0)
    for c in CRACKS:
        m = max(2, int(len(c) * u))
        if u > 0: d.line(c[:m], fill=(60, 38, 20, 255), width=6)
    txt(d, (W / 2, 470), "LA TIERRA TAMBIÉN SE CANSA", ANT(62), CREAM, a)
    txt(d, (W / 2, 980), f"{45 * ease((t - 1.6) / 1.4):.0f} %", ANT(200), CREAM, 255 * ease((t - 1.6) / 0.3), stroke=6)
    txt(d, (W / 2, 1400), "del suelo de México, degradado", LAB, GOLD, 255 * ease((t - 2.2) / 0.4))
    src(d, "SEMARNAT y Colegio de Postgraduados (último estudio nacional, 2002)")
    return im
def g_reloj(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 560), "UN CAFETAL", ANT(76), GOLD, 255 * ease(t / 0.3))
    u = ease((t - 0.2) / 1.6); x0, x1 = 160, 920; d.rounded_rectangle([x0, 640, x1, 720], radius=20, outline=GOLD + (220,), width=5)
    d.rounded_rectangle([x0 + 6, 646, x0 + 6 + (x1 - x0 - 12) * u, 714], radius=16, fill=GOLD + (255,))
    txt(d, (W / 2, 800), "casi 2 años sin producir", LAB, CREAM, 255 * ease(t / 0.3))
    b = ease((t - 2.2) / 0.3); txt(d, (W / 2, 1020), "UNA ACCIÓN", ANT(76), GREEN, 255 * b)
    if b: d.rounded_rectangle([x0, 1100, x0 + 60, 1180], radius=20, fill=GREEN + (255,))
    txt(d, (W / 2, 1260), "1 segundo", LAB, CREAM, 255 * b)
    src(d, "Ciclo del café: Cenicafé (18 a 24 meses antes de producir)")
    return im
def g_tierra(t, n):
    im = base(t, n); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 560), "LA TIERRA ES PARA", ANT(80), CREAM, 255 * ease(t / 0.3)); txt(d, (W / 2, 660), "QUIEN LA TRABAJA…", ANT(80), CREAM, 255 * ease(t / 0.3))
    txt(d, (W / 2, 820), "…PERO LO MUEVEN:", ANT(60), SOFT, 255 * ease((t - 2.2) / 0.3))
    for j, (s, t0) in enumerate([("EL MERCADO", 4.6), ("LAS LEYES", 5.9), ("LA OFERTA Y LA DEMANDA", 7.9)]):
        txt(d, (W / 2, 960 + j * 120), s, ANT(int(78 * pop((t - t0) / 0.4))), GOLD, 255 * ease((t - t0) / 0.3))
    return im
def g_sincampo(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); k = 255 * ease(t / 0.3)
    txt(d, (W / 2, 880), "SIN CAMPO", ANT(int(130 * pop(t / 0.5))), GOLD, k); txt(d, (W / 2, 1030), "NO HAY COMIDA", ANT(int(130 * pop(t / 0.5))), GOLD, k)
    return im
def g_end(t, n):
    im = base(t, n); d = ImageDraw.Draw(im); k = 255 * ease(t / 0.5)
    for j, line in enumerate(["Y tú…", "¿qué negocio conoces", "que aguante un año", "entero de pérdidas…", "y vuelva a sembrar?"]):
        txt(d, (W / 2, 520 + 96 * j), line, SERIF, (CREAM if j == 0 else GOLD), 255 * ease((t - j * 0.35) / 0.5))
    for k2 in range(5): paste_c(im, OR[70], 300 + k2 * 120, 1130, 1, ease((t - 2 - k2 * 0.1) / 0.3))
    k2 = 255 * ease((t - 3) / 0.8); d.line([(W / 2 - 160, 1260), (W / 2 + 160, 1260)], fill=GOLD + (int(k2),), width=3)
    txt(d, (W / 2, 1330), "Sin campo no hay comida.", Q, GOLD, k2)
    txt(d, (W / 2, 1830), "Fotos reales de mercado · Cifras en pesos mexicanos (MXN) salvo donde dice dólares", SRC, SOFT, 200 * ease((t - 4) / 0.8))
    return im

G = {k[2:]: v for k, v in globals().items() if k.startswith("g_")}
G["comision_cuota"] = lambda t, n: g_comision(t, n, [0.0, 1.35, 4.0])
SHOTS = [
    (0.0, 11.2, "g", "lineas", None), (11.2, 13.0, "img", "naranjas", (1.10, 0, 1)), (13.0, 20.1, "g", "tonelada", None),
    (20.1, 27.5, "g", "cafe", None), (27.5, 34.4, "g", "cafe_mxn", None), (34.4, 36.1, "img", "puesto_izq", (1.08, 1, 0)),
    (36.1, 44.9, "g", "espera", None), (44.9, 50.2, "g", "clic", None), (50.2, 58.4, "g", "comision", None),
    (58.4, 60.5, "img", "limones", (1.10, 0, 1)), (60.5, 64.1, "img", "aguacates", (1.10, 1, -1)), (64.1, 68.7, "g", "cuota", None),
    (68.7, 74.0, "g", "comision_cuota", None), (74.0, 76.6, "vid", "w3a.mp4", None), (76.6, 83.0, "g", "robos", None),
    (83.0, 87.7, "img", "puesto_der", (1.10, -1, 0)), (87.7, 99.3, "g", "seguro", None), (99.3, 105.9, "g", "suelo", None),
    (105.9, 110.7, "g", "reloj", None), (110.7, 119.7, "g", "tierra", None), (119.7, 121.8, "img", "partidas", (1.10, 0, -1)),
    (121.8, 124.4, "vid", "w4a.mp4", None), (124.4, 127.2, "img", "naranjas_b", (1.08, 1, 1)), (127.2, 129.4, "g", "sincampo", None),
    (129.4, END, "g", "end", None)]
TAGS = [(11.3, 12.9, "¿POR QUÉ?", GOLD, 300), (34.5, 36.0, "MIRA LA DIFERENCIA", CREAM, 300), (58.5, 64.0, "MICHOACÁN: LIMÓN Y AGUACATE", GOLD, 300),
        (83.1, 87.6, "SI TÚ FUERAS PRODUCTOR…|¿CUÁNTO AGUANTARÍAS?", GOLD, 300), (122.0, 127.1, "DETRÁS DE CADA KILO|HAY ALGUIEN", CREAM, 300)]
NOCAP = {"lineas", "tonelada", "cafe", "cafe_mxn", "espera", "clic", "comision", "cuota", "comision_cuota", "robos", "seguro", "suelo", "reloj", "tierra", "sincampo", "end"}
KEYS = {"levantado.", "suelo…", "mexicanos.", "quinientos.", "cuarenta", "pudre.", "clic.", "cuota:", "seis", "firma…", "vigila…", "caro.", "violencia.",
        "noventa", "ocho", "seguro.", "todo.", "cansa.", "degradado,", "segundo.", "trabaja…", "mercado,", "leyes…", "demanda.", "kilo", "rescatara.", "comida.", "sembrar?"}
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
        a, b, kind, arg, _ = SHOTS[i]; CLIPS.clear(); CLIPS[i] = Clip(f"{SEG}/{arg}", b - a)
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
    if t < 3.2:
        d = ImageDraw.Draw(im); k = 255 * (1 - ease((t - 2.9) / 0.3))
        txt(d, (W / 2, 250), "LA BOLSA SE LEVANTÓ EN 3 MESES…", HOOK, GOLD, k, stroke=7); txt(d, (W / 2, 370), "¿y el campo?", HOOK2, CREAM, k, stroke=5)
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
