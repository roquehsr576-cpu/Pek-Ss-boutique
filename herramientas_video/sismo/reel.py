"""Reel sin voz: sismo 6.8 del 30 nov 2026 (Arriaga, Chiapas). Mapa, datos y reflexión."""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
Z, FD, GEO, PH = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
END = 42.0
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (232, 80, 70); GREEN = (130, 210, 140); BG = (16, 11, 8)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
BIG = F("Anton-Regular.ttf", 120); MID = F("Anton-Regular.ttf", 72); LAB = F("Oswald.ttf", 46, 600); SM = F("Oswald.ttf", 38, 500); SRC = F("Oswald.ttf", 28, 400)
SERIF = F("PlayfairDisplay.ttf", 58, 600)
feats = json.load(open(GEO))["features"]
POLY = {}
for f in feats:
    g = f["geometry"]; ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    POLY[f["properties"]["id"]] = ps
EPI = (-93.80, 16.33)
def proj(view):
    lon0, lon1, lat_c = view; k = math.cos(math.radians(lat_c)); sc = W * 0.96 / ((lon1 - lon0) * k)
    return lambda lo, la: ((lo - lon0) * k * sc + W * 0.02, 980 - (la - lat_c) * sc), sc
NAT = (-118.0, -86.0, 23.0); SUR = (-100.5, -90.0, 17.2)
def lerpv(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
FELT = ["MX-CHP", "MX-OAX", "MX-VER", "MX-TAB", "MX-PUE", "MX-CMX"]
FELT_N = {"MX-CHP": "Chiapas", "MX-OAX": "Oaxaca", "MX-VER": "Veracruz", "MX-TAB": "Tabasco", "MX-PUE": "Puebla", "MX-CMX": "CDMX"}
def mapframe(t, view, lit, pulse=True):
    P, sc = proj(view)
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    for pid, ps in POLY.items():
        col = (92, 62, 38)
        if pid in lit: col = tuple(int(92 + (c - 92) * lit[pid]) for c in (200, 120, 60))
        for p in ps: d.polygon([P(lo, la) for lo, la in p[0]], fill=col, outline=(150, 108, 70))
    ex, ey = P(*EPI)
    if pulse:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for k in range(3):
            ph = ((t * 0.9 + k / 3) % 1); r = 20 + ph * 260
            dl.ellipse([ex - r, ey - r, ex + r, ey + r], outline=RED + (int(220 * (1 - ph)),), width=6)
        dl.ellipse([ex - 18, ey - 18, ex + 18, ey + 18], fill=RED + (255,), outline=CREAM + (255,), width=4)
        im.alpha_composite(lay)
    return im, P
def box(d, y, txt, col, a, font=LAB, h=90):
    d.rounded_rectangle([90, y - h / 2, W - 90, y + h / 2], radius=22, fill=(28, 18, 12, int(0.92 * a)), outline=col + (a,), width=4)
    d.text((W / 2, y), txt, font=font, fill=col + (a,), anchor="mm")
def load(path):
    im = Image.open(path).convert("RGB"); sc = max(W / im.width, H / im.height) * 1.1
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width + W) // 2, (im.height + H) // 2))
PHOTO = Image.blend(load(f"{PH}/pueblo.png"), Image.new("RGB", (W, H), (10, 6, 4)), 0.45)
def src(d, txt): d.text((W / 2, 1870), txt, font=SRC, fill=SOFT, anchor="mm")

def frame(t):
    if t < 4:
        im, P = mapframe(t, NAT, {"MX-CHP": 1.0}); d = ImageDraw.Draw(im); a = int(255 * ease(t / 0.3)); u = 1 + 0.12 * (1 - ease(t / 0.35))
        d.text((W / 2, 300), "TEMBLÓ", font=F("Anton-Regular.ttf", int(150 * u)), fill=RED, anchor="mm")
        d.text((W / 2, 440), "SISMO DE 6.8", font=BIG, fill=CREAM, anchor="mm")
        d.text((W / 2, 1450), "30 de noviembre de 2026 · 7:36 a. m.", font=LAB, fill=GOLD + (a,), anchor="mm")
        src(d, "Fuente: Servicio Sismológico Nacional (SSN)")
    elif t < 9:
        u = ease((t - 4) / 1.5); im, P = mapframe(t, lerpv(NAT, SUR, u), {"MX-CHP": 1.0}); d = ImageDraw.Draw(im)
        a = int(255 * ease((t - 4.8) / 0.4)); ex, ey = P(*EPI)
        d.text((W / 2, 300), "EPICENTRO", font=MID, fill=GOLD, anchor="mm")
        d.text((ex + 30, ey - 70), "Arriaga", font=LAB, fill=CREAM + (a,), anchor="lm", stroke_width=4, stroke_fill=(20, 10, 4))
        box(d, 1420, "15 km al noreste de Arriaga, Chiapas", CREAM, a)
        b = int(255 * ease((t - 6.2) / 0.4)); box(d, 1530, "Profundidad: ≈ 123 km", SOFT, b, SM, 80)
        src(d, "Fuente: SSN, reporte actualizado (el primer aviso lo ubicó cerca de Tonalá)")
    elif t < 14.5:
        lit = {s: ease((t - 9.3 - 0.6 * i) / 0.4) for i, s in enumerate(FELT)}
        im, P = mapframe(t, SUR, lit); d = ImageDraw.Draw(im)
        d.text((W / 2, 300), "SE SINTIÓ EN", font=MID, fill=GOLD, anchor="mm")
        for i, s in enumerate(FELT):
            a = int(255 * lit[s]); y = 1330 + (i // 3) * 90; x = 230 + (i % 3) * 310
            d.text((x, y), FELT_N[s], font=LAB, fill=CREAM + (a,), anchor="mm")
        src(d, "Fuentes: La Jornada, Milenio, El Imparcial de Oaxaca")
    elif t < 21:
        im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
        d.text((W / 2, 330), "¿HUBO DAÑOS?", font=MID, fill=GOLD, anchor="mm")
        items = [("✓  Sin daños en los reportes oficiales", GREEN), ("✓  CDMX: saldo blanco", GREEN), ("✓  Marina: sin riesgo de tsunami", GREEN)]
        for i, (txt, col) in enumerate(items):
            box(d, 640 + i * 150, txt.replace("✓  ", ""), col, int(255 * ease((t - 14.8 - 0.9 * i) / 0.4)))
        c = int(255 * ease((t - 17.8) / 0.4))
        for j, line in enumerate(["Pobladores reportan afectaciones en templos", "de San Andrés Larráinzar y Zinacantán", "(aún sin confirmación oficial)"]):
            d.text((W / 2, 1150 + 60 * j), line, font=SM, fill=SOFT + (c,), anchor="mm")
        src(d, "Fuentes: Protección Civil de Chiapas, Oaxaca y CDMX · Semar · Milenio")
    elif t < 25:
        im, P = mapframe(t, SUR, {"MX-CHP": 0.6}); d = ImageDraw.Draw(im); a = int(255 * ease((t - 21) / 0.4))
        d.text((W / 2, 300), "RÉPLICA", font=MID, fill=GOLD, anchor="mm")
        box(d, 1420, "4.0 a las 8:28 a. m. · cerca de Arriaga", CREAM, a)
        src(d, "Fuente: SSN")
    elif t < 32:
        z = 1 + 0.05 * ease((t - 25) / 7); w2, h2 = int(W / z), int(H / z)
        im = PHOTO.crop(((W - w2) // 2, (H - h2) // 2, (W + w2) // 2, (H + h2) // 2)).resize((W, H)).convert("RGBA"); d = ImageDraw.Draw(im)
        lines = ["La Tierra se mueve.", "No lo controlamos.", "Como el clima, la sequía", "o las heladas en el campo,", "hay fuerzas que llegan sin avisar."]
        for j, line in enumerate(lines):
            a = int(255 * ease((t - 25.2 - 0.9 * j) / 0.5))
            d.text((W / 2, 720 + 95 * j), line, font=SERIF, fill=CREAM + (a,), anchor="mm", stroke_width=3, stroke_fill=(10, 6, 4, a))
    elif t < 37.5:
        im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
        d.text((W / 2, 330), "¿ESTÁS PREPARADO?", font=MID, fill=GOLD, anchor="mm")
        tips = ["Punto de reunión con tu familia", "Agua y linterna a la mano", "Documentos importantes juntos", "Infórmate solo por fuentes oficiales"]
        for i, tip in enumerate(tips): box(d, 620 + i * 150, tip, CREAM, int(255 * ease((t - 32.3 - 0.9 * i) / 0.4)))
    else:
        im, P = mapframe(t, NAT, {}); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150))); d = ImageDraw.Draw(im)
        a = int(255 * ease((t - 37.5) / 0.5))
        for j, line in enumerate(["¿Lo sentiste", "donde vives?"]): d.text((W / 2, 820 + 100 * j), line, font=F("Anton-Regular.ttf", 96), fill=CREAM + (a,), anchor="mm")
        d.text((W / 2, 1060), "¿Desde dónde nos escribes?", font=LAB, fill=GOLD + (a,), anchor="mm")
        src(d, "Fuentes: SSN · Protección Civil · Semar")
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 5:
        for ts in sys.argv[5].split(","): frame(float(ts)).save(f"{Z}/p_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)): o.write(frame(n / FPS).tobytes())
