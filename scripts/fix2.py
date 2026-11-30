import numpy as np
from PIL import Image
B = "c:/Users/krist/Documents/Kikin/Projekty/Code AI/AI agents__/Agent na půdorysy/Klienti/Francova/Půdorysy/"
K = 2.48
P = lambda v: int(round(v * K))
a = np.asarray(Image.open(B + "n1/n1.jpg").convert("RGB")).copy()
o = a.copy()                       # untouched original for copying pieces
G = o.mean(axis=2)
s3 = np.asarray(Image.open(B + "n1/3NP.jpg").convert("RGB"))

# ---- 1) elevator in 2.01 ----
# clear old right door, posts, canopy and the glazing stub up to the wing wall
a[P(389):P(475), P(1084):P(1231)] = 255
# glazing: replicate a clean glazing column from between the columns
gcol = o[P(426):P(456), P(1030):P(1030) + 1]
a[P(426):P(456), P(1084):P(1150)] = np.minimum(a[P(426):P(456), P(1084):P(1150)], gcol)
# new steel column (copy of the existing one at ~1072-1082)
cx0 = P(1066) + int(np.nonzero(G[P(440), P(1066):P(1090)] < 100)[0][0])
cx1 = P(1066) + int(np.nonzero(G[P(440), P(1066):P(1090)] < 100)[0][-1]) + 1
col = o[P(426):P(456), cx0:cx1]
w = cx1 - cx0
a[P(426):P(456), P(1156) - w:P(1156)] = np.minimum(a[P(426):P(456), P(1156) - w:P(1156)], col)
# shaft copied from 3NP: left wall at 3NP x≈1193 -> 1156, top wall aligned to wing top wall
top_wing = P(380) + int(np.nonzero(G[P(380):P(400), P(1255)] < 100)[0][0])
top3 = P(388) + int(np.nonzero(s3[P(388):P(400), P(1230)].mean(axis=1) < 100)[0][0])
left3 = P(1188) + int(np.nonzero(s3[P(430), P(1188):P(1200)].mean(axis=1) < 100)[0][0])
sh = s3[top3 - 4:top3 + P(78), left3 - 4:P(1268)]
y0 = top_wing - 4; x0 = P(1156) - 4
h_, w_ = sh.shape[:2]
reg = a[y0:y0 + h_, x0:x0 + w_]
a[y0:y0 + h_, x0:x0 + w_] = np.minimum(reg, sh)
print("shaft", x0, y0, w_, h_, "col", cx0, cx1)

# ---- 2) installation shaft in 2.20 kitchen corner ----
yr = P(590)
wallL = P(1540) + int(np.nonzero(G[yr, P(1540):P(1590)] < 60)[0][0])     # inner face of right wall
topB = P(560) + int(np.nonzero(G[P(560):P(590), P(1500)] > 200)[0][0])   # bottom of top wall
cbot = P(598) + int(np.nonzero(G[P(598):P(612), P(1530)] < 200)[0][-1]) + 1  # counter front line
d = P(14)
ys, ye = topB, cbot + 2
xs = P(1505)
a[ys:ye, xs - d:wallL - d] = o[ys:ye, xs:wallL]          # shift sink + dishwasher left
a[ys:ye, wallL - d:wallL] = 0                            # shaft block attached to the wall
print("inst shaft", wallL - d, wallL, ys, ye)
Image.fromarray(a).save(B + "n1_opraveno/n1.jpg", quality=95)
# merge shaft's right side with the wing wall (close seam / gap)
b = np.asarray(Image.open(B + "n1_opraveno/n1.jpg").convert("RGB")).copy()
Gb = b.mean(axis=2)
yy = P(420)
gapL = P(1226) + int(np.nonzero(Gb[yy, P(1226):P(1235)] < 60)[0][0])   # first black right of the inner white gap
wallR = P(1236) + int(np.nonzero(Gb[P(455), P(1236):P(1260)] < 60)[0][0])  # wing vertical wall face
b[top_wing:P(461), gapL:wallR] = 0
Image.fromarray(b).save(B + "n1_opraveno/n1.jpg", quality=95)
print("filled", gapL, wallR)
