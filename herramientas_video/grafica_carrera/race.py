"""Bar chart race of coffee production (USDA PSD), Mexico highlighted, plus helper charts."""
import json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GOLD = (240, 196, 102); CREAM = (255, 246, 232); SOFT = (205, 188, 165)
BG = (24, 15, 10); RED = (232, 96, 80); GREEN = (0, 132, 80); WHITE = (245, 245, 240); MXRED = (206, 17, 38)
ES = {"Brazil": "Brasil", "Vietnam": "Vietnam", "Colombia": "Colombia", "Indonesia": "Indonesia", "Ethiopia": "Etiopía",
      "Mexico": "MÉXICO", "India": "India", "Uganda": "Uganda", "Honduras": "Honduras", "Peru": "Perú", "Guatemala": "Guatemala",
      "Cote d'Ivoire": "Costa de Marfil", "Angola": "Angola", "El Salvador": "El Salvador", "Costa Rica": "Costa Rica",
      "Kenya": "Kenia", "Ecuador": "Ecuador", "Cameroon": "Camerún", "Nicaragua": "Nicaragua", "Madagascar": "Madagascar",
      "Congo (Kinshasa)": "R. D. Congo", "China": "China", "Malaysia": "Malasia"}
PAL = [(150, 110, 80), (120, 140, 110), (170, 130, 70), (110, 120, 150), (160, 100, 100), (130, 150, 140),
       (175, 150, 110), (140, 110, 140), (100, 140, 160), (170, 120, 90), (120, 120, 100), (150, 140, 160)]
N = 12

def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)

class Race:
    def __init__(self, W, H, fd, data):
        self.W, self.H = W, H
        d = json.load(open(data))
        self.P = {c: {int(y): v for y, v in s.items()} for c, s in d["prod"].items()}
        self.IMP = {int(y): v for y, v in d["mx_imp"].items()}
        self.col = {c: PAL[i % len(PAL)] for i, c in enumerate(sorted(self.P))}
        F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{fd}/{n}", s))
        self.fname = F("Oswald.ttf", 38, 600); self.fval = F("Oswald.ttf", 34, 500)
        self.fyear = F("Anton-Regular.ttf", 170); self.ftitle = F("Anton-Regular.ttf", 64)
        self.fsrc = F("Oswald.ttf", 28, 400); self.flab = F("Oswald.ttf", 46, 600); self.fbig = F("Anton-Regular.ttf", 96)
        self.fmid = F("Anton-Regular.ttf", 72)
        self.card_y = 1730
        self.imp_card_at = 6.5
        self.ranks = {}
        for y in range(1960, 2027):
            order = sorted(self.P, key=lambda c: -self.P[c].get(y, 0))
            self.ranks[y] = {c: i for i, c in enumerate(order)}

    def val(self, c, yf):
        y0 = int(math.floor(yf)); y1 = min(2026, y0 + 1); u = yf - y0
        return self.P[c].get(y0, 0) * (1 - u) + self.P[c].get(y1, 0) * u

    def rank(self, c, yf):
        y0 = int(math.floor(yf)); y1 = min(2026, y0 + 1); u = ease((yf - y0) / 0.6)
        return self.ranks[y0][c] * (1 - u) + self.ranks[y1][c] * u

    def frame(self, yf, title="¿QUÉ LUGAR PERDIÓ MÉXICO EN EL CAFÉ?", note=None, note_k=0.0, dim=0.0):
        W, H = self.W, self.H
        im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
        for i, line in enumerate(title.split("\n")):
            d.text((W / 2, 170 + i * 76), line, font=self.ftitle, fill=GOLD, anchor="mm")
        d.text((W / 2, 250 + 76 * (title.count("\n"))), "Producción de café · miles de sacos de 60 kg", font=self.fsrc, fill=SOFT, anchor="mm")
        top, rowh, x0, xmax = 360, 92, 300, W - 190
        vals = {c: self.val(c, yf) for c in self.P}
        mx = max(vals.values()) * 1.02
        rows = sorted(self.P, key=lambda c: self.rank(c, yf))
        for c in rows:
            r = self.rank(c, yf)
            if r > N - 0.01: continue
            y = top + r * rowh
            L = (xmax - x0) * vals[c] / mx
            if c == "Mexico":
                seg = L / 3
                d.rectangle([x0, y, x0 + seg, y + rowh - 22], fill=GREEN)
                d.rectangle([x0 + seg, y, x0 + 2 * seg, y + rowh - 22], fill=WHITE)
                d.rectangle([x0 + 2 * seg, y, x0 + L, y + rowh - 22], fill=MXRED)
                d.rectangle([x0 - 4, y - 4, x0 + L + 4, y + rowh - 18], outline=GOLD, width=4)
                nm_col = GOLD
            else:
                d.rectangle([x0, y, x0 + L, y + rowh - 22], fill=self.col[c])
                nm_col = CREAM
            d.text((x0 - 16, y + (rowh - 22) / 2), ES.get(c, c), font=self.fname, fill=nm_col, anchor="rm")
            d.text((x0 + L + 12, y + (rowh - 22) / 2), f"{vals[c]:,.0f}", font=self.fval, fill=nm_col, anchor="lm")
        mxr = int(round(self.rank("Mexico", yf))) + 1
        d.text((W - 60, 1545), f"{int(round(yf)) if yf - int(yf) > 0.5 else int(yf)}", font=self.fyear, fill=(120, 90, 60), anchor="rm")
        d.text((60, 1505), "MÉXICO", font=self.flab, fill=GOLD, anchor="lm")
        d.text((60, 1568), f"{mxr}º LUGAR", font=self.fmid, fill=CREAM, anchor="lm")
        if dim:
            im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * dim))))
        if note and note_k > 0:
            self.card(im, note, note_k)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1880), "Fuente: USDA FAS · base PSD (2026)", font=self.fsrc, fill=SOFT, anchor="mm")
        return im

    def card(self, im, note, k):
        """Centered note: (big, small)."""
        big, small = note
        W = self.W
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        a = int(255 * ease(k))
        y = self.card_y - 30 * (1 - ease(k))
        d.rounded_rectangle([70, y - 120, W - 70, y + 120], radius=28, fill=(250, 240, 222, int(245 * ease(k))))
        d.text((W / 2, y - 40), big, font=self.fbig, fill=(60, 30, 14, a), anchor="mm")
        d.text((W / 2, y + 60), small, font=self.flab, fill=(90, 55, 30, a), anchor="mm")
        im.alpha_composite(lay)

    def imports(self, t, dur):
        """Mexico production vs imports, 1990–2026, drawn progressively."""
        W, H = self.W, self.H
        im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
        d.text((W / 2, 200), "PRODUCIMOS MENOS…", font=self.ftitle, fill=CREAM, anchor="mm")
        d.text((W / 2, 290), "…Y COMPRAMOS MÁS", font=self.ftitle, fill=RED, anchor="mm")
        d.text((W / 2, 370), "México · miles de sacos de 60 kg", font=self.fsrc, fill=SOFT, anchor="mm")
        x0, x1, y0, y1 = 140, W - 120, 1450, 520
        ys = list(range(1990, 2027)); vmax = 6500
        X = lambda yr: x0 + (x1 - x0) * (yr - 1990) / 36
        Y = lambda v: y0 - (y0 - y1) * v / vmax
        for v in (0, 2000, 4000, 6000):
            d.line([(x0, Y(v)), (x1, Y(v))], fill=(60, 42, 30), width=2)
            d.text((x0 - 12, Y(v)), f"{v:,}", font=self.fsrc, fill=SOFT, anchor="rm")
        for yr in (1990, 2000, 2010, 2020, 2026):
            d.text((X(yr), y0 + 36), str(yr), font=self.fsrc, fill=SOFT, anchor="mm")
        prog = ease(t / (dur * 0.55)); last = 1990 + 36 * prog
        def line(series, col, w):
            pts = [(X(yr), Y(series.get(yr, 0))) for yr in ys if yr <= last]
            if len(pts) > 1: d.line(pts, fill=col, width=w, joint="curve")
            return pts[-1] if pts else None
        prod = self.P["Mexico"]
        e1 = line(prod, GOLD, 9); e2 = line(self.IMP, RED, 9)
        if e1: d.ellipse([e1[0] - 12, e1[1] - 12, e1[0] + 12, e1[1] + 12], fill=GOLD)
        if e2: d.ellipse([e2[0] - 12, e2[1] - 12, e2[0] + 12, e2[1] + 12], fill=RED)
        d.ellipse([x0, 455, x0 + 30, 485], fill=GOLD); d.text((x0 + 45, 470), "Producción", font=self.flab, fill=GOLD, anchor="lm")
        d.ellipse([x0 + 430, 455, x0 + 460, 485], fill=RED); d.text((x0 + 475, 470), "Importación", font=self.flab, fill=RED, anchor="lm")
        k = ease((t - self.imp_card_at) / 0.5)
        if k > 0:
            self.card(im, ("2.5 MILLONES", "de sacos importados al año (2026)"), k)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1880), "Fuente: USDA FAS · base PSD (2026) · importaciones de grano, tostado y soluble", font=self.fsrc, fill=SOFT, anchor="mm")
        return im
