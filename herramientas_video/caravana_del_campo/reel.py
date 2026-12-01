"""La Caravana del Campo: reel narrado (voz El Faraón), escenas IA + tomas reales del cafetal."""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
J, FD, REAL = sys.argv[1:4]          # carpeta de trabajo, fuentes, tomas reales
W, H, FPS = 1080, 1920, 30
OFF = 0.3                            # la voz empieza en 0.3 s
END = 120.6
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (232, 96, 80); DARK = (34, 20, 10); GREEN = (160, 214, 140)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
HOOK = F("Anton-Regular.ttf", 112); HOOK2 = F("LilitaOne-Regular.ttf", 70); MID = F("Anton-Regular.ttf", 66)
LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400); CAP = F("LilitaOne-Regular.ttf", 70); STK = F("Anton-Regular.ttf", 62)
SERIF = F("PlayfairDisplay.ttf", 62, 600); Q = F("Oswald.ttf", 50, 500)

def load(path, extra=1.12):
    im = Image.open(path).convert("RGB"); sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
PH = "p01_luces_pueblo p02_manos_semilla p03_mesa_familia p04_milpa_amanecer p06_huacal_sin_etiqueta p07_familia_campo p08_sierra_niebla p09_roya_hoja p10_campesino_cansado p11_tianguis p12_cooperativa p13_plaza_fiesta k9_sombreros_final".split()
IMG = {k: load(f"{J}/{k}.png") for k in PH}
def blurred(k, dark=0.62): return Image.blend(IMG[k].filter(ImageFilter.GaussianBlur(18)), Image.new("RGB", IMG[k].size, (12, 7, 4)), dark)
BL = {k: blurred(k) for k in ("p09_roya_hoja", "p08_sierra_niebla", "p10_campesino_cansado", "k9_sombreros_final", "p02_manos_semilla")}
def kb(img, u, z1=1.08, px=0, py=0):
    z = 1 + (z1 - 1) * ease(u); vw, vh = img.width / 1.12 / z, img.height / 1.12 / z
    cx = img.width / 2 + px * (img.width - vw) / 2 * (ease(u) - 0.5) * 0.9; cy = img.height / 2 + py * (img.height - vh) / 2 * (ease(u) - 0.5) * 0.9
    return img.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.5 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2), 0.4, 1)
SH = (VIG * (1 - (np.clip((yy - 1250) / 520, 0, 1) * 0.65 + np.clip((420 - yy) / 420, 0, 1) * 0.45)))[..., None]
WARM = np.array([1.04, 1.0, 0.93], np.float32); rng = np.random.default_rng(5)
GRAIN = [rng.normal(0, 6, (H, W, 1)).astype(np.float32) for _ in range(6)]
def grade(im, n, shade=True):
    a = np.asarray(im, np.float32) * WARM * (SH if shade else VIG[..., None]) + GRAIN[n % 6]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")

class Clip:
    """Lee un video en orden, escalado a 1080x1920; si la toma dura más que el video, lo pasa en cámara lenta."""
    def __init__(self, path, dur):
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
        cd = float(p.stdout.strip()); slow = max(1.0, dur / (cd - 0.05))
        vf = f"setpts={slow:.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None
    def next(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombytes("RGB", (W, H), b)
        return self.last

def sticker(im, text, k, y=380, col=CREAM):
    lines = text.split("|"); font = STK if max(len(x) for x in lines) < 26 else F("Anton-Regular.ttf", 50)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); bb = [d0.textbbox((0, 0), x, font=font) for x in lines]
    lh = max(b - t_ for l, t_, r, b in bb) + 14; wmax = max(r - l for l, t_, r, b in bb)
    s = Image.new("RGBA", (wmax + 70, lh * len(lines) + 30), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=22, fill=col + (255,))
    for j, x in enumerate(lines): ds.text((s.width / 2, 15 + lh * j + lh / 2), x, font=font, fill=DARK, anchor="mm")
    s = s.rotate(-2, resample=Image.BICUBIC, expand=True); s.putalpha(s.getchannel("A").point(lambda p: int(p * k)))
    im.alpha_composite(s, (int((W - s.width) / 2), int(y - 30 * (1 - k))))
def card(t, n, bg, top, big, bigcol, sub, src):
    im = grade(kb(BL[bg], t / 6, 1.04), n, False); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * ease(t / 0.35)); u = 1 + 0.08 * (1 - ease(t / 0.3))
    d.text((W / 2, 560), top, font=(MID if len(top) < 26 else F("Anton-Regular.ttf", max(40, int(1500 / len(top))))), fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 790), big, font=F("Anton-Regular.ttf", int(min(210, 1500 / max(1, len(big))) * u)), fill=bigcol + (a,), anchor="mm")
    b = int(255 * ease((t - 0.6) / 0.4))
    for j, s in enumerate(sub): d.text((W / 2, 990 + 70 * j), s, font=LAB, fill=CREAM + (b,), anchor="mm")
    d.text((W / 2, 1880), src, font=SRC, fill=SOFT + (200,), anchor="mm"); im.alpha_composite(lay); return im

# (inicio, fin, tipo, recurso, movimiento) — tiempos del video final
SHOTS = [
    (0.0, 5.3, "vid", "s01_flor_pina.mp4", None), (5.3, 8.3, "vid", "k2_dron_caravana.mp4", None),
    (8.3, 10.5, "img", "p02_manos_semilla", (1.10, 0, 1)), (10.5, 13.5, "vid", "k5_campesino_madrugada.mp4", None),
    (13.5, 19.9, "img", "p03_mesa_familia", (1.08, 1, 0)), (19.9, 22.8, "vid", "k3_tractor_familia.mp4", None),
    (22.8, 24.4, "img", "p04_milpa_amanecer", (1.10, 1, 0)), (24.4, 26.4, "real", "02_cafetal_bajo_sombra.mp4", None),
    (26.4, 31.4, "img", "p06_huacal_sin_etiqueta", (1.10, 0, 1)), (31.4, 34.1, "img", "p07_familia_campo", (1.08, -1, 0)),
    (34.1, 38.5, "img", "p13_plaza_fiesta", (1.08, 1, 0)), (38.5, 41.0, "img", "p08_sierra_niebla", (1.10, 1, 0)),
    (41.0, 43.7, "real", "04_rama_cargada_madurando.mp4", None), (43.7, 46.5, "vid", "k7_costal_ladera.mp4", None),
    (46.5, 49.5, "vid", "k6_manos_cortando.mp4", None), (49.5, 52.0, "real", "03_ladera_empinada.mp4", None),
    (52.0, 55.6, "real", "01_primeras_cerezas_rojas.mp4", None), (55.6, 60.0, "c_3anos", None, None),
    (60.0, 65.1, "c_jornales", None, None), (65.1, 68.3, "img", "p09_roya_hoja", (1.12, 0, -1)),
    (68.3, 72.4, "c_roya", None, None), (72.4, 77.9, "c_5anos", None, None),
    (77.9, 82.8, "img", "p10_campesino_cansado", (1.12, 0, 0)), (82.8, 86.0, "real", "05_matas_con_cereza_roja.mp4", None),
    (86.0, 89.0, "vid", "k8_mercado_entrega.mp4", None), (89.0, 91.6, "img", "p11_tianguis", (1.10, 0, 1)),
    (91.6, 94.5, "img", "p12_cooperativa", (1.08, 1, 0)), (94.5, 97.5, "vid", "k4_camioneta_frutas.mp4", None),
    (97.5, 100.5, "vid", "k9_sombreros_final.mp4", None), (100.5, 103.8, "img", "p01_luces_pueblo", (1.10, 0, 1)),
    (103.8, END, "end", "k9_sombreros_final", None)]
TAGS = [(26.6, 31.2, "SIN SELLOS DE ADVERTENCIA", GREEN), (43.8, 46.4, "UNO DE LOS TRABAJOS MÁS PESADOS", CREAM),
        (82.9, 85.9, "ES UNA INVITACIÓN", GOLD), (97.6, 100.4, "SIN CAMPO NO HAY COMIDA", GOLD)]
KEYS = {"caravana", "celebra.", "siembran.", "gallo,", "café", "supermercado.", "familia.", "gracias", "pesados.", "mano,", "tres", "años",
        "cuarenta", "ciento", "cincuenta", "roya", "cinco", "perdiendo.", "invitación.", "directo", "siembra,", "comida.", "fiesta...", "frente?"}
WORDS = [(w["w"], w["s"] + OFF, w["e"] + OFF) for w in json.load(open(f"{J}/voz_palabras.json"))]
CAPS, cur = [], []
for k, (w, s, e) in enumerate(WORDS):
    cur.append((w, s, e)); gap = WORDS[k + 1][1] - e if k + 1 < len(WORDS) else 9
    if len(cur) >= 4 or w[-1] in ",.?:" or gap > 0.4: CAPS.append(cur); cur = []
if cur: CAPS.append(cur)
def caption(im, t):
    for i, c in enumerate(CAPS):
        a, b = c[0][1], c[-1][2]; nxt = CAPS[i + 1][0][1] if i + 1 < len(CAPS) else b + 0.6
        if not (a - 0.05 <= t < min(nxt, b + 0.6)): continue
        d = ImageDraw.Draw(im); wd = [d.textlength(w, font=CAP) for w, _, _ in c]; gap = 20; lines, ln, cw = [], [], 0
        for k2, x in enumerate(wd):
            if ln and cw + gap + x > 940: lines.append(ln); ln, cw = [], 0
            ln.append(k2); cw += (gap if cw else 0) + x
        lines.append(ln); y = 1580 - (len(lines) - 1) * 44
        for ln in lines:
            x = (W - (sum(wd[k2] for k2 in ln) + gap * (len(ln) - 1))) / 2
            for k2 in ln:
                w, s, _ = c[k2]
                if t >= s - 0.05:
                    u = ease((t - s + 0.05) / 0.12); col = GOLD if w.lower() in KEYS else CREAM
                    d.text((x, y + int(10 * (1 - u))), w, font=CAP, fill=col + (int(255 * u),), stroke_width=6, stroke_fill=(20, 10, 4, int(230 * u)))
                x += wd[k2] + gap
            y += 86
        break

CLIPS = {}
def get_clip(i):
    if i not in CLIPS:
        a, b, kind, arg, _ = SHOTS[i]
        CLIPS.clear(); CLIPS[i] = Clip(f"{REAL}/{arg}" if kind == "real" else f"{J}/{arg}", b - a)
    return CLIPS[i].next()
PREV = {"im": None}
def frame(t, n):
    for i, (a, b, kind, arg, mv) in enumerate(SHOTS):
        if a <= t < b: break
    u = (t - a) / (b - a); tt = t - a
    if kind in ("vid", "real"):
        im = grade(get_clip(i), n)
    elif kind == "img":
        z, px, py = mv
        if int(tt / 1.8) % 2 == 1: z, px = z * 1.12, (-px if px else 1)
        im = grade(kb(IMG[arg], u, z, px, py), n)
    elif kind == "c_3anos": im = card(tt, n, "p02_manos_semilla", "UNA MATA NUEVA TARDA", "3 AÑOS", GOLD, ["en dar su primera cosecha", "sin saber a cómo se pagará el café"], "Dato agronómico: el café arábica tarda de 2 a 4 años en producir")
    elif kind == "c_jornales": im = card(tt, n, "p08_sierra_niebla", "UNA HECTÁREA DE CAFÉ PIDE", "40 A 150", GOLD, ["días de trabajo al año", "mucho de ese trabajo es familiar y sin paga"], "Fuente: Evaluación de la broca del café en Oaxaca (gob.mx)")
    elif kind == "c_roya": im = card(tt, n, "p09_roya_hoja", "VERACRUZ, COSECHA 2026: LA ROYA SE LLEVÓ", "≈ 40 %", RED, ["de la cosecha, según los productores"], "Fuente: productores de Veracruz, La Aldea de la Información (14 sep 2026)")
    elif kind == "c_5anos": im = card(tt, n, "p10_campesino_cansado", "SI NADA CAMBIA, EL CAFÉ DE VERACRUZ", "5 AÑOS", RED, ["podría desaparecer en ese tiempo,", "advierten los productores"], "Fuente: Hora Cero y El Demócrata (25 ago 2026)")
    else:
        im = grade(kb(BL[arg], u, 1.05), n, False); d = ImageDraw.Draw(im); k = int(255 * ease(tt / 0.5))
        for j, line in enumerate(["Si tú armaras", "la caravana de tu pueblo…", "¿qué producto", "iría al frente?"]):
            d.text((W / 2, 700 + 92 * j), line, font=SERIF, fill=(GOLD if j >= 2 else CREAM) + (k,), anchor="mm")
        k2 = int(255 * ease((tt - 4.5) / 0.8)); d.line([(W / 2 - 160, 1110), (W / 2 + 160, 1110)], fill=GOLD + (k2,), width=3)
        d.text((W / 2, 1180), "Sin campo no hay comida.", font=Q, fill=GOLD + (k2,), anchor="mm")
        d.text((W / 2, 1250), "La Caravana del Campo", font=SRC, fill=SOFT + (k2,), anchor="mm")
        k3 = int(200 * ease((tt - 6) / 0.8))
        d.text((W / 2, 1830), "Escenas recreadas con IA · Tomas reales del cafetal de Roque", font=SRC, fill=SOFT + (k3,), anchor="mm")
    if i > 0 and tt < 0.22 and PREV["im"] is not None:
        im = Image.blend(PREV["last"], im, ease(tt / 0.22))
    if kind != "end" and tt >= 0.22: PREV["last"] = im.copy()
    PREV["im"] = im
    if t < 3.4:   # gancho: texto grande arriba, sin tapar caras
        d = ImageDraw.Draw(im); k = int(255 * ease(t / 0.3) * (1 - ease((t - 3.1) / 0.3)))
        d.text((W / 2, 230), "La caravana que", font=HOOK2, fill=CREAM + (k,), anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4, k))
        d.text((W / 2, 350), "CASI NADIE CELEBRA", font=HOOK, fill=GOLD + (k,), anchor="mm", stroke_width=6, stroke_fill=(20, 10, 4, k))
    for a2, b2, text, col in TAGS:
        if a2 <= t < b2: sticker(im, text, ease((t - a2) / 0.25) * (1 - ease((t - (b2 - 0.2)) / 0.2)), 420, col)
    if 34.3 <= t < 38.4:
        sticker(im, "¿CUÁNDO LE DISTE LAS GRACIAS|A QUIEN SEMBRÓ LO QUE COMES?", ease((t - 34.3) / 0.25) * (1 - ease((t - 38.2) / 0.2)), 420, GOLD)
    if kind != "end": caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 4:
        for ts in sys.argv[4].split(","): frame(float(ts), 0).save(f"{J}/prev_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)): o.write(frame(n / FPS, n).tobytes())
