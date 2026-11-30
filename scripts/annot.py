import os, math
from PIL import Image, ImageDraw, ImageFont
B = "c:/Users/krist/Documents/Kikin/Projekty/Code AI/AI agents__/Agent na půdorysy/Klienti/Francova/Půdorysy/"
OUT = B + "n1_chyby"; os.makedirs(OUT, exist_ok=True)
K = 2.48
RED = (220, 30, 30); ORG = (235, 130, 0)
FT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 64)
FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 50)
# file: [ (color, box_xy(display), title, sub, [circles (cx,cy,r) display]) ]
A = {
 "1PP": ("1PP.jpg", [(RED, (1240, 110), "1  Elevator shaft missing",
        "The projection in the wall is drawn, but the shaft itself is not.", [(1175, 375, 70)])]),
 "1NP": ("1NP.jpg", [(ORG, (930, 1030), "Check: room 1.14 / 1.15",
        "Source schedule: 1.14 = storage, 1.15 = bathroom,\nbut the source drawing shows the bathroom fixtures in 1.14.\nThe n1 plan follows the drawing - please confirm.", [(1285, 625, 60)])]),
 "2NP": ("n1.jpg", [(RED, (1100, 110), "2  Elevator shaft missing",
        "Source drawing for 2.NP (D_1_1_5, 5/2022) is an older version\nwithout the elevator - please confirm / send the current drawing.", [(1200, 430, 75)])]),
 "3NP": ("3NP.jpg", [
        (RED, (240, 110), "3  Kitchen unit missing in 3.04",
         "Drawn in the source drawing; mirrored room 3.22 has it.", [(530, 495, 70)]),
        (ORG, (780, 1040), "4  Extra thin lines",
         "Not in the source drawing (between 3.08 / 3.09 and 3.13 / 3.19).", [(775, 628, 55), (1295, 628, 55)])]),
}
def arrow(d, p, q, col, w=9):
    d.line([p, q], fill=col, width=w)
    ang = math.atan2(q[1] - p[1], q[0] - p[0]); L = 45
    pts = [q, (q[0] - L * math.cos(ang - 0.4), q[1] - L * math.sin(ang - 0.4)),
              (q[0] - L * math.cos(ang + 0.4), q[1] - L * math.sin(ang + 0.4))]
    d.polygon(pts, fill=col)
for name, (f, items) in A.items():
    im = Image.open(B + "n1/" + f).convert("RGB"); d = ImageDraw.Draw(im)
    for col, (bx, by), t, s, circ in items:
        bx, by = bx * K, by * K
        tb = d.textbbox((0, 0), t, font=FT); sb = d.multiline_textbbox((0, 0), s, font=FS, spacing=14)
        w = max(tb[2], sb[2]) + 70; h = tb[3] + sb[3] + 90
        box = [bx, by, bx + w, by + h]
        d.rounded_rectangle(box, radius=20, fill=(255, 255, 255), outline=col, width=8)
        d.text((bx + 35, by + 25), t, font=FT, fill=col)
        d.multiline_text((bx + 35, by + 40 + tb[3]), s, font=FS, fill=(30, 30, 30), spacing=14)
        for cx, cy, r in circ:
            cx, cy, r = cx * K, cy * K, r * K
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=12)
            # arrow from nearest box edge point to circle edge
            px = min(max(cx, box[0] + 40), box[2] - 40); py = box[3] if cy > box[3] else box[1]
            ang = math.atan2(cy - py, cx - px)
            arrow(d, (px, py), (cx - (r + 10) * math.cos(ang), cy - (r + 10) * math.sin(ang)), col)
    im.save(f"{OUT}/{name}_chyby.png", optimize=True)
    im.resize((1600, 1131)).save(f"prev_{name}.png")
print("ok")
