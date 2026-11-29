"""Economía del café #1: '¿Por qué México compra café si lo produce?' — photos (real + AI), charts, map, captions."""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
E, FD, PH = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
END = 79.0
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (232, 96, 80); DARK = (34, 20, 10)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
HOOK = F("Anton-Regular.ttf", 104); HOOK2 = F("LilitaOne-Regular.ttf", 76); BIG = F("Anton-Regular.ttf", 96)
MID = F("Anton-Regular.ttf", 66); LAB = F("Oswald.ttf", 44, 600); SRC = F("Oswald.ttf", 28, 400)
CAP = F("LilitaOne-Regular.ttf", 70); STK = F("Anton-Regular.ttf", 70); SERIF = F("PlayfairDisplay.ttf", 60, 600); Q = F("Oswald.ttf", 52, 500)

def load(path, extra=1.12):
    im = Image.open(path).convert("RGB")
    sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
def load_any(path):
    """Portrait photos fill the frame; wide ones go in a band over a blurred copy of themselves."""
    im = Image.open(path).convert("RGB")
    if im.width / im.height < 1.0: return load(path)
    bg = im.resize((int(im.width * (H * 1.12) / im.height), int(H * 1.12)), Image.LANCZOS)
    bg = bg.crop(((bg.width - int(W * 1.12)) // 2, 0, (bg.width + int(W * 1.12)) // 2, bg.height)).filter(ImageFilter.GaussianBlur(22))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (12, 7, 4)), 0.35)
    fw = int(W * 1.12 * 1.35); fg = im.resize((fw, int(im.height * fw / im.width)), Image.LANCZOS)
    fg = fg.crop(((fw - int(W * 1.12)) // 2, 0, (fw + int(W * 1.12)) // 2, fg.height))
    bg.paste(fg, (0, (bg.height - fg.height) // 2))
    return bg
IA = {k: load(f"{E}/ia/{k}.png") for k in "puerto robusta frasco fabrica tazas costales moliendo mercado".split()}
NEW = sys.argv[5] if len(sys.argv) > 5 else f"{E}/../fotos_nuevas"
RE = {k: load_any(f"{NEW}/{k}.png") for k in "carretera pueblo cafetal_nuevo surcos_pinos plantita cafetal_senor sendero secado_malla".split()}
IMG = {**IA, **RE}
BLUR = {k: Image.blend(IMG[k].filter(ImageFilter.GaussianBlur(16)), Image.new("RGB", IMG[k].size, (12, 7, 4)), 0.62) for k in ("pueblo", "cafetal_senor")}

def kb(img, u, z1=1.08, px=0, py=0):
    z = 1 + (z1 - 1) * ease(u)
    vw, vh = img.width / 1.12 / z, img.height / 1.12 / z
    cx = img.width / 2 + px * (img.width - vw) / 2 * (ease(u) - 0.5) * 0.9
    cy = img.height / 2 + py * (img.height - vh) / 2 * (ease(u) - 0.5) * 0.9
    return img.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR)

# unified look: warm grade, vignette, bottom/top shade, film grain (so AI and real photos match)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.5 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2), 0.4, 1)
SH = (VIG * (1 - (np.clip((yy - 1200) / 520, 0, 1) * 0.7 + np.clip((460 - yy) / 460, 0, 1) * 0.5)))[..., None]
WARM = np.array([1.04, 1.0, 0.93], np.float32)
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 7, (H, W, 1)).astype(np.float32) for _ in range(6)]
def grade(im, n, shade=True):
    a = np.asarray(im, np.float32)
    a = a * WARM * (SH if shade else VIG[..., None]) + GRAIN[n % 6]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")

# ---------- charts / map ----------
def bars_hook(t, n):
    im = grade(kb(BLUR["pueblo"], t / 7.5, 1.05), n, False)
    d = ImageDraw.Draw(im)
    for i, (lab, v, col, t0) in enumerate((("PRODUCE", 4.1, GOLD, 0.0), ("IMPORTA", 2.5, RED, 4.4))):
        k = ease((t - t0) / 0.8); y = 760 + i * 240
        d.text((120, y - 50), lab, font=LAB, fill=CREAM + (int(255 * ease((t - t0) / 0.3)),), anchor="lm")
        L = 700 * (v / 4.1) * k
        d.rounded_rectangle([120, y, 120 + max(L, 6), y + 110], radius=14, fill=col + (int(255 * ease((t - t0) / 0.3)),))
        if k > 0.05: d.text((140 + L, y + 55), f"{v * k:.1f} M", font=MID, fill=CREAM, anchor="lm")
    d.text((W / 2, 1265), "millones de sacos de 60 kg · 2026", font=SRC, fill=SOFT, anchor="mm")
    return im

def donut(im, t, a0, pct, lab1, lab2, cy=980):
    k = ease(t / 1.0); d = ImageDraw.Draw(im)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    r = 250; box = [W / 2 - r, cy - r, W / 2 + r, cy + r]
    dl.ellipse([box[0] - 30, box[1] - 30, box[2] + 30, box[3] + 30], fill=(12, 7, 4, int(170 * ease(t / 0.4))))
    dl.pieslice(box, -90, -90 + 360 * pct / 100 * k, fill=GOLD + (255,))
    dl.pieslice(box, -90 + 360 * pct / 100 * k, 270, fill=(120, 80, 50, int(255 * ease(t / 0.4))))
    dl.ellipse([W / 2 - 150, cy - 150, W / 2 + 150, cy + 150], fill=(22, 13, 8, 255 if t > 0.05 else 0))
    a = int(255 * ease((t - 0.6) / 0.4))
    dl.text((W / 2, cy - 25), f"{pct} %", font=BIG, fill=GOLD + (a,), anchor="mm")
    dl.text((W / 2, cy + 55), lab1, font=LAB, fill=CREAM + (a,), anchor="mm")
    dl.text((W / 2, cy + r + 75), lab2, font=LAB, fill=SOFT + (a,), anchor="mm")
    im.alpha_composite(lay)

def split_bar(im, t, cy=900):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * ease(t / 0.4)); k = ease(t / 1.0)
    d.rounded_rectangle([70, cy - 170, W - 70, cy + 200], radius=26, fill=(14, 8, 4, int(200 * ease(t / 0.4))))
    d.text((W / 2, cy - 115), "LO QUE TOMAMOS EN MÉXICO", font=LAB, fill=CREAM + (a,), anchor="mm")
    x0, x1 = 120, W - 120; xm = x0 + (x1 - x0) * 0.56 * k
    d.rectangle([x0, cy - 50, xm, cy + 50], fill=RED + (a,))
    d.rectangle([xm, cy - 50, x0 + (x1 - x0) * k, cy + 50], fill=GOLD + (a,))
    b = int(255 * ease((t - 0.9) / 0.4))
    d.text((x0, cy + 110), "56 % SOLUBLE (frasco)", font=LAB, fill=RED + (b,), anchor="lm")
    d.text((x1, cy + 160), "44 % de grano", font=LAB, fill=GOLD + (b,), anchor="rm")
    im.alpha_composite(lay)

def line_grano(t, n):
    im = grade(kb(BLUR["cafetal_senor"], t / 10, 1.04), n, False); d = ImageDraw.Draw(im)
    d.text((W / 2, 300), "CAFÉ DE GRANO QUE SE TOMA", font=MID, fill=CREAM, anchor="mm")
    d.text((W / 2, 380), "EN MÉXICO", font=MID, fill=GOLD, anchor="mm")
    d.text((W / 2, 445), "miles de sacos de 60 kg · tostado y molido", font=SRC, fill=SOFT, anchor="mm")
    pts = {int(k): v for k, v in json.load(open(f"{E}/grano.json")).items()}
    x0, x1, y0, y1 = 150, W - 130, 1250, 600
    X = lambda y: x0 + (x1 - x0) * (y - 2000) / 26; Y = lambda v: y0 - (y0 - y1) * v / 1600
    for v in (0, 500, 1000, 1500):
        d.line([(x0, Y(v)), (x1, Y(v))], fill=(80, 58, 40), width=2); d.text((x0 - 12, Y(v)), f"{v:,}", font=SRC, fill=SOFT, anchor="rm")
    prog = ease((t - 0.6) / 6.0); last = 2000 + 26 * prog
    ys = sorted(pts); seg = []
    for i, y in enumerate(ys):
        if y <= last: seg.append((X(y), Y(pts[y])))
        elif i and ys[i - 1] < last:
            u = (last - ys[i - 1]) / (y - ys[i - 1]); seg.append((X(last), Y(pts[ys[i - 1]] * (1 - u) + pts[y] * u))); break
    if len(seg) > 1: d.line(seg, fill=GOLD, width=10, joint="curve")
    if seg: d.ellipse([seg[-1][0] - 14, seg[-1][1] - 14, seg[-1][0] + 14, seg[-1][1] + 14], fill=GOLD)
    d.text((X(2000), Y(pts[2000]) + 50), f"{pts[2000]:,.0f} (2000)", font=LAB, fill=CREAM, anchor="lm")
    if prog > 0.97: d.text((X(2026), Y(1420) - 60), f"{pts[2026]:,.0f} (2026)", font=LAB, fill=GOLD, anchor="rm")
    for y in (2000, 2010, 2020, 2026): d.text((X(y), y0 + 35), str(y), font=SRC, fill=SOFT, anchor="mm")
    k = ease((t - 8.7) / 0.4)
    if k > 0: sticker(im, "MÁS DEL TRIPLE", k, 1360)
    d = ImageDraw.Draw(im); d.text((W / 2, 1880), "Fuente: USDA FAS · base PSD (2026)", font=SRC, fill=SOFT, anchor="mm")
    return im

WORLD = json.load(open(f"{E}/../olla/data/world.geojson"))["features"]
MX0, MY0, MS = 0, 560, W / 360.0
def wpt(lon, lat): return ((lon + 180) * MS, MY0 + (90 - lat) * MS)
_base = Image.new("RGBA", (W, H), (20, 13, 9, 255)); _d = ImageDraw.Draw(_base)
for f in WORLD:
    g = f["geometry"]; ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for p in ps: _d.polygon([wpt(lo, la) for lo, la in p[0]], fill=(110, 76, 48), outline=(150, 108, 70))
MAPBASE = _base
MEX, BRA, VNM = (-99, 20), (-48, -12), (106, 14)
def arc(a, b, bulge, n=60):
    (x0, y0), (x1, y1) = wpt(*a), wpt(*b); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dist = math.hypot(x1 - x0, y1 - y0); cx, cy = mx, my - dist * bulge
    return [((1 - s) ** 2 * x0 + 2 * (1 - s) * s * cx + s * s * x1, (1 - s) ** 2 * y0 + 2 * (1 - s) * s * cy + s * s * y1) for s in [i / n for i in range(n + 1)]]
def map_frame(t, mode):
    im = MAPBASE.copy(); d = ImageDraw.Draw(im)
    z = 1 + 0.05 * ease(t / 4)
    if mode == "in":
        d.text((W / 2, 330), "LO QUE ENTRA", font=MID, fill=RED, anchor="mm")
        d.text((W / 2, 410), "café robusta para soluble", font=LAB, fill=CREAM, anchor="mm")
        routes = [(arc(BRA, MEX, 0.25), RED, "BRASIL", BRA), (arc(VNM, (-92, 17), 0.35), RED, "VIETNAM", VNM)]
    else:
        d.text((W / 2, 330), "LO QUE SALE", font=MID, fill=GOLD, anchor="mm")
        d.text((W / 2, 410), "1.6 M de sacos de soluble · 1.7 M de grano", font=LAB, fill=CREAM, anchor="mm")
        routes = [(arc(MEX, (-80, 42), 0.25), GOLD, "", None), (arc(MEX, (5, 48), 0.25), GOLD, "", None), (arc(MEX, (135, 37), 0.3), GOLD, "", None)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for i, (pts, col, lab, org) in enumerate(routes):
        p = ease((t - 0.3 - 0.4 * i) / 1.2); nn = max(2, int(len(pts) * p))
        if p > 0: dl.line(pts[:nn], fill=col + (255,), width=7, joint="curve")
        if lab: dl.text((wpt(*org)[0], wpt(*org)[1] + 40), lab, font=LAB, fill=CREAM + (int(255 * ease(t / 0.5)),), anchor="mm", stroke_width=4, stroke_fill=(20, 10, 4, 255))
    mx, my = wpt(*MEX); pr = 18 + 6 * math.sin(t * 6)
    dl.ellipse([mx - pr, my - pr, mx + pr, my + pr], fill=(206, 90, 40, 255), outline=CREAM + (255,), width=4)
    dl.text((mx, my - 52), "MÉXICO", font=LAB, fill=GOLD + (255,), anchor="mm", stroke_width=4, stroke_fill=(20, 10, 4, 255))
    im.alpha_composite(lay)
    dd = ImageDraw.Draw(im); dd.text((W / 2, 1880), "Fuente: USDA FAS (2026); proveedores: IndexBox, NV Noticias", font=SRC, fill=SOFT, anchor="mm")
    if z > 1:
        w2, h2 = int(W / z), int(H / z); im = im.crop(((W - w2) // 2, (H - h2) // 2, (W + w2) // 2, (H + h2) // 2)).resize((W, H))
    return im

def sticker(im, text, k, y=380, font=None):
    font = font or STK
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t_, r, b = d0.textbbox((0, 0), text, font=font)
    s = Image.new("RGBA", (r - l + 70, b - t_ + 44), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=22, fill=CREAM + (255,)); ds.text((35 - l, 22 - t_), text, font=font, fill=DARK)
    s = s.rotate(-2, resample=Image.BICUBIC, expand=True); s.putalpha(s.getchannel("A").point(lambda p: int(p * k)))
    im.alpha_composite(s, (int((W - s.width) / 2), int(y - 30 * (1 - k))))

# ---------- timeline ----------
# (t0, t1, kind, arg, move)
SHOTS = [(0.0, 7.5, "hook", None, None), (7.5, 10.15, "img", "puerto", (1.08, 1, 0)), (10.15, 14.5, "img", "surcos_pinos", (1.07, 0, -1)),
         (14.5, 17.4, "img", "pueblo", (1.10, 1, 0)), (17.4, 20.7, "img", "robusta", (1.10, -1, 0)), (20.7, 24.0, "img", "frasco", (1.07, 0, 1)),
         (24.0, 27.0, "img", "tazas", (1.10, -1, 0)), (27.0, 29.9, "img", "fabrica", (1.10, 0, 0)), (29.9, 31.6, "map", "in", None),
         (31.6, 35.1, "img", "moliendo", (1.08, 1, 0)), (35.1, 39.4, "map", "out", None), (39.4, 42.5, "img", "carretera", (1.12, 0, 0)),
         (42.5, 46.0, "img", "costales", (1.08, -1, 0)), (46.0, 49.3, "img", "secado_malla", (1.10, 1, 0)), (49.3, 51.1, "img", "plantita", (1.10, 0, -1)),
         (51.1, 61.0, "line", None, None), (61.0, 63.6, "img", "cafetal_nuevo", (1.10, -1, 0)), (63.6, 66.1, "img", "cafetal_senor", (1.08, 1, 0)),
         (66.1, 70.5, "img", "mercado", (1.08, 1, 0)), (70.5, 72.8, "img", "sendero", (1.10, 0, 1)), (72.8, END, "end", "surcos_pinos", None)]
TAGS = [(17.6, 20.6, "ROBUSTA · 560 MIL SACOS"), (27.1, 29.8, "EL SOLUBLE SE HACE CON ROBUSTA"), (39.5, 42.4, "SE VA AL EXTRANJERO"), (42.6, 45.9, "1.7 M DE SACOS DE GRANO SE VAN"),
        (46.1, 49.2, "EL ARÁBICA DE LA SIERRA"), (49.4, 51.0, "ALGO ESTÁ CAMBIANDO"), (61.1, 66.0, "MÁS DEMANDA PARA EL ARÁBICA MEXICANO"), (66.3, 70.4, "COMPRA DIRECTO AL QUE LO CULTIVA"),
        (70.6, 72.7, "SIN CAMPO NO HAY COMIDA")]
IA_KEYS = set(IA)

KEYS = {"4", "2.5", "86", "arábica,", "robusta", "robusta.", "soluble,", "soluble", "frasco", "grano?", "1.6", "1.7", "430", "1.4", "triple.", "directo", "campo.", "comida.", "afuera", "afuera.", "error.", "altura,", "montañas.", "va."}
WORDS = [(w["text"], w["start"], w["end"]) for w in json.load(open(f"{E}/words.json"))["words"] if w.get("type", "word") == "word" and not w["text"].startswith("[")]
CAPS, cur = [], []
for k, (w, s, e) in enumerate(WORDS):
    cur.append((w, s, e)); gap = WORDS[k + 1][1] - e if k + 1 < len(WORDS) else 9
    if len(cur) >= 4 or w[-1] in ",.…?:" or gap > 0.45: CAPS.append(cur); cur = []
if cur: CAPS.append(cur)
def caption(im, t):
    for i, c in enumerate(CAPS):
        a, b = c[0][1], c[-1][2]; nxt = CAPS[i + 1][0][1] if i + 1 < len(CAPS) else b + 0.6
        if not (a - 0.05 <= t < min(nxt, b + 0.6)): continue
        d = ImageDraw.Draw(im); ws = [w for w, _, _ in c]; wd = [d.textlength(w, font=CAP) for w in ws]; gap = 20
        lines, ln, cw = [], [], 0
        for k2, x in enumerate(wd):
            if ln and cw + gap + x > 940: lines.append(ln); ln, cw = [], 0
            ln.append(k2); cw += (gap if cw else 0) + x
        lines.append(ln); y = 1530 - (len(lines) - 1) * 44
        for ln in lines:
            x = (W - (sum(wd[k2] for k2 in ln) + gap * (len(ln) - 1))) / 2
            for k2 in ln:
                w, s, _ = c[k2]
                if t >= s - 0.05:
                    u = ease((t - s + 0.05) / 0.12); col = GOLD if w in KEYS or w.strip("¿?.,…:") in KEYS else CREAM
                    d.text((x, y + int(10 * (1 - u))), w, font=CAP, fill=col + (int(255 * u),), stroke_width=6, stroke_fill=(20, 10, 4, int(230 * u)))
                x += wd[k2] + gap
            y += 86
        break

def frame(t, n):
    for i, (a, b, kind, arg, mv) in enumerate(SHOTS):
        if a <= t < b: break
    u = (t - a) / (b - a)
    if kind == "hook":
        im = bars_hook(t, n); d = ImageDraw.Draw(im)
        d.text((W / 2, 300), "¿Por qué México", font=HOOK2, fill=CREAM, anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4))
        d.text((W / 2, 420), "COMPRA CAFÉ", font=HOOK, fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4))
        d.text((W / 2, 530), "si lo produce?", font=HOOK2, fill=CREAM, anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4))
    elif kind == "img":
        z, px, py = mv
        if int((t - a) / 1.8) % 2 == 1: z, px = z * 1.14, (-px if px else 1)
        im = grade(kb(IMG[arg], u, z, px, py), n)
        if i > 0 and SHOTS[i - 1][2] == "img" and t - a < 0.3:
            pa, pb, _, parg, pmv = SHOTS[i - 1]
            prev = grade(kb(IMG[parg], (t - pa) / (pb - pa), *pmv), n); im = Image.blend(prev, im, ease((t - a) / 0.3))
        if arg == "surcos_pinos" and a < 12: donut(im, t - 12.1, 0, 86, "ARÁBICA", "lo que cultivamos")
        if arg == "frasco": split_bar(im, t - 22.5)
        pass
    elif kind == "map": im = map_frame(t - a, arg)
    elif kind == "line": im = line_grano(t - a, n)
    else:
        im = grade(kb(IMG[arg], u, 1.06), n, False); im.alpha_composite(Image.new("RGBA", (W, H), (12, 7, 4, int(170 * ease((t - a) / 0.6)))))
        d = ImageDraw.Draw(im); k = int(255 * ease((t - a - 0.2) / 0.5))
        for j, line in enumerate(["¿Desde cuándo tomas", "café de grano…", "o todavía no lo pruebas?"]):
            d.text((W / 2, 800 + 90 * j), line, font=SERIF, fill=CREAM + (k,), anchor="mm")
        k2 = int(255 * ease((t - a - 1.4) / 0.6)); d.line([(W / 2 - 160, 1100), (W / 2 + 160, 1100)], fill=GOLD + (k2,), width=3)
        d.text((W / 2, 1170), "Sin campo no hay comida.", font=Q, fill=GOLD + (k2,), anchor="mm")
        d.text((W / 2, 1880), "Datos: USDA FAS, base PSD (2026)", font=SRC, fill=SOFT + (k2,), anchor="mm")
    if kind == "img" and arg == "moliendo":
        sticker(im, "¿DE FRASCO O DE GRANO?", ease((t - 31.7) / 0.4), 420)
    for a2, b2, text in TAGS:
        if a2 <= t < b2:
            k = ease((t - a2) / 0.3) * (1 - ease((t - (b2 - 0.25)) / 0.25)); sticker(im, text, k, 380, STK if len(text) < 24 else F("Anton-Regular.ttf", 54))
    if kind != "end": caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 4:
        for ts in sys.argv[4].split(","): frame(float(ts), 0).save(f"{E}/p_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)): o.write(frame(n / FPS, n).tobytes())
