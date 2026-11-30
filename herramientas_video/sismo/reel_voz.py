"""Earthquake reel with narration: remaps the silent reel's segments to the voice timing and adds captions."""
import json, sys
Z, FD, GEO, PH = sys.argv[1:5]
sys.argv = [sys.argv[0], Z, FD, GEO, PH]
sys.path.insert(0, Z)
import reel
from PIL import ImageDraw, ImageFont, Image
OLD = [0, 4, 9, 14.5, 21, 25, 32, 37.5, 42]
NEW = [0, 9.5, 20.0, 27.8, 34.3, 37.9, 46.4, 57.2, 61.5]
END = NEW[-1]
def remap(t):
    for i in range(len(NEW) - 1):
        if NEW[i] <= t < NEW[i + 1]:
            return OLD[i] + (t - NEW[i]) * (OLD[i + 1] - OLD[i]) / (NEW[i + 1] - NEW[i])
    return OLD[-1] - 0.01
CAP = ImageFont.truetype(f"{FD}/LilitaOne-Regular.ttf", 58)
GOLD = (240, 196, 102); CREAM = (255, 246, 232)
KEYS = {"Tembló.", "6.8", "Arriaga,", "123", "Chiapas,", "Oaxaca,", "Veracruz,", "Tabasco,", "Puebla", "México,", "daños", "tsunami.", "réplica", "4.0.", "mueve,", "controlamos.", "preparados:", "familia,", "agua,", "linterna", "documentos", "oficiales.", "vives?"}
W_ = [(w["text"], w["start"], w["end"]) for w in json.load(open(f"{Z}/words.json"))["words"] if not w["text"].startswith("[")]
CAPS, cur = [], []
for k, (w, s, e) in enumerate(W_):
    cur.append((w, s, e)); gap = W_[k + 1][1] - e if k + 1 < len(W_) else 9
    if len(cur) >= 4 or w[-1] in ",.…?:" or gap > 0.45: CAPS.append(cur); cur = []
if cur: CAPS.append(cur)
def caption(im, t):
    for i, c in enumerate(CAPS):
        a, b = c[0][1], c[-1][2]; nxt = CAPS[i + 1][0][1] if i + 1 < len(CAPS) else b + 0.6
        if not (a - 0.05 <= t < min(nxt, b + 0.6)): continue
        d = ImageDraw.Draw(im); wd = [d.textlength(w, font=CAP) for w, _, _ in c]; gap = 18
        x = (1080 - (sum(wd) + gap * (len(wd) - 1))) / 2
        for k2, (w, s, _) in enumerate(c):
            if t >= s - 0.05:
                col = GOLD if w in KEYS else CREAM
                d.text((x, 1740), w, font=CAP, fill=col, stroke_width=5, stroke_fill=(20, 10, 4))
            x += wd[k2] + gap
        break
if __name__ == "__main__":
    if len(sys.argv) > 5: pass
    o = sys.stdout.buffer
    for n in range(int(END * 30)):
        t = n / 30; im = reel.frame(remap(t)); caption(im, t); o.write(im.tobytes())
