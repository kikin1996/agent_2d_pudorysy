import os, shutil
import numpy as np
from PIL import Image
B = "c:/Users/krist/Documents/Kikin/Projekty/Code AI/AI agents__/Agent na půdorysy/Klienti/Francova/Půdorysy/"
OUT = B + "n1_opraveno"; os.makedirs(OUT, exist_ok=True)
K = 2.48
P = lambda v: int(round(v * K))
def g(a): return a.mean(axis=2)
def first(arr, cond):
    idx = np.nonzero(cond(arr))[0]; return int(idx[0])

# ---------- 3NP ----------
a = np.asarray(Image.open(B + "n1/3NP.jpg").convert("RGB")).copy()
G = g(a)
# source kitchen in 3.22: find inner edges of the corner it sits in
sx = P(1550); top_s = P(455) + first(G[P(455):P(490), sx], lambda c: c > 128)
sy = P(485); left_s = P(1460) + first(G[sy, P(1460):P(1500)], lambda c: c > 128)
# right end of counter = last darkish column of the outline along row in the counter
row = G[top_s + P(15), P(1600):P(1625)]
right_s = P(1600) + int(np.nonzero(row < 200)[0][-1]) + 3
bot_s = top_s + P(31)
kit = a[top_s:bot_s, left_s:right_s][:, ::-1]        # mirrored
# destination corner in 3.04 right part: wall bottom and right wall edge
dx_ = P(530); top_d = P(465) + first(G[P(465):P(500), dx_], lambda c: c > 128)
dy_ = P(490); right_d = P(600) - first(G[dy_, P(560):P(600)][::-1], lambda c: c > 128)
h, w = kit.shape[:2]
x0 = right_d - w
reg = a[top_d:top_d + h, x0:right_d]
a[top_d:top_d + h, x0:right_d] = np.minimum(reg, kit)
print("kitchen", (left_s, top_s, right_s, bot_s), "->", (x0, top_d), "step at", P(458))
# remove thin vertical lines
def erase_line(xd, y0d, y1d):
    y0, y1 = P(y0d), P(y1d)
    c = P(xd); win = G[(y0 + y1) // 2, c - 12:c + 13]
    c = c - 12 + int(np.argmin(win))
    n = 0
    for y in range(y0, y1):
        if G[y, c - 6] > 200 and G[y, c + 6] > 200:   # only where the line stands free (not inside a wall)
            a[y, c - 4:c + 5] = 255; n += 1
    print("erased line at", c, "rows", n)
for xd in (761, 821, 1309.5):
    erase_line(xd, 575, 680)
Image.fromarray(a).save(OUT + "/3NP.jpg", quality=95)

# ---------- 1PP: elevator shaft copied from 3NP ----------
s3 = np.asarray(Image.open(B + "n1/3NP.jpg").convert("RGB"))
shaft = s3[P(401):P(471), P(1193):P(1265)]
b = np.asarray(Image.open(B + "n1/1PP.jpg").convert("RGB")).copy()
Gb = g(b)
# inner bump: wall bottom inside the bump and the vertical wall on the right
yb = P(1175 * 0 + 330) + first(Gb[P(330):P(370), P(1175)], lambda c: c > 128)
xr = P(1195) + first(Gb[P(390), P(1195):P(1240)], lambda c: c < 128)
hh, ww = shaft.shape[:2]
reg = b[yb:yb + hh, xr - ww:xr]
b[yb:yb + hh, xr - ww:xr] = np.minimum(reg, shaft)
print("shaft at", xr - ww, yb)
Image.fromarray(b).save(OUT + "/1PP.jpg", quality=95)
for f in ("1NP.jpg", "n1.jpg"):
    shutil.copy(B + "n1/" + f, OUT + "/" + f)
