"""T_renew_brickpaint: the renewed brick wall after its new coat of oxide paint, as the old secretariat wears it. Paint covers brick and
joint alike, so the joint is a sunk line clearly darker than the brick, never a pale one. Made only from our own T_renew_brick set.

  python pack_brickpaint.py D:\\PWWork\\artlab\\tex          needs numpy and Pillow (D:\\TOOLS\\venvs\\render)
"""
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter

folder = sys.argv[1]
src = np.asarray(Image.open(f"{folder}/T_renew_brick_BC.png")).astype(np.float32) / 255.0
brick = np.asarray(Image.open(f"{folder}/T_renew_brick_BC.png").split()[3].filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255.0
grey = src[..., :3].mean(-1)
inside = src[..., 3] > 0.95
tone = np.where(inside, (grey - grey[inside].mean()) / grey[inside].std(), 0.0).clip(-2.5, 2.5)
value = (0.78 + 0.062 * tone * brick) * (0.66 + 0.34 * brick)   # each brick takes the paint a little differently; the joint lies in shadow
bc = np.stack([value] * 3 + [np.ones_like(value)], -1)
Image.fromarray((bc * 255 + 0.5).astype(np.uint8), "RGBA").save(f"{folder}/T_renew_brickpaint_BC.png")
for suffix in ("N", "ORMH"):
    shutil.copyfile(f"{folder}/T_renew_brick_{suffix}.png", f"{folder}/T_renew_brickpaint_{suffix}.png")
linear = float(np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4).mean())
with open(f"{folder}/T_renew_brickpaint.json", "w", encoding="utf-8") as f:
    json.dump(dict(tile_m=1.9, mean_linear=[round(linear, 4)] * 3), f)
print("OK", linear)
