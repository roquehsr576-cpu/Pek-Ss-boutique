"""'¿Qué lugar perdió México en el café?': bar chart race + cards, synced to El Faraón's narration."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G, FD, PH = sys.argv[1:4]
sys.path.insert(0, G)
from race import Race, ease, GOLD, CREAM, SOFT, BG, RED
W, H, FPS = 1080, 1920, 30
END = 75.0
R = Race(W, H, FD, f"{G}/datos.json")
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
BIG = F("Anton-Regular.ttf", 92); MID = F("Anton-Regular.ttf", 64); LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400)
SERIF = F("PlayfairDisplay.ttf", 62, 600); Q = F("Oswald.ttf", 54, 500)

def photo(name, blur=0, dark=0.0):
    im = Image.open(f"{PH}/{name}.png").convert("RGB")
    sc = max(W / im.width, H / im.height) * 1.12
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if dark: im = Image.blend(im, Image.new("RGB", im.size, (12, 7, 4)), dark)
    return im
PH_CAF = photo("cafetal"); PH_ROJ = photo("rojas"); PH_NEWS = photo("cafetal", 14, 0.72); PH_END = photo("pinos", 0, 0.55)

def kb(img, u, z1=1.08, px=0):
    z = 1 + (z1 - 1) * ease(u)
    vw, vh = img.width / 1.12 / z, img.height / 1.12 / z
    cx = img.width / 2 + px * (img.width - vw) / 2 * (ease(u) - 0.5) * 0.9; cy = img.height / 2
    return img.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR).convert("RGBA")

def yr_at(t, a, b, y0, y1):
    return y0 + (y1 - y0) * ease((t - a) / (b - a))

# race beats: (t0, t1, year0, year1) and cards (t_on, big, small)
BEATS = [(0.0, 2.5, 1960, 1975), (8.4, 10.4, 1975, 1989), (20.2, 23.0, 1989, 1999), (27.3, 30.5, 1999, 2011),
         (31.3, 35.2, 2011, 2015), (37.4, 40.6, 2015, 2026)]
CARDS = [(2.6, 6.2, ("1975: 4º LUGAR", "del mundo en producción de café")),
         (10.2, 13.6, ("1989", "se rompe el acuerdo internacional del café")),
         (13.6, 16.7, ("ADIÓS, INMECAFÉ", "desaparece el instituto que apoyaba al productor")),
         (16.7, 20.1, ("EL PRECIO SE CAE", "y regresan los coyotes")),
         (23.6, 27.2, ("RÉCORD: 6.2 MILLONES", "de sacos en 1999")),
         (28.3, 31.2, ("NUNCA MÁS PASÓ DE 5 M", "desde el año 2000")),
         (32.0, 37.3, ("LA ROYA: −51 %", "de 4.65 M (2012) a 2.3 M (2015) de sacos")),
         (37.5, 41.0, ("¿SABÍAS QUE MÉXICO", "fue el 4º productor de café del mundo?"))]

def race_part(t):
    if 6.25 <= t < 8.4:   # "Hoy… es el décimo"
        im = R.frame(2026.0)
        R.card(im, ("HOY: 10º LUGAR", "2026 · 4.1 millones de sacos"), ease((t - 6.3) / 0.3))
        return im
    yf = 1960
    for a, b, y0, y1 in BEATS:
        if t >= a: yf = yr_at(t, a, b, y0, y1)
    im = R.frame(yf)
    for a, b, note in CARDS:
        if a <= t < b:
            k = min(ease((t - a) / 0.3), 1 - ease((t - (b - 0.25)) / 0.25))
            R.card(im, note, k)
    return im

STATES = [("Chiapas", 37.0), ("Veracruz", 24.2), ("Puebla", 21.3), ("Oaxaca", 8.5), ("Guerrero", 3.3), ("Nayarit", 1.1),
          ("San Luis Potosí", 0.9), ("Jalisco", 0.5), ("Colima", 0.3)]
def states(t, dur):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    d.text((W / 2, 190), "HOY SE CULTIVA EN", font=MID, fill=CREAM, anchor="mm")
    d.text((W / 2, 290), "UNOS 14 ESTADOS", font=BIG, fill=GOLD, anchor="mm")
    d.text((W / 2, 370), "% de la producción nacional de café cereza", font=SRC, fill=SOFT, anchor="mm")
    x0, xmax = 400, W - 170
    for i, (n, p) in enumerate(STATES):
        k = ease((t - 0.15 * i) / 0.5)
        y = 450 + i * 105
        L = (xmax - x0) * (p / 37.0) * k
        col = GOLD if n in ("Chiapas", "Oaxaca") else (170, 130, 90)
        d.rectangle([x0, y, x0 + max(L, 4), y + 70], fill=col)
        d.text((x0 - 18, y + 35), n, font=LAB, fill=CREAM, anchor="rm")
        d.text((x0 + max(L, 4) + 14, y + 35), f"{p:g} %", font=LAB, fill=CREAM, anchor="lm")
    a = int(255 * ease((t - 1.6) / 0.5))
    d.text((W / 2, 1440), "y también Hidalgo, Edo. de México, Tabasco,", font=LAB, fill=SOFT + (a,), anchor="mm")
    d.text((W / 2, 1505), "Querétaro y Morelos", font=LAB, fill=SOFT + (a,), anchor="mm")
    d.text((W / 2, 1880), "Fuente: SIAP 2024 (S.L.P. 2025, Jalisco 2023), vía medios que lo citan", font=SRC, fill=SOFT, anchor="mm")
    return im

def news(t, dur):
    im = kb(PH_NEWS, t / dur, 1.04); d = ImageDraw.Draw(im)
    a = int(255 * ease(t / 0.4))
    d.text((W / 2, 560), "HOY EN CHIAPAS", font=MID, fill=GOLD + (a,), anchor="mm")
    b = int(255 * ease((t - 0.9) / 0.4))
    d.text((W / 2, 720), "LA MESA TERMINÓ", font=BIG, fill=CREAM + (b,), anchor="mm")
    d.text((W / 2, 830), "SIN ACUERDO", font=BIG, fill=RED + (b,), anchor="mm")
    c = int(255 * ease((t - 1.8) / 0.4))
    d.text((W / 2, 960), "productores · gobierno · empresa compradora", font=LAB, fill=CREAM + (c,), anchor="mm")
    e = int(255 * ease((t - 5.2) / 0.4))
    d.text((W / 2, 1120), "La negociación sigue.", font=SERIF, fill=GOLD + (e,), anchor="mm")
    d.text((W / 2, 1880), "Fuente: El Orbe, Diario de Chiapas · 28 nov 2026", font=SRC, fill=SOFT, anchor="mm")
    return im

def cause(t):
    if t < 66.6:
        im = kb(PH_CAF, (t - 62.2) / 4.4, 1.08, 1)
        txt, sub = "COMPRA DIRECTO", "al que lo cultiva"
        k = ease((t - 62.4) / 0.4)
    else:
        im = kb(PH_ROJ, (t - 66.6) / 2.4, 1.10, -1)
        txt, sub = "SIN CAMPO", "NO HAY COMIDA"
        k = ease((t - 66.8) / 0.4)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.rectangle([0, 1250, W, H], fill=(10, 6, 3, 150)); im.alpha_composite(sh)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(255 * k)
    d.text((W / 2, 1450), txt, font=BIG, fill=GOLD + (a,), anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4, a))
    d.text((W / 2, 1570), sub, font=MID, fill=CREAM + (a,), anchor="mm", stroke_width=4, stroke_fill=(20, 10, 4, a))
    im.alpha_composite(lay)
    return im

def closing(t):
    u = (t - 69.0) / (END - 69.0)
    im = kb(PH_END, u, 1.06)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * ease((t - 69.0) / 0.5))
    for j, line in enumerate(["¿Qué crees que necesita", "el campo mexicano", "para volver a crecer?"]):
        d.text((W / 2, 820 + 90 * j), line, font=SERIF, fill=CREAM + (a,), anchor="mm")
    b = int(255 * ease((t - 70.2) / 0.6))
    d.line([(W / 2 - 160, 1110), (W / 2 + 160, 1110)], fill=GOLD + (b,), width=3)
    d.text((W / 2, 1180), "Sin campo no hay comida.", font=Q, fill=GOLD + (b,), anchor="mm")
    im.alpha_composite(lay)
    return im

def frame(t):
    if t < 41.0: im = race_part(t)
    elif t < 50.5: im = R.imports(t - 41.0, 9.5)
    elif t < 55.0: im = states(t - 50.5, 4.5)
    elif t < 62.2: im = news(t - 55.0, 7.2)
    elif t < 69.0: im = cause(t)
    else: im = closing(t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 4:
        for ts in sys.argv[4].split(","):
            frame(float(ts)).save(f"{G}/p_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)):
        o.write(frame(n / FPS).tobytes())
