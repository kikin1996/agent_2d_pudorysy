import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

SRC = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
K = 2.48  # display -> full res

DARK = (31, 78, 160)
LIGHT = (125, 185, 240)
ALPHA = 0.5

# Each floor: file, groups [(label text or None, color, [room label coords]), ...], label anchor
FLOORS = {
    "1PP": ("1PP.jpg", [
        (None, DARK, [(507, 597)]),   # 0.05
        (None, LIGHT, [(689, 597)]),  # 0.06
        (None, DARK, [(919, 597)]),   # 0.07
        (None, LIGHT, [(1082, 597)]), # 0.08
        (None, DARK, [(1264, 597)]),  # 0.09
        (None, LIGHT, [(1434, 584)]), # 0.10
        (None, LIGHT, [(507, 787)]),  # 0.03
        (None, DARK, [(689, 787)]),   # 0.02
        (None, LIGHT, [(919, 787)]),  # 0.15
        (None, DARK, [(1082, 787)]),  # 0.14
        (None, LIGHT, [(1264, 787)]), # 0.13
        (None, DARK, [(1434, 787)]),  # 0.12
        (None, DARK, [(330, 689)]),   # 0.04
        (None, DARK, [(1627, 684)]),  # 0.11
    ]),
    "1NP": ("1NP.jpg", [
        ("BYT 1", DARK, [(516, 738), (643, 519), (688, 636), (486, 519), (698, 783)]),
        ("BYT 2", LIGHT, [(883, 783), (805, 636), (915, 636)]),
        ("BYT 3", DARK, [(1112, 783), (1175, 636), (1060, 636), (1280, 783)]),
        ("BYT 4", LIGHT, [(1462, 784), (1310, 514), (1285, 636), (1490, 514)]),
    ]),
    "2NP": ("n1.jpg", [
        ("BYT 5", DARK, [(531, 773), (558, 521), (620, 449), (511, 439), (367, 479), (354, 635)]),
        ("BYT 6", LIGHT, [(890, 781), (809, 620), (689, 620), (705, 792)]),
        ("BYT 7", DARK, [(1105, 781), (1183, 620), (1297, 626), (1291, 781)]),
        ("BYT 8", LIGHT, [(1468, 764), (1436, 521), (1379, 448), (1484, 446), (1626, 473), (1642, 639)]),
    ]),
    "3NP": ("3NP.jpg", [
        ("BYT 9", DARK, [(390, 578), (637, 532), (704, 446)]),
        ("BYT 10", LIGHT, [(568, 792), (529, 632), (393, 840), (649, 634)]),
        ("BYT 11", DARK, [(921, 792), (855, 651), (744, 792), (961, 629)]),
        ("BYT 12", LIGHT, [(1135, 792), (1216, 629), (1094, 629), (1321, 792)]),
        ("BYT 13", DARK, [(1497, 792), (1384, 639), (1530, 627), (1681, 853)]),
        ("BYT 14", LIGHT, [(1681, 539), (1427, 533), (1365, 446)]),
    ]),
}

A_ROOM = 40000  # min area (px) of a room component


def nearest_room_label(lab, areas, x, y):
    for r in range(0, 400, 3):
        ys, xs = np.ogrid[-r:r + 1, -r:r + 1]
        y0, y1 = max(0, y - r), min(lab.shape[0], y + r + 1)
        x0, x1 = max(0, x - r), min(lab.shape[1], x + r + 1)
        win = lab[y0:y1, x0:x1]
        cand = np.unique(win[win > 0])
        cand = [c for c in cand if areas[c] >= A_ROOM]
        if cand:
            return max(cand, key=lambda c: areas[c])
    raise RuntimeError(f"no room near {x},{y}")


def process(name, fname, groups):
    img = Image.open(os.path.join(SRC, fname)).convert("RGB")
    a = np.asarray(img).astype(np.float32)
    gray = a.mean(axis=2)
    free = gray > 180
    lab, n = ndi.label(free)
    areas = np.bincount(lab.ravel())
    bg = lab[5, 5]

    cores = []  # per group: set of labels
    owner = {}
    for gi, (_, _, pts) in enumerate(groups):
        s = set()
        for (dx, dy) in pts:
            l = nearest_room_label(lab, areas, int(dx * K), int(dy * K))
            if l == bg or areas[l] > 0.15 * lab.size:
                raise RuntimeError(f"{name}: leak at {dx},{dy} area={areas[l]}")
            s.add(l)
            if l in owner and owner[l] != gi:
                raise RuntimeError(f"{name}: room {dx},{dy} shared between groups (door leak?)")
            owner[l] = gi
        cores.append(s)
        print(name, gi, [int(areas[l]) for l in s])

    # big non-apartment components (corridors, exterior, terraces)
    big_other = set(np.nonzero(areas >= A_ROOM)[0]) - set(owner) - {0}

    # small components: attach if they touch exactly one group and no big other
    objs = ndi.find_objects(lab)
    struct = np.ones((3, 3), bool)
    extra = {}
    for l in range(1, n + 1):
        if l in owner or areas[l] >= A_ROOM:
            continue
        sl = objs[l - 1]
        pad = 14
        y0, y1 = max(0, sl[0].start - pad), min(lab.shape[0], sl[0].stop + pad)
        x0, x1 = max(0, sl[1].start - pad), min(lab.shape[1], sl[1].stop + pad)
        sub = lab[y0:y1, x0:x1]
        m = sub == l
        d = ndi.binary_dilation(m, structure=struct, iterations=pad)
        touched = set(np.unique(sub[d])) - {0, l}
        if touched & big_other:
            continue
        gs = {owner[t] for t in touched if t in owner}
        if len(gs) == 1:
            extra[l] = gs.pop()

    lut_group = np.full(n + 1, -1, np.int16)
    for l, g in owner.items():
        lut_group[l] = g
    for l, g in extra.items():
        lut_group[l] = g
    gmap = lut_group[lab]

    out = a.copy()
    for gi, (_, col, _) in enumerate(groups):
        m = gmap == gi
        # fill tiny gaps (anti-aliased line pixels inside the group)
        m = ndi.binary_closing(m, structure=struct, iterations=2) & (gray > 90) | m
        c = np.array(col, np.float32)
        out[m] = out[m] * (1 - ALPHA) + c * ALPHA
    res = Image.fromarray(out.clip(0, 255).astype(np.uint8))

    dr = ImageDraw.Draw(res)
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 62)
    for gi, (txt, col, pts) in enumerate(groups):
        if not txt:
            continue
        x, y = pts[0][0] * K, (pts[0][1] + 28) * K
        bb = dr.textbbox((0, 0), txt, font=font)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        bx0, by0 = x - w / 2 - 22, y - 8
        dr.rounded_rectangle([bx0, by0, bx0 + w + 44, by0 + h + 34], radius=14,
                             fill=(255, 255, 255), outline=(20, 40, 90), width=5)
        dr.text((x - w / 2, by0 + 12 - bb[1]), txt, font=font, fill=(20, 40, 90))
    res.save(os.path.join(OUT, f"{name}_barevne.png"), optimize=True)


for k, (f, g) in FLOORS.items():
    process(k, f, g)
