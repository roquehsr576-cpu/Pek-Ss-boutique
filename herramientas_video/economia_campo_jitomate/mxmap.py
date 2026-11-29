"""Mexico state map frames: tomato leaving Oaxaca, and Sinaloa weather."""
import json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
GOLD = (240, 196, 102); CREAM = (255, 246, 232); RED = (232, 96, 80); SOFT = (210, 192, 168); ICE = (170, 215, 255)
def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
class MxMap:
    def __init__(self, W, H, fd, geo):
        self.W, self.H = W, H
        lon0, lon1, lat0, lat1 = -118.0, -86.0, 33.2, 14.2; k = math.cos(math.radians(23))
        sc = W * 0.98 / ((lon1 - lon0) * k); self.oy = 640
        self.P = lambda lo, la: ((lo - lon0) * k * sc + W * 0.01, self.oy + (lat0 - la) * sc)
        self.polys = {}
        for f in json.load(open(geo))["features"]:
            g = f["geometry"]; ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            self.polys[f["properties"]["id"]] = [[self.P(lo, la) for lo, la in p[0]] for p in ps]
        self.F = lambda n, s, w=None: (lambda f: (f.set_variation_by_axes([w]) if w else None, f)[1])(ImageFont.truetype(f"{fd}/{n}", s))
        self.mid = self.F("Anton-Regular.ttf", 66); self.lab = self.F("Oswald.ttf", 44, 600); self.src = self.F("Oswald.ttf", 28, 400)
        self.cent = {pid: (sum(x for p in ps for x, _ in p) / sum(len(p) for p in ps), sum(y for p in ps for _, y in p) / sum(len(p) for p in ps)) for pid, ps in self.polys.items()}
    def base(self, hi, col):
        im = Image.new("RGBA", (self.W, self.H), (20, 13, 9, 255)); d = ImageDraw.Draw(im)
        for pid, ps in self.polys.items():
            for p in ps: d.polygon(p, fill=col if pid == hi else (92, 62, 38), outline=(150, 108, 70))
        return im
    def salida(self, t):
        im = self.base("MX-OAX", (206, 70, 50)); d = ImageDraw.Draw(im)
        d.text((self.W / 2, 330), "EL JITOMATE SE VA", font=self.mid, fill=RED, anchor="mm")
        d.text((self.W / 2, 410), "a donde le pagan más", font=self.lab, fill=CREAM, anchor="mm")
        ox, oy = self.cent["MX-OAX"]
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for i, tgt in enumerate(("MX-CMX", "MX-PUE", "MX-JAL", "MX-NLE")):
            if tgt not in self.cent: continue
            tx, ty = self.cent[tgt]; p = ease((t - 0.3 - 0.35 * i) / 1.0)
            mx, my = (ox + tx) / 2, (oy + ty) / 2 - 80
            pts = [((1 - s) ** 2 * ox + 2 * (1 - s) * s * mx + s * s * tx, (1 - s) ** 2 * oy + 2 * (1 - s) * s * my + s * s * ty) for s in [j / 40 for j in range(41)]]
            n = max(2, int(41 * p))
            if p > 0: dl.line(pts[:n], fill=GOLD + (255,), width=8, joint="curve")
            if p > 0.98: dl.ellipse([tx - 12, ty - 12, tx + 12, ty + 12], fill=GOLD + (255,))
        im.alpha_composite(lay); d = ImageDraw.Draw(im)
        d.text((ox, oy + 70), "OAXACA", font=self.lab, fill=CREAM, anchor="mm", stroke_width=4, stroke_fill=(20, 10, 4))
        k = int(255 * ease((t - 2.0) / 0.4))
        d.rounded_rectangle([90, 1230, self.W - 90, 1420], radius=24, fill=(250, 240, 222, k))
        d.text((self.W / 2, 1290), "OTROS ESTADOS", font=self.lab, fill=(90, 55, 30, k), anchor="mm")
        d.text((self.W / 2, 1365), "1,400 – 1,700 pesos la caja", font=self.mid, fill=(150, 40, 30, k), anchor="mm")
        d.text((self.W / 2, 1880), "Testimonio en la plaza de Oaxaca · 29 nov 2026", font=self.src, fill=SOFT, anchor="mm")
        return im
    def sinaloa(self, t):
        im = self.base("MX-SIN", (120, 160, 210)); d = ImageDraw.Draw(im)
        d.text((self.W / 2, 330), "SINALOA", font=self.mid, fill=ICE, anchor="mm")
        d.text((self.W / 2, 410), "el que más jitomate manda en esta temporada", font=self.lab, fill=CREAM, anchor="mm")
        sx, sy = self.cent["MX-SIN"]
        for i, (lab, col) in enumerate((("HELADAS", ICE), ("LLUVIAS", (120, 170, 230)), ("SEQUÍA", GOLD))):
            k = ease((t - 0.6 - 0.6 * i) / 0.4)
            if k <= 0: continue
            x = 200 + i * 340; y = 1300
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); a = int(255 * k)
            dl.ellipse([x - 70, y - 70, x + 70, y + 70], fill=(30, 22, 16, a), outline=col + (a,), width=5)
            if i == 0:
                for ang in range(0, 180, 30):
                    r = math.radians(ang); dl.line([(x - 45 * math.cos(r), y - 45 * math.sin(r)), (x + 45 * math.cos(r), y + 45 * math.sin(r))], fill=col + (a,), width=6)
            elif i == 1:
                for dx in (-25, 0, 25): dl.line([(x + dx, y - 35), (x + dx - 10, y + 30)], fill=col + (a,), width=7)
            else:
                dl.ellipse([x - 28, y - 28, x + 28, y + 28], fill=col + (a,))
                for ang in range(0, 360, 45):
                    r = math.radians(ang); dl.line([(x + 38 * math.cos(r), y + 38 * math.sin(r)), (x + 55 * math.cos(r), y + 55 * math.sin(r))], fill=col + (a,), width=5)
            dl.text((x, y + 110), lab, font=self.lab, fill=CREAM + (a,), anchor="mm")
            im.alpha_composite(lay)
        d = ImageDraw.Draw(im); d.text((sx, sy - 60), "", font=self.lab)
        d.text((self.W / 2, 1880), "Fuentes: El Financiero, Diario de Morelos (2026)", font=self.src, fill=SOFT, anchor="mm")
        return im
