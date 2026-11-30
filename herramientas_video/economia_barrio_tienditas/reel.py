"""Economía del campo #2: '¿Por qué no llegó el jitomate?' — real market photos, AI images, maps, cards, captions."""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
J, FD = sys.argv[1:3]
sys.path.insert(0, J)
W, H, FPS = 1080, 1920, 30
END = 95.0
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (232, 96, 80); DARK = (34, 20, 10)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
HOOK = F("Anton-Regular.ttf", 110); HOOK2 = F("LilitaOne-Regular.ttf", 72); BIG = F("Anton-Regular.ttf", 200); MID = F("Anton-Regular.ttf", 70)
LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400); CAP = F("LilitaOne-Regular.ttf", 70); STK = F("Anton-Regular.ttf", 66)
SERIF = F("PlayfairDisplay.ttf", 60, 600); SM = F("Oswald.ttf", 38, 500); Q = F("Oswald.ttf", 52, 500)
def load(path, extra=1.12):
    im = Image.open(path).convert("RGB"); sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
IMG = {k: load(f"{J}/ia/{k}.png") for k in "cerrada calle mostrador madrugada cadena".split()}
# hide the AI-written notebook label on the counter photo
_m = IMG["mostrador"]; _w, _h = _m.size; _box = (int(_w * 0.36), int(_h * 0.68), int(_w * 0.99), int(_h * 0.84))
_m.paste(_m.crop(_box).filter(ImageFilter.GaussianBlur(14)), _box[:2])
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
    d.text((W / 2, 560), top, font=(MID if len(top) < 26 else F("Anton-Regular.ttf", max(40, int(1500 / len(top))))), fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 790), big, font=F("Anton-Regular.ttf", int(min(200, 1500 / max(1, len(big))) * u)), fill=bigcol + (a,), anchor="mm")
    b = int(255 * ease((t - 0.6) / 0.4))
    for j, s in enumerate(sub): d.text((W / 2, 980 + 70 * j), s, font=LAB, fill=CREAM + (b,), anchor="mm")
    if extra: extra(d, t)
    d.text((W / 2, 1880), src, font=SRC, fill=SOFT + (200,), anchor="mm"); im.alpha_composite(lay); return im

def shop(d, x, y, sc, col, a, open_=True):
    w, h = 150 * sc, 130 * sc
    d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=col + (a,), outline=(40, 25, 15, a), width=3)
    for k in range(5):
        c2 = (230, 70, 60) if k % 2 == 0 else (245, 240, 230)
        d.rectangle([x - w / 2 + k * w / 5, y - h - 28 * sc, x - w / 2 + (k + 1) * w / 5, y - h], fill=c2 + (a,))
    if open_: d.rectangle([x - w / 3, y - h * 0.65, x + w / 3, y], fill=(60, 40, 25, a))
    else:
        for k in range(8): d.line([(x - w / 3, y - h * 0.65 + k * h * 0.08), (x + w / 3, y - h * 0.65 + k * h * 0.08)], fill=(150, 150, 150, a), width=3)
def person(d, x, y, col, a):
    d.ellipse([x - 14, y - 70, x + 14, y - 42], fill=col + (a,)); d.rounded_rectangle([x - 18, y - 40, x + 18, y], radius=8, fill=col + (a,))
def saturacion(d, t):
    for i in range(4):
        a = int(255 * ease((t - 0.3 - 0.5 * i) / 0.3)); shop(d, 180 + i * 240, 980, 1.0, (200, 160, 100), a)
def reparto(d, t):
    for i in range(4): shop(d, 180 + i * 240, 900, 0.9, (200, 160, 100), 255)
    for k in range(8):
        tgt = 180 + (k % 4) * 240 + (k // 4 - 0.5) * 50; u = ease((t - 0.5) / 1.6)
        x = W / 2 + (tgt - W / 2) * u; person(d, x, 1150, CREAM, 255)
def diversifica(d, t):
    labs = [("Abarrotes", (200, 160, 100)), ("Panadería", (220, 180, 110)), ("Verdulería local", (130, 180, 100)), ("Papelería y servicios", (120, 150, 200))]
    for i, (lab, col) in enumerate(labs):
        a = int(255 * ease((t - 0.3 - 0.45 * i) / 0.3)); x = 270 + (i % 2) * 540; y = 760 + (i // 2) * 380
        shop(d, x, y, 1.1, col, a); d.text((x, y + 50), lab, font=SM, fill=CREAM + (a,), anchor="mm")
def dinero(d, t):
    cx, cy = W / 2, 900; labs = ["Renta del vecino", "Escuela de sus hijos", "Proveedor de la colonia"]
    for i, lab in enumerate(labs):
        ang = math.radians(-90 + i * 120); x, y = cx + 300 * math.cos(ang), cy + 300 * math.sin(ang)
        a = int(255 * ease((t - 0.8 - 0.8 * i) / 0.4)); d.text((x, y), lab, font=SM, fill=CREAM + (a,), anchor="mm")
    ang = t * 2.2; x, y = cx + 220 * math.cos(ang), cy + 220 * math.sin(ang)
    d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=GOLD + (255,), outline=(150, 110, 40, 255), width=4); d.text((x, y), "$", font=MID, fill=(110, 70, 20, 255), anchor="mm")
    shop(d, cx, cy + 60, 0.9, (200, 160, 100), 255)
def factors(d, t):
    for i, (lab, col) in enumerate((("CLIMA", (170, 215, 255)), ("COMERCIO CON OTROS PAÍSES", GOLD), ("INTERMEDIARIOS", RED))):
        k = int(255 * ease((t - 0.8 - 1.4 * i) / 0.4)); y = 1000 + i * 120
        d.rounded_rectangle([160, y - 45, W - 160, y + 45], radius=20, fill=(30, 20, 14, int(k * 0.9)), outline=col + (k,), width=4)
        d.text((W / 2, y), lab, font=LAB, fill=col + (k,), anchor="mm")

SHOTS = [(0.0, 5.6, "hook", "cerrada", (1.08, 0, 0)), (5.6, 11.5, "c_15mil", None, None), (11.5, 17.6, "c_40", None, None),
         (17.6, 19.5, "img", "calle", (1.10, 1, 0)), (19.5, 24.0, "c_inf", None, None), (24.0, 32.6, "img", "cadena", (1.08, -1, 0)),
         (32.6, 38.6, "c_ieps", None, None), (38.6, 43.3, "c_sat", None, None), (43.3, 46.1, "img", "mostrador", (1.08, 0, 1)),
         (46.1, 49.9, "c_flojera", None, None), (49.9, 53.6, "img", "madrugada", (1.10, 1, 0)), (53.6, 61.9, "c_reparto", None, None),
         (61.9, 65.8, "c_divers", None, None), (65.8, 78.2, "c_ley", None, None), (78.2, 87.1, "c_dinero", None, None),
         (87.1, 89.4, "img", "calle", (1.25, -1, 0)), (89.4, END, "end", "cerrada", None)]
TAGS = [(17.7, 19.4, "¿POR QUÉ?"), (24.1, 30.6, "CADENAS DE DESCUENTO: CIENTOS DE TIENDAS AL AÑO"), (30.7, 32.5, "MARCAS PROPIAS +20.5 % EN UN AÑO"),
        (43.4, 46.0, "¿DÓNDE HACES TUS COMPRAS?"), (50.0, 53.5, "PRIMERO EN ABRIR, ÚLTIMO EN CERRAR"), (87.2, 89.3, "SIN TIENDITA NO HAY BARRIO")]
KEYS = {"siempre.", "quince", "mil", "cuarenta", "ciento", "menos.", "inflación:", "descuento,", "baratas.", "refrescos", "cigarros,", "saturación:", "esquina", "flojera.", "abrir", "cerrar.", "clientes.", "diversificarnos,", "ley", "nacional", "municipio…", "siempre.", "aquí.", "barrio.", "colonia?"}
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
            d.text((W / 2, 300), "Cada vez más tienditas", font=HOOK2, fill=CREAM, anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4))
            d.text((W / 2, 430), "BAJAN LA CORTINA", font=HOOK, fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
            d.text((W / 2, 550), "PARA SIEMPRE", font=HOOK, fill=RED, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
    elif kind == "c_15mil": im = card(tt, n, "calle", "TIENDAS DE ABARROTES", "-15 MIL", RED, ["entre 2014 y 2019", "de 588,939 a 574,141 tiendas"], "Fuente: INEGI, Censos Económicos 2014 y 2019")
    elif kind == "c_40": im = card(tt, n, "mostrador", "VENTAS DE LAS TIENDITAS", "-40 %", RED, ["primera mitad de 2026", "7 de cada 10 sienten que podrían cerrar"], "Fuente: ANPEC, Pulso de la tienda de barrio (2025 y 2026)")
    elif kind == "c_inf": im = card(tt, n, "calle", "1 · LA INFLACIÓN", "$↓", GOLD, ["la gente tiene menos dinero", "y compra menos"], "")
    elif kind == "c_ieps": im = card(tt, n, "mostrador", "3 · MÁS IMPUESTO (IEPS 2026)", "IEPS", RED, ["a refrescos y cigarros:", "mucho de lo que vende una tiendita"], "Fuente: ANPEC")
    elif kind == "c_sat": im = card(tt, n, "calle", "4 · LA SATURACIÓN", "", GOLD, [], "", saturacion)
    elif kind == "c_flojera": im = card(tt, n, "madrugada", "LO QUE CASI NADIE DICE", "NO ES FLOJERA", (150, 210, 150), [], "")
    elif kind == "c_reparto": im = card(tt, n, "calle", "NOS REPARTIMOS A LOS MISMOS CLIENTES", "", GOLD, [], "", reparto)
    elif kind == "c_divers": im = card(tt, n, "calle", "DIVERSIFÍCATE: ¿QUÉ LE FALTA A TU COLONIA?", "", GOLD, [], "", diversifica)
    elif kind == "c_ley": im = card(tt, n, "cadena", "¿QUIÉN PONE LAS REGLAS?", "NO HAY", RED, ["ley nacional que limite cuántas tiendas grandes", "pueden abrir en un barrio", "", "Depende de los permisos de cada municipio"], "")
    elif kind == "c_dinero": im = card(tt, n, "calle", "CUANDO COMPRAS CERCA, EL DINERO SE QUEDA AQUÍ", "", GOLD, [], "", dinero)
    else:
        im = grade(kb(BL[arg], u, 1.05), n, False); d = ImageDraw.Draw(im); k = int(255 * ease(tt / 0.5))
        for j, line in enumerate(["¿Cuántas tienditas", "han cerrado", "en tu colonia?"]): d.text((W / 2, 800 + 90 * j), line, font=SERIF, fill=CREAM + (k,), anchor="mm")
        k2 = int(255 * ease((tt - 1.0) / 0.6)); d.line([(W / 2 - 160, 1100), (W / 2 + 160, 1100)], fill=GOLD + (k2,), width=3)
        d.text((W / 2, 1170), "Sin tiendita no hay barrio.", font=Q, fill=GOLD + (k2,), anchor="mm")
        d.text((W / 2, 1240), "Economía del barrio", font=SRC, fill=SOFT + (k2,), anchor="mm")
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
