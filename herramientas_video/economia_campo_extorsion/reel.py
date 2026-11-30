"""Economía del campo #3: extortion: '¿Por qué no llegó el jitomate?' — real market photos, AI images, maps, cards, captions."""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
J, FD = sys.argv[1:3]
sys.path.insert(0, J)
W, H, FPS = 1080, 1920, 30
END = 86.0
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (232, 96, 80); DARK = (34, 20, 10)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
HOOK = F("Anton-Regular.ttf", 110); HOOK2 = F("LilitaOne-Regular.ttf", 72); BIG = F("Anton-Regular.ttf", 200); MID = F("Anton-Regular.ttf", 70)
LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400); CAP = F("LilitaOne-Regular.ttf", 70); STK = F("Anton-Regular.ttf", 66)
SERIF = F("PlayfairDisplay.ttf", 60, 600); Q = F("Oswald.ttf", 52, 500)
def load(path, extra=1.12):
    im = Image.open(path).convert("RGB"); sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
IMG = {k: load(f"{J}/ia/{k}.png") for k in "huerta manos_caja entrega".split()}
def blurred(k, dark=0.6): return Image.blend(IMG[k].filter(ImageFilter.GaussianBlur(18)), Image.new("RGB", IMG[k].size, (12, 7, 4)), dark)
BL = {k: blurred(k) for k in IMG}
def kb(img, u, z1=1.08, px=0, py=0):
    z = 1 + (z1 - 1) * ease(u); vw, vh = img.width / 1.12 / z, img.height / 1.12 / z
    cx = img.width / 2 + px * (img.width - vw) / 2 * (ease(u) - 0.5) * 0.9; cy = img.height / 2 + py * (img.height - vh) / 2 * (ease(u) - 0.5) * 0.9
    return img.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.5 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2), 0.4, 1)
SH = (VIG * (1 - (np.clip((yy - 1200) / 520, 0, 1) * 0.7 + np.clip((460 - yy) / 460, 0, 1) * 0.5)))[..., None]
WARM = np.array([1.04, 1.0, 0.93], np.float32); rng = np.random.default_rng(5)
GRAIN = [rng.normal(0, 7, (H, W, 1)).astype(np.float32) for _ in range(6)]
def grade(im, n, shade=True):
    a = np.asarray(im, np.float32) * WARM * (SH if shade else VIG[..., None]) + GRAIN[n % 6]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
def sticker(im, text, k, y=380, font=None):
    font = font or (STK if len(text) < 26 else F("Anton-Regular.ttf", 50))
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t_, r, b = d0.textbbox((0, 0), text, font=font)
    s = Image.new("RGBA", (r - l + 70, b - t_ + 44), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=22, fill=CREAM + (255,)); ds.text((35 - l, 22 - t_), text, font=font, fill=DARK)
    s = s.rotate(-2, resample=Image.BICUBIC, expand=True); s.putalpha(s.getchannel("A").point(lambda p: int(p * k)))
    im.alpha_composite(s, (int((W - s.width) / 2), int(y - 30 * (1 - k))))
def card(t, n, bg, top, big, bigcol, sub, src, extra=None):
    im = grade(kb(BL[bg], t / 6, 1.04), n, False); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * ease(t / 0.35)); u = 1 + 0.08 * (1 - ease(t / 0.3))
    d.text((W / 2, 560), top, font=MID, fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 790), big, font=F("Anton-Regular.ttf", int(200 * u)), fill=bigcol + (a,), anchor="mm")
    b = int(255 * ease((t - 0.6) / 0.4))
    for j, s in enumerate(sub): d.text((W / 2, 980 + 70 * j), s, font=LAB, fill=CREAM + (b,), anchor="mm")
    if extra: extra(d, t)
    d.text((W / 2, 1880), src, font=SRC, fill=SOFT + (200,), anchor="mm"); im.alpha_composite(lay); return im

def balanza(t, n):
    im = grade(kb(BL["huerta"], t / 11, 1.04), n, False); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * ease(t / 0.4))
    d.text((W / 2, 420), "LA CUOTA POR KILO", font=MID, fill=CREAM + (a,), anchor="mm")
    # beam
    ang = -6 * ease((t - 0.8) / 1.0); cx, cy = W / 2, 760; L = 330
    dx, dy = L * math.cos(math.radians(ang)), L * math.sin(math.radians(ang))
    d.line([(cx, cy), (cx, 1050)], fill=SOFT + (a,), width=10); d.polygon([(cx - 90, 1050), (cx + 90, 1050), (cx, 990)], fill=SOFT + (a,))
    d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=GOLD + (a,), width=12)
    for side, lab in ((-1, "1 KILO"), (1, "")):
        px, py = cx + side * dx, cy + side * dy
        d.line([(px, py), (px, py + 110)], fill=SOFT + (a,), width=4); d.arc([px - 110, py + 70, px + 110, py + 190], 0, 180, fill=GOLD + (a,), width=8)
    lx, ly = cx - dx, cy - dy + 110
    for k2 in range(5): d.ellipse([lx - 70 + k2 * 28, ly - 40, lx - 20 + k2 * 28, ly + 20], fill=(70, 95, 40, a), outline=(40, 60, 25, a), width=3)
    d.text((lx, ly + 110), "1 kg de aguacate", font=LAB, fill=CREAM + (a,), anchor="mm")
    rx, ry = cx + dx, cy + dy + 110; b = int(255 * ease((t - 1.0) / 0.4))
    d.ellipse([rx - 45, ry - 55, rx + 45, ry + 35], fill=GOLD + (b,), outline=(150, 110, 40, b), width=4); d.text((rx, ry - 10), "$", font=MID, fill=(110, 70, 20, b), anchor="mm")
    k1 = int(255 * ease((t - 2.0) / 0.4)); k2a = int(255 * ease((t - 8.0) / 0.4))
    d.text((W / 2, 1230), "1 a 2 pesos por kilo", font=F("Anton-Regular.ttf", 96), fill=GOLD + (k1,), anchor="mm")
    d.text((W / 2, 1310), "en temporada baja", font=LAB, fill=CREAM + (k1,), anchor="mm")
    d.text((W / 2, 1420), "5 a 6 pesos por kilo", font=F("Anton-Regular.ttf", 96), fill=RED + (k2a,), anchor="mm")
    d.text((W / 2, 1500), "cuando sube la demanda", font=LAB, fill=CREAM + (k2a,), anchor="mm")
    d.text((W / 2, 1880), "Fuente: Fiscalía de Michoacán, vía Infobae y Excélsior (ago 2026)", font=SRC, fill=SOFT + (200,), anchor="mm")
    im.alpha_composite(lay); return im

def contador(d, t):
    v = 18_000_000_000 * ease((t - 4.5) / 3.0)
    d.text((W / 2, 800), f"${v:,.0f}", font=F("Anton-Regular.ttf", 118), fill=RED + (255,), anchor="mm")

def diagrama(t, n):
    im = grade(kb(BL["manos_caja"], t / 6, 1.04), n, False); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    steps = [("PRODUCTOR", GOLD), ("CUOTA", RED), ("PRECIO MÁS ALTO", (240, 150, 90)), ("TÚ PAGAS", CREAM)]
    for i, (lab, col) in enumerate(steps):
        k = int(255 * ease((t - 0.3 - 1.1 * i) / 0.4)); y = 520 + i * 230
        d.rounded_rectangle([200, y - 70, W - 200, y + 70], radius=24, fill=(28, 18, 12, int(k * 0.92)), outline=col + (k,), width=5)
        d.text((W / 2, y), lab, font=MID, fill=col + (k,), anchor="mm")
        if i: d.polygon([(W / 2 - 30, y - 150), (W / 2 + 30, y - 150), (W / 2, y - 95)], fill=SOFT + (k,))
    im.alpha_composite(lay); return im

def factors(d, t):
    for i, (lab, col) in enumerate((("CLIMA", (170, 215, 255)), ("COMERCIO CON OTROS PAÍSES", GOLD), ("INTERMEDIARIOS", RED))):
        k = int(255 * ease((t - 0.8 - 1.4 * i) / 0.4)); y = 1000 + i * 120
        d.rounded_rectangle([160, y - 45, W - 160, y + 45], radius=20, fill=(30, 20, 14, int(k * 0.9)), outline=col + (k,), width=4)
        d.text((W / 2, y), lab, font=LAB, fill=col + (k,), anchor="mm")

SHOTS = [(0.0, 7.6, "hook", "huerta", (1.08, 0, 0)), (7.6, 9.5, "piso", None, None), (9.5, 20.4, "balanza", None, None),
         (20.4, 26.0, "img", "manos_caja", (1.08, 1, 0)), (26.0, 35.6, "contador", None, None), (35.6, 41.7, "diagrama", None, None),
         (41.7, 50.3, "nadie", None, None), (50.3, 57.4, "bandas", None, None), (57.4, 63.4, "pregunta", None, None),
         (63.4, 72.6, "img", "entrega", (1.08, -1, 0)), (72.6, 78.0, "paz", None, None), (78.0, END, "end", "huerta", None)]
TAGS = [(20.5, 25.9, "UNA CUOTA POR CADA KILO"), (63.6, 66.0, "CÓMPRALE DIRECTO AL QUE PRODUCE"), (66.0, 70.0, "RECOMIÉNDALO CON NOMBRE Y APELLIDO"),
        (70.0, 72.5, "NO LO DEJES SOLO")]
KEYS = {"piso.", "1", "2", "5", "6", "pesos", "kilo", "18", "mil", "millones", "campesino.", "tú.", "más.", "sigue.", "directo", "solo.", "paz.", "comida.", "cuota"}
WORDS = [(w["text"], w["start"], w["end"]) for w in json.load(open(f"{J}/words.json"))["words"] if w.get("type", "word") == "word" and not w["text"].startswith("[")]
CAPS, cur = [], []
for k, (w, s, e) in enumerate(WORDS):
    cur.append((w, s, e)); gap = WORDS[k + 1][1] - e if k + 1 < len(WORDS) else 9
    if len(cur) >= 4 or w[-1] in ",.…?:" or gap > 0.45: CAPS.append(cur); cur = []
if cur: CAPS.append(cur)
def caption(im, t):
    for i, c in enumerate(CAPS):
        a, b = c[0][1], c[-1][2]; nxt = CAPS[i + 1][0][1] if i + 1 < len(CAPS) else b + 0.6
        if not (a - 0.05 <= t < min(nxt, b + 0.6)): continue
        d = ImageDraw.Draw(im); wd = [d.textlength(w, font=CAP) for w, _, _ in c]; gap = 20; lines, ln, cw = [], [], 0
        for k2, x in enumerate(wd):
            if ln and cw + gap + x > 940: lines.append(ln); ln, cw = [], 0
            ln.append(k2); cw += (gap if cw else 0) + x
        lines.append(ln); y = 1560 - (len(lines) - 1) * 44
        for ln in lines:
            x = (W - (sum(wd[k2] for k2 in ln) + gap * (len(ln) - 1))) / 2
            for k2 in ln:
                w, s, _ = c[k2]
                if t >= s - 0.05:
                    u = ease((t - s + 0.05) / 0.12); col = GOLD if w in KEYS else CREAM
                    d.text((x, y + int(10 * (1 - u))), w, font=CAP, fill=col + (int(255 * u),), stroke_width=6, stroke_fill=(20, 10, 4, int(230 * u)))
                x += wd[k2] + gap
            y += 86
        break

def frame(t, n):
    for i, (a, b, kind, arg, mv) in enumerate(SHOTS):
        if a <= t < b: break
    u = (t - a) / (b - a); tt = t - a
    if kind in ("img", "hook"):
        z, px, py = mv
        if int(tt / 1.8) % 2 == 1: z, px = z * 1.14, (-px if px else 1)
        im = grade(kb(IMG[arg], u, z, px, py), n)
        if i > 0 and SHOTS[i - 1][2] in ("img", "hook") and tt < 0.25:
            pa, pb, _, parg, pmv = SHOTS[i - 1]; im = Image.blend(grade(kb(IMG[parg], 1.0, *pmv), n), im, ease(tt / 0.25))
        if kind == "hook":
            d = ImageDraw.Draw(im)
            d.text((W / 2, 300), "El costo del aguacate que", font=HOOK2, fill=CREAM, anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4))
            d.text((W / 2, 430), "NO SALE EN", font=HOOK, fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
            d.text((W / 2, 550), "NINGUNA GRÁFICA", font=HOOK, fill=RED, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
    elif kind == "piso":
        im = Image.new("RGBA", (W, H), (8, 5, 3, 255)); d = ImageDraw.Draw(im); k = int(255 * ease(tt / 0.25)); u2 = 1 + 0.1 * (1 - ease(tt / 0.3))
        d.text((W / 2, 900), "COBRO", font=F("Anton-Regular.ttf", int(190 * u2)), fill=CREAM + (k,), anchor="mm")
        d.text((W / 2, 1100), "DE PISO", font=F("Anton-Regular.ttf", int(190 * u2)), fill=RED + (k,), anchor="mm")
    elif kind == "balanza": im = balanza(tt, n)
    elif kind == "contador": im = card(tt, n, "huerta", "UNA SOLA RED SE LLEVABA", "", RED, ["", "", "", "pesos al año", "solo del aguacate y el limón (estimación)"], "Fuente: Fiscalía de Michoacán, vía Infobae y Eje Central (ago 2026)", contador)
    elif kind == "diagrama": im = diagrama(tt, n)
    elif kind == "nadie": im = card(tt, n, "manos_caja", "CUANDO UN PRODUCTO SUBE…", "NO", RED, ["siempre gana el productor:", "a veces alguien más se queda", "con una parte que no le toca"], "")
    elif kind == "bandas": im = card(tt, n, "huerta", "ESTE AÑO", "7", GOLD, ["bandas que extorsionaban a productores", "fueron desarticuladas (feb 2026)", "…pero el problema sigue"], "Fuente: Gobierno de México, vía Luces del Siglo y La Prensa (feb 2026)")
    elif kind == "pregunta": im = card(tt, n, "entrega", "¿EL CONSUMIDOR SABE", "?", GOLD, ["cuánto le cuesta de verdad", "al campesino llevar la comida", "a su mesa?"], "")
    elif kind == "paz": im = card(tt, n, "huerta", "EL CAMPO NECESITA", "PAZ", (150, 210, 150), ["no solo buenos precios:", "poder trabajar en paz"], "")
    else:
        im = grade(kb(BL[arg], u, 1.05), n, False); d = ImageDraw.Draw(im); k = int(255 * ease(tt / 0.5))
        for j, line in enumerate(["¿En tu región también", "pasa con otros", "productos?"]): d.text((W / 2, 800 + 90 * j), line, font=SERIF, fill=CREAM + (k,), anchor="mm")
        k2 = int(255 * ease((tt - 1.0) / 0.6)); d.line([(W / 2 - 160, 1100), (W / 2 + 160, 1100)], fill=GOLD + (k2,), width=3)
        d.text((W / 2, 1170), "Sin campo no hay comida.", font=Q, fill=GOLD + (k2,), anchor="mm")
        d.text((W / 2, 1240), "Economía del campo", font=SRC, fill=SOFT + (k2,), anchor="mm")
    for a2, b2, text in TAGS:
        if a2 <= t < b2: sticker(im, text, ease((t - a2) / 0.25) * (1 - ease((t - (b2 - 0.2)) / 0.2)), 640 if kind == "hook" else 380)
    if kind != "end": caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 3:
        for ts in sys.argv[3].split(","): frame(float(ts), 0).save(f"{J}/p_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)): o.write(frame(n / FPS, n).tobytes())
