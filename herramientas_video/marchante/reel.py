"""El cliente de siempre: reel narrado (voz El Faraón) con tomas reales de la central de abasto.
Uso: python3 reel.py <carpeta de trabajo con seg/ y voz_palabras.json> <fuentes> <raíz del repo> [tiempos de vista previa]"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
J, FD, R = sys.argv[1:4]
SEG = f"{J}/seg"
HOY = f"{R}/herramientas_video/material_real/mercado_madrugada_2026-12-03"
ANT = f"{R}/contenido/jitomate_fotos"                      # fotos de la plaza del 29 nov (se repiten solo ~2 s)
CAF = f"{R}/herramientas_video/material_real/cafetal_2026-12-01"
W, H, FPS = 1080, 1920, 30
OFF = 0.3
END = 101.5
GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (210, 192, 168); RED = (236, 92, 72); DARK = (34, 20, 10)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{FD}/{n}", s))
HOOK = F("Anton-Regular.ttf", 120); HOOK2 = F("LilitaOne-Regular.ttf", 66); MID = F("Anton-Regular.ttf", 66)
LAB = F("Oswald.ttf", 46, 600); SRC = F("Oswald.ttf", 28, 400); CAP = F("LilitaOne-Regular.ttf", 70); STK = F("Anton-Regular.ttf", 62)
SERIF = F("PlayfairDisplay.ttf", 64, 600); Q = F("Oswald.ttf", 50, 500)

def load(path, extra=1.12):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB"); sc = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
IMG = {"n1": load(f"{HOY}/01_cajas_jitomate.jpg"), "n2": load(f"{HOY}/02_calle_puestos_noche.jpg"), "n3": load(f"{HOY}/03_verduras_en_el_suelo.jpg"),
       "j_vacio": load(f"{ANT}/pasillo_vacio.png"), "j_vacio2": load(f"{ANT}/pasillo_vacio2.png"), "j_camionetas": load(f"{ANT}/camionetas.png"),
       "j_diableros": load(f"{ANT}/diableros.png"), "j_cajas": load(f"{ANT}/cajas_jitomate.png")}
IMG["n1b"] = load(f"{HOY}/01_cajas_jitomate.jpg", 1.6)       # acercamiento para la segunda vez
def blurred(k, dark=0.6): return Image.blend(IMG[k].filter(ImageFilter.GaussianBlur(18)), Image.new("RGB", IMG[k].size, (12, 7, 4)), dark)
BL = {k: blurred(k) for k in ("n1", "n3")}
def kb(img, u, z1=1.08, px=0, py=0):
    z = 1 + (z1 - 1) * ease(u); vw, vh = W * img.width / (W * 1.12) / z * 1.0, img.height / 1.12 / z
    vw = img.width / 1.12 / z
    cx = img.width / 2 + px * (img.width - vw) / 2 * (ease(u) - 0.5) * 0.9; cy = img.height / 2 + py * (img.height - vh) / 2 * (ease(u) - 0.5) * 0.9
    return img.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.5 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2), 0.4, 1)
SH = (VIG * (1 - (np.clip((yy - 1250) / 520, 0, 1) * 0.6 + np.clip((420 - yy) / 420, 0, 1) * 0.4)))[..., None]
WARM = np.array([1.05, 1.0, 0.94], np.float32); rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 6, (H, W, 1)).astype(np.float32) for _ in range(6)]
def grade(im, n, shade=True):
    a = np.asarray(im, np.float32) * WARM * (SH if shade else VIG[..., None]) + GRAIN[n % 6]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")

class Clip:
    def __init__(self, path, dur, ss=0):
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
        cd = float(p.stdout.strip()) - ss; slow = max(1.0, dur / (cd - 0.05))
        vf = f"setpts={slow:.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None
    def next(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombytes("RGB", (W, H), b)
        return self.last

def sticker(im, text, k, y=300, col=CREAM):
    lines = text.split("|"); font = STK if max(len(x) for x in lines) < 26 else F("Anton-Regular.ttf", 52)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); bb = [d0.textbbox((0, 0), x, font=font) for x in lines]
    lh = max(b - t_ for l, t_, r, b in bb) + 14; wmax = max(r - l for l, t_, r, b in bb)
    s = Image.new("RGBA", (wmax + 70, lh * len(lines) + 30), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=22, fill=col + (255,))
    for j, x in enumerate(lines): ds.text((s.width / 2, 15 + lh * j + lh / 2), x, font=font, fill=DARK, anchor="mm")
    s = s.rotate(-2, resample=Image.BICUBIC, expand=True); s.putalpha(s.getchannel("A").point(lambda p: int(p * k)))
    im.alpha_composite(s, (int((W - s.width) / 2), int(y - 30 * (1 - k))))

def card_base(t, n, bg):
    return grade(kb(BL[bg], t / 6, 1.04), n, False)
def card_caja(t, n):
    im = card_base(t, n, "n1"); d = ImageDraw.Draw(im); a = int(255 * ease(t / 0.35))
    d.text((W / 2, 520), "CAJA DE JITOMATE (12 KG)", font=MID, fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 600), "Central de Abasto, Ciudad de México", font=LAB, fill=SOFT + (a,), anchor="mm")
    # 160 arriba ("hace un año"), 700 abajo contando cuando la voz dice "setecientos"
    BIG = F("Anton-Regular.ttf", 190)
    d.text((W / 2, 790), "$160", font=BIG, fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 900), "hace un año", font=LAB, fill=SOFT + (a,), anchor="mm")
    u = ease((t - 2.9) / 1.0); b = int(255 * ease((t - 2.6) / 0.3))
    if b:
        val = int(160 + 540 * u); sc = 1 + 0.12 * (1 - ease((t - 3.9) / 0.35)) if t > 3.9 else 1
        d.polygon([(W / 2 - 34, 982), (W / 2 + 34, 982), (W / 2, 1024)], fill=GOLD + (b,))
        d.text((W / 2, 1150), f"${val}", font=F("Anton-Regular.ttf", int(230 * sc)), fill=RED + (b,), anchor="mm")
        d.text((W / 2, 1290), "hoy", font=LAB, fill=SOFT + (b,), anchor="mm")
    d.text((W / 2, 1880), "Fuente: SNIIM, vía Diario Puntual (2 dic 2026)", font=SRC, fill=SOFT + (200,), anchor="mm"); return im
def card_aparta(t, n):
    im = card_base(t, n, "n3"); d = ImageDraw.Draw(im); a = int(255 * ease(t / 0.35)); u = 1 + 0.08 * (1 - ease(t / 0.3))
    d.text((W / 2, 600), "LO IDEAL:", font=MID, fill=CREAM + (a,), anchor="mm")
    d.text((W / 2, 800), "APARTA UN POCO", font=F("Anton-Regular.ttf", int(150 * u)), fill=GOLD + (a,), anchor="mm")
    b = int(255 * ease((t - 0.7) / 0.4))
    d.text((W / 2, 980), "para el marchante de siempre", font=LAB, fill=CREAM + (b,), anchor="mm")
    c = int(255 * ease((t - 2.8) / 0.4))
    d.text((W / 2, 1060), "aunque sean unas cajas", font=LAB, fill=CREAM + (c,), anchor="mm"); return im

# (inicio, fin, tipo, recurso, movimiento)
SHOTS = [
    (0.0, 2.6, "seg", "w4a", None), (2.6, 5.4, "seg", "v2a", None), (5.4, 8.3, "img", "n2", (1.10, 0, 1)),
    (8.3, 11.0, "seg", "v2c", None), (11.0, 13.9, "seg", "w4b", None), (13.9, 16.5, "img", "n1", (1.10, 1, 0)),
    (16.5, 22.1, "c_caja", None, None),
    (22.1, 24.1, "img", "j_vacio", (1.08, 1, 0)), (24.1, 26.1, "img", "j_vacio2", (1.08, -1, 0)),
    (26.1, 28.4, "seg", "w3a", None), (28.4, 32.6, "seg", "v1b", None), (32.6, 34.6, "img", "j_camionetas", (1.08, 1, 0)),
    (34.6, 37.0, "seg", "v1a", None), (37.0, 39.0, "seg", "v1h", None), (39.0, 41.6, "seg", "v2a2", None),
    (41.6, 44.4, "img", "n3", (1.10, -1, 1)), (44.4, 46.4, "img", "j_diableros", (1.08, 1, 0)),
    (46.4, 48.8, "seg", "w4c", None), (48.8, 51.0, "seg", "v1c", None), (51.0, 55.6, "seg", "v2d", None),
    (55.6, 58.7, "seg", "v1f", None), (58.7, 63.2, "c_aparta", None, None), (63.2, 65.2, "img", "j_cajas", (1.10, 0, 1)),
    (65.2, 68.6, "seg", "v1i", None), (68.6, 71.6, "seg", "v2b", None), (71.6, 75.1, "seg", "w4e", None),
    (75.1, 77.2, "caf", "03_ladera_empinada.mp4", None), (77.2, 79.4, "seg", "v2e", None), (79.4, 82.8, "seg", "v1j", None),
    (82.8, 85.8, "seg", "v1d", None), (85.8, 87.8, "seg", "w4d", None), (87.8, 90.4, "caf", "05_matas_con_cereza_roja.mp4", None),
    (90.4, 92.4, "seg", "v1e", None), (92.4, 93.8, "img", "n1b", (1.06, 0, 1)), (93.8, END, "end", "n1", None)]
TAGS = [(8.5, 10.9, "“QUE SE ACUERDEN|DE SUS CLIENTES”", GOLD, 300), (22.3, 27.9, "OAXACA: EL JITOMATE ESCASEÓ", CREAM, 300),
        (41.8, 44.3, "ES DE RESPETO", GOLD, 1240), (51.2, 55.4, "SI FUERAS PRODUCTOR…|¿CÓMO NO LE FALLAS A TU CLIENTE?", GOLD, 300),
        (83.0, 85.7, "EN LA CENTRAL TAMBIÉN|SOMOS SUS CLIENTES", GOLD, 300), (88.0, 90.3, "SIN CAMPO NO HAY COMIDA", GOLD, 300)]
KEYS = {"marchante", "clientes.", "nubes.", "ciento", "sesenta", "setecientos.", "oaxaca,", "escaseó", "lógico:", "respeto.", "aparta",
        "siempre.", "cajas.", "falla.", "palabra,", "seguimiento,", "confianza", "central,", "estamos.", "comida.", "mesa.", "siempre?", "cliente?"}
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
                    u = ease((t - s + 0.05) / 0.12); col = GOLD if w.lower().strip('¿"') in KEYS else CREAM
                    d.text((x, y + int(10 * (1 - u))), w, font=CAP, fill=col + (int(255 * u),), stroke_width=6, stroke_fill=(20, 10, 4, int(230 * u)))
                x += wd[k2] + gap
            y += 86
        break

CLIPS = {}
def get_clip(i):
    if i not in CLIPS:
        a, b, kind, arg, _ = SHOTS[i]
        CLIPS.clear(); CLIPS[i] = Clip(f"{SEG}/{arg}.mp4" if kind == "seg" else f"{CAF}/{arg}", b - a, 0 if kind == "seg" else 1.0)
    return CLIPS[i].next()
PREV = {"last": None}
def frame(t, n):
    for i, (a, b, kind, arg, mv) in enumerate(SHOTS):
        if a <= t < b: break
    u = (t - a) / (b - a); tt = t - a
    if kind in ("seg", "caf"):
        im = grade(get_clip(i), n)
    elif kind == "img":
        z, px, py = mv
        if b - a > 2.4 and int(tt / 1.6) % 2 == 1: z, px = z * 1.12, (-px if px else 1)   # golpe de reencuadre
        im = grade(kb(IMG[arg], u, z, px, py), n)
    elif kind == "c_caja": im = card_caja(tt, n)
    elif kind == "c_aparta": im = card_aparta(tt, n)
    else:
        im = grade(kb(BL[arg], u, 1.05), n, False); d = ImageDraw.Draw(im); k = int(255 * ease(tt / 0.5))
        for j, line in enumerate(["¿Tú crees que", "todavía se respeta", "al cliente", "de siempre?"]):
            d.text((W / 2, 700 + 96 * j), line, font=SERIF, fill=(GOLD if j >= 2 else CREAM) + (k,), anchor="mm")
        k2 = int(255 * ease((tt - 3.2) / 0.8)); d.line([(W / 2 - 160, 1120), (W / 2 + 160, 1120)], fill=GOLD + (k2,), width=3)
        d.text((W / 2, 1190), "Sin campo no hay comida.", font=Q, fill=GOLD + (k2,), anchor="mm")
        d.text((W / 2, 1260), "El cliente de siempre", font=SRC, fill=SOFT + (k2,), anchor="mm")
        k3 = int(200 * ease((tt - 4) / 0.8))
        d.text((W / 2, 1830), "Fotos y videos reales · Central de abasto, Oaxaca", font=SRC, fill=SOFT + (k3,), anchor="mm")
    if i > 0 and tt < 0.18 and PREV["last"] is not None:
        im = Image.blend(PREV["last"], im, ease(tt / 0.18))
    if tt >= 0.18: PREV["last"] = im.copy()
    if t < 2.9:   # gancho, visible desde el primer cuadro
        d = ImageDraw.Draw(im); k = int(255 * (1 - ease((t - 2.6) / 0.3)))
        d.text((W / 2, 230), "DE $160 A $700…", font=HOOK, fill=GOLD + (k,), anchor="mm", stroke_width=7, stroke_fill=(20, 10, 4, k))
        d.text((W / 2, 350), "¿y el marchante de siempre?", font=HOOK2, fill=CREAM + (k,), anchor="mm", stroke_width=5, stroke_fill=(20, 10, 4, k))
    for a2, b2, text, col, y in TAGS:
        if a2 <= t < b2: sticker(im, text, ease((t - a2) / 0.25) * (1 - ease((t - (b2 - 0.2)) / 0.2)), y, col)
    if kind not in ("end", "c_caja", "c_aparta"): caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 4:
        for ts in sys.argv[4].split(","): frame(float(ts), 0).save(f"{J}/prev_{ts}.jpg", quality=80)
        sys.exit()
    o = sys.stdout.buffer
    for n in range(int(END * FPS)): o.write(frame(n / FPS, n).tobytes())
