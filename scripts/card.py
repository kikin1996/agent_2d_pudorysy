import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
SRC, OUT = sys.argv[1], sys.argv[2]
import importlib.util
spec = importlib.util.spec_from_file_location("c", os.path.join(os.path.dirname(__file__), "color.py"))
src = open(spec.origin, encoding="utf-8").read().split("for k, (f, g) in FLOORS.items():")[0]
ns = {"__name__": "c"}
exec(src, ns)
FLOORS, K, A_ROOM = ns["FLOORS"], ns["K"], ns["A_ROOM"]
nearest = ns["nearest_room_label"]

FLOOR, GI = "1NP", 0
TITLE, SUB = "BYT 1", "1. nadzemní podlaží"
ROOMS = [("1.02", "Předsíň", 8.6), ("1.03", "Komora", 4.1), ("1.04", "Koupelna", 5.9),
         ("1.05", "Obývací pokoj + KK", 27.2), ("1.06", "Ložnice", 12.8)]

NAVY = (20, 40, 90); DARK = (31, 78, 160); LIGHT = (125, 185, 240)
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)

fname, groups = FLOORS[FLOOR]
img = Image.open(os.path.join(SRC, fname)).convert("RGB")
a = np.asarray(img).astype(np.float32)
gray = a.mean(axis=2)
lab, n = ndi.label(gray > 180)
areas = np.bincount(lab.ravel())
owner = {}
for gi, (_, _, pts) in enumerate(groups):
    for dx, dy in pts:
        owner[nearest(lab, areas, int(dx * K), int(dy * K))] = gi
big_other = set(np.nonzero(areas >= A_ROOM)[0]) - set(owner) - {0}
objs = ndi.find_objects(lab)
st = np.ones((3, 3), bool)
gl = np.full(n + 1, -1, np.int16)
for l, g in owner.items():
    gl[l] = g
for l in range(1, n + 1):
    if l in owner or areas[l] >= A_ROOM:
        continue
    sl = objs[l - 1]; p = 14
    y0, y1 = max(0, sl[0].start - p), sl[0].stop + p
    x0, x1 = max(0, sl[1].start - p), sl[1].stop + p
    sub = lab[y0:y1, x0:x1]
    d = ndi.binary_dilation(sub == l, structure=st, iterations=p)
    t = set(np.unique(sub[d])) - {0, l}
    if t & big_other:
        continue
    gs = {owner[x] for x in t if x in owner}
    if len(gs) == 1:
        gl[l] = gs.pop()
gmap = gl[lab]

m = ndi.binary_closing(gmap == GI, structure=st, iterations=3)
m = ndi.binary_fill_holes(m)
region = ndi.binary_dilation(m, structure=st, iterations=60)
# wall "material": everything that is not a big free area (rooms, corridors, outside)
material = ((lab == 0) | (areas[lab] < A_ROOM)) & ~m


def reach(seed, axis, L=52):
    """pixels of material reachable from seed by a straight run along axis (both directions)."""
    res = np.zeros_like(seed)
    for sgn in (1, -1):
        cur = seed.copy()
        for _ in range(L):
            nxt = np.roll(cur, sgn, axis=axis) & material & ~res
            nxt &= ~cur
            if not nxt.any():
                break
            res |= nxt
            cur = nxt
    return res


# seed without door swings that stick out into the corridor (opening removes the quarter circles)
rest = m & ~ndi.binary_opening(m, structure=np.ones((95, 95), bool))
pl_, pn_ = ndi.label(rest)
dist = ndi.distance_transform_edt(rest)
fat = ndi.maximum(dist, pl_, index=np.arange(1, pn_ + 1))
swing_ids = np.nonzero(np.asarray(fat) > 35)[0] + 1   # door swings are "fat", window strips are thin
swing = np.isin(pl_, swing_ids)
seed = m & ~swing
# thin strips (windows, sliding doors) may only reach across, not along their length
thin_ids = [i for i in range(1, pn_ + 1) if i not in set(swing_ids)]
hstrip = np.zeros_like(m); vstrip = np.zeros_like(m)
for i, sl in enumerate(ndi.find_objects(pl_), start=1):
    if sl is None or i not in thin_ids:
        continue
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    part = pl_[sl] == i
    (hstrip if w > h else vstrip)[sl] |= part
seedH = seed & ~hstrip   # horizontal strips don't push walls sideways
seedV = seed & ~vstrip
def through(seed, axis, L=80, mat=None, both=False):
    """whole runs of wall material that touch the flat and are at most L thick (wall cross-sections)."""
    mat = material if mat is None else mat
    M = mat if axis == 1 else mat.T
    S = seed if axis == 1 else seed.T
    H_, W_ = M.shape
    P = np.zeros((H_, W_ + 2), np.int8); P[:, 1:-1] = M
    D = np.diff(P, axis=1)
    rs, cs = np.nonzero(D == 1)
    re, ce = np.nonzero(D == -1)
    ln = ce - cs
    left = np.zeros_like(ln, bool); right = np.zeros_like(ln, bool)
    ok = cs > 0; left[ok] = S[rs[ok], cs[ok] - 1]
    ok = ce < W_; right[ok] = S[rs[ok], ce[ok]]
    k = (ln <= L) & ((left & right) if both else (left | right))
    acc = np.zeros((H_, W_ + 1), np.int32)
    np.add.at(acc, (rs[k], cs[k]), 1)
    np.add.at(acc, (rs[k], ce[k]), -1)
    out = np.cumsum(acc, axis=1)[:, :W_] > 0
    return out if axis == 1 else out.T


Hm = through(seedH, 1)   # walls left/right of the flat
Vm = through(seedV, 0)   # walls above/below
corner = reach(Vm, 1) & reach(Hm, 0)
keep = m | Hm | Vm | corner
# fill wall junctions: gaps sandwiched between kept parts on both sides
for _ in range(3):
    gap = material & ~keep
    keep |= through(keep, 1, L=80, mat=gap, both=True) | through(keep, 0, L=80, mat=gap, both=True)
region = ndi.binary_dilation(keep, structure=st, iterations=2)
out = np.full_like(a, 255)
out[keep] = a[keep]
tint = m & (gray > 180)
out[tint] = out[tint] * 0.72 + np.array(LIGHT, np.float32) * 0.28
ys, xs = np.nonzero(region)
pad = 40
crop = Image.fromarray(out.astype(np.uint8)).crop((xs.min() - pad, ys.min() - pad, xs.max() + pad, ys.max() + pad))

# key plan
small = a.copy()
others = (gmap >= 0) & (gmap != GI)
small[others] = small[others] * 0.75 + np.array([200, 200, 200]) * 0.25
mm = gmap == GI
small[mm] = small[mm] * 0.35 + np.array(DARK, np.float32) * 0.65
key = Image.fromarray(small.astype(np.uint8))
fy, fx = np.nonzero(gray < 100)
key = key.crop((fx.min() - 20, fy.min() - 20, fx.max() + 20, fy.max() + 20))

# card layout
W, H = 3508, 2480  # A4 landscape @300dpi
card = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(card)
M = 140
d.rectangle([0, 0, W, 300], fill=NAVY)
d.text((M, 70), TITLE, font=F(150, True), fill="white")
tw = d.textlength(TITLE, font=F(150, True))
d.text((M + tw + 60, 125), SUB, font=F(80), fill=(200, 215, 240))
total = sum(r[2] for r in ROOMS)
s = f"{total:.1f} m²".replace(".", ",")
d.text((W - M - d.textlength(s, font=F(130, True)), 80), s, font=F(130, True), fill="white")

# plan area
PW, PH = 2200, H - 300 - 2 * M
sc = min(PW / crop.width, PH / crop.height)
pl = crop.resize((int(crop.width * sc), int(crop.height * sc)), Image.LANCZOS)
card.paste(pl, (M + (PW - pl.width) // 2, 300 + M + (PH - pl.height) // 2))

# table
x0 = M + PW + 120; x1 = W - M; y = 300 + M
d.text((x0, y), "Místnosti", font=F(80, True), fill=NAVY); y += 130
for code, name, ar in ROOMS:
    d.text((x0, y), code, font=F(58, True), fill=DARK)
    d.text((x0 + 170, y), name, font=F(58), fill=(30, 30, 30))
    v = f"{ar:.1f} m²".replace(".", ",")
    d.text((x1 - d.textlength(v, font=F(58)), y), v, font=F(58), fill=(30, 30, 30))
    y += 95
    d.line([x0, y - 18, x1, y - 18], fill=(215, 222, 235), width=3)
y += 10
d.line([x0, y - 18, x1, y - 18], fill=NAVY, width=6)
d.text((x0, y + 10), "Celkem", font=F(62, True), fill=NAVY)
d.text((x1 - d.textlength(s, font=F(62, True)), y + 10), s, font=F(62, True), fill=NAVY)
y += 170

# key plan
d.text((x0, y), "Umístění v podlaží", font=F(54, True), fill=NAVY); y += 90
kw = x1 - x0
ks = kw / key.width
kp = key.resize((kw, int(key.height * ks)), Image.LANCZOS)
card.paste(kp, (x0, y))
d.rectangle([x0, y, x0 + kp.width, y + kp.height], outline=(215, 222, 235), width=3)

os.makedirs(OUT, exist_ok=True)
card.save(os.path.join(OUT, f"karta_{TITLE.replace(' ', '_')}.png"), optimize=True)
print("ok")
