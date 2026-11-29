"""Economía del campo #2: '¿Por qué no llegó el jitomate?' — real market photos, AI images, maps, cards, captions."""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
J, FD = sys.argv[1:3]
sys.path.insert(0, J)
from mxmap import MxMap
W, H, FPS = 1080, 1920, 30
END = 98.0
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
PH = {k: load(f"{J}/fotos/{k}.png") for k in "cajas_jitomate pasillo_cajas pasillo_vacio pasillo_vacio2 diableros camionetas".split()}
IA = {k: load(f"{J}/ia/{k}.png") for k in "helada invernadero insumos fonda".split()}
OT = {"verdes": load(f"{J}/../precio/verdes.png"), "valle": load(f"{J}/../precio/valle.png")}
IMG = {**PH, **IA, **OT}
def blurred(k, dark=0.6): return Image.blend(IMG[k].filter(ImageFilter.GaussianBlur(18)), Image.new("RGB", IMG[k].size, (12, 7, 4)), dark)
BL = {k: blurred(k) for k in ("cajas_jitomate", "pasillo_vacio", "helada", "camionetas", "valle")}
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
MX = MxMap(W, H, FD, f"{J}/../geo/mx.json")

def card(t, n, bg, top, big, bigcol, sub, src, extra=None):
    im = grade(kb(BL[bg], t / 6, 1.04), n, False); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * ease(t / 0.35)); u = 1 + 0.08 * (1 - ease(t / 0.3))
    d.text((W / 2, 560), top, font=MID, fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 790), big, font=F("Anton-Regular.ttf", int(200 * u)), fill=bigcol + (a,), anchor="mm")
    b = int(255 * ease((t - 0.6) / 0.4))
    for j, s in enumerate(sub): d.text((W / 2, 980 + 70 * j), s, font=LAB, fill=CREAM + (b,), anchor="mm")
    if extra: extra(d, t)
    d.text((W / 2, 1880), src, font=SRC, fill=SOFT + (200,), anchor="mm"); im.alpha_composite(lay); return im

def factors(d, t):
    for i, (lab, col) in enumerate((("CLIMA", (170, 215, 255)), ("COMERCIO CON OTROS PAÍSES", GOLD), ("INTERMEDIARIOS", RED))):
        k = int(255 * ease((t - 0.8 - 1.4 * i) / 0.4)); y = 1000 + i * 120
        d.rounded_rectangle([160, y - 45, W - 160, y + 45], radius=20, fill=(30, 20, 14, int(k * 0.9)), outline=col + (k,), width=4)
        d.text((W / 2, y), lab, font=LAB, fill=col + (k,), anchor="mm")

# (t0, t1, kind, arg, move)
SHOTS = [(0.0, 3.6, "hook", "cajas_jitomate", (1.08, 0, 0)), (3.6, 4.7, "img", "pasillo_vacio", (1.10, 1, 0)), (4.7, 7.0, "img", "pasillo_cajas", (1.08, -1, 0)),
         (7.0, 8.9, "img", "invernadero", (1.10, 0, 1)), (8.9, 14.5, "map_salida", None, None), (14.5, 18.6, "img", "camionetas", (1.08, 1, 0)),
         (18.6, 22.4, "img", "pasillo_vacio2", (1.10, -1, 0)), (22.4, 25.3, "img", "diableros", (1.08, 0, 0)), (25.3, 28.3, "precio", None, None),
         (28.3, 36.4, "map_sin", None, None), (36.4, 41.3, "superficie", None, None), (41.3, 48.6, "arancel", None, None),
         (48.6, 57.9, "img", "insumos", (1.10, 1, 0)), (57.9, 64.7, "nadie", None, None), (64.7, 68.5, "img", "helada", (1.10, 0, 1)),
         (68.5, 74.6, "mueven", None, None), (74.6, 81.6, "img", "fonda", (1.08, -1, 0)), (81.6, 86.5, "img", "verdes", (1.10, 1, 0)),
         (86.5, 92.3, "img", "cajas_jitomate", (1.25, 0, 1)), (92.3, END, "end", "valle", None)]
TAGS = [(4.8, 6.9, "PLAZA DE OAXACA · 29 NOV"), (7.1, 8.8, "DIRECTO A LOS INVERNADEROS"), (14.6, 18.5, "SE VA A DONDE LE PAGAN MÁS"),
        (18.7, 22.3, "AQUÍ LLEGA MENOS… Y EL PRECIO SUBE"), (22.5, 25.2, "¿EN CUÁNTO TE SALIÓ EL KILO?"),
        (49.0, 51.4, "SEMILLA"), (51.4, 52.6, "FERTILIZANTE"), (52.6, 53.2, "DIÉSEL"), (53.2, 57.8, "MANO DE OBRA"),
        (64.8, 68.4, "PERDIÓ SU COSECHA: NO TIENE QUÉ VENDER"), (74.7, 77.4, "SITUACIÓN COMPLICADA"), (77.5, 81.5, "NOS PEGA A TODOS"),
        (81.7, 86.4, "CON EL CAFÉ PASA LO MISMO"), (86.6, 90.1, "CÓMPRALE DIRECTO AL QUE PRODUCE"), (90.2, 92.2, "SIN CAMPO NO HAY COMIDA")]
KEYS = {"jitomate.", "1,400", "1,700", "pesos.", "más.", "sube.", "kilo", "Sinaloa,", "heladas,", "lluvias", "sequía.", "30", "17", "%", "arancel",
        "insumos:", "ganando", "helada", "intermediarios…", "complicada.", "todos:", "arábica", "directo", "comida.", "invernaderos"}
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
            d.text((W / 2, 300), "Hoy en la plaza de Oaxaca", font=HOOK2, fill=CREAM, anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4))
            d.text((W / 2, 430), "NO LLEGÓ", font=HOOK, fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
            d.text((W / 2, 550), "EL JITOMATE", font=HOOK, fill=RED, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
    elif kind == "map_salida": im = MX.salida(tt)
    elif kind == "map_sin": im = MX.sinaloa(tt)
    elif kind == "precio": im = card(tt, n, "cajas_jitomate", "EL JITOMATE SUBIÓ", "+43.9 %", RED, ["en un año (octubre 2026)", "CDMX: 58 a 78 pesos el kilo (nov)"], "Fuente: INEGI vía UnoTV; SNIIM vía Sol de México")
    elif kind == "superficie": im = card(tt, n, "helada", "SE SEMBRÓ MENOS", "-30 %", (170, 215, 255), ["de superficie en Sinaloa", "(entre 20 y 30 %)"], "Fuente: CAADES vía El CEO y El Financiero")
    elif kind == "arancel": im = card(tt, n, "camionetas", "ARANCEL DE EE. UU.", "17 %", GOLD, ["al jitomate mexicano", "desde julio de 2025"], "Fuente: N+, UnoTV, Expansión")
    elif kind == "nadie": im = card(tt, n, "pasillo_vacio", "LO QUE CASI NADIE DICE", "NO", RED, ["precio alto NO significa", "más ganancia para el productor"], "")
    elif kind == "mueven": im = card(tt, n, "camionetas", "EL PRECIO LO MUEVEN", "", GOLD, [], "", factors)
    else:
        im = grade(kb(BL[arg], u, 1.05), n, False); d = ImageDraw.Draw(im); k = int(255 * ease(tt / 0.5))
        for j, line in enumerate(["¿Qué alimento has notado", "que subió más", "en tu casa?"]): d.text((W / 2, 800 + 90 * j), line, font=SERIF, fill=CREAM + (k,), anchor="mm")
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
