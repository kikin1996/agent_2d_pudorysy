import sys
from PIL import Image, ImageDraw, ImageFont
src, out, x0, y0, x1, y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
im = Image.open(src).convert("RGB").resize((2000, 1414))
im = im.crop((x0, y0, x1, y1))
s = 1600 / im.width
im = im.resize((1600, int(im.height * s)))
d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
step = 50 if x1 - x0 < 900 else 100
for x in range((x0 // step + 1) * step, x1, step):
    X = (x - x0) * s; d.line([X, 0, X, im.height], fill=(255, 0, 0), width=1); d.text((X + 2, 2), str(x), fill=(255, 0, 0), font=f)
for y in range((y0 // step + 1) * step, y1, step):
    Y = (y - y0) * s; d.line([0, Y, im.width, Y], fill=(255, 0, 0), width=1); d.text((2, Y + 2), str(y), fill=(255, 0, 0), font=f)
im.save(out)
