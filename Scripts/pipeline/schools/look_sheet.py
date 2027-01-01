"""Copy the finished look pictures with clear names and join them on one labelled sheet. look_sheet.py <renders> <out>"""
import shutil
import sys
from PIL import Image, ImageDraw, ImageFont
SHOTS = [("lalkuthi_gate", "Lalkuthi Government School: the gate"), ("lalkuthi_court", "Lalkuthi: central court and heart spire"), ("lalkuthi_bird", "Lalkuthi: bird's view"),
         ("rajhansa_gate", "Rajhansa House: the gate"), ("rajhansa_court", "Rajhansa House: lake court and heart spire"), ("rajhansa_bird", "Rajhansa House: bird's view"),
         ("classroom", "Classroom: the lesson stands in the air"), ("library", "Living library"), ("arena", "Practice arena"),
         ("lalkuthi_court_dusk", "Lalkuthi in the evening"), ("rajhansa_lake_dusk", "Rajhansa House in the evening")]
src, out = sys.argv[1:3]
W, H, G, T = 960, 540, 24, 46
sheet = Image.new("RGB", (3 * W + 4 * G, 110 + 4 * (H + T + G)), "#F4F1E8")
d = ImageDraw.Draw(sheet)
f = lambda s, b="": ImageFont.truetype(f"C:/Windows/Fonts/segoeui{b}.ttf", s)
d.text((G, 14), "Schools of Kolkata, 2042", font=f(46, "b"), fill="#22282A")
d.text((G, 70), "Design pictures made in Blender from the real campus plans. They are not pictures of the game.", font=f(24), fill="#55605F")
for i, (name, label) in enumerate(SHOTS):
    shutil.copy(f"{src}/{name}.png", f"{out}/{i + 1:02d}_{name}.png")
    x, y = G + i % 3 * (W + G), 116 + i // 3 * (H + T + G)
    sheet.paste(Image.open(f"{src}/{name}.png").convert("RGB").resize((W, H), Image.LANCZOS), (x, y))
    d.text((x, y + H + 6), f"{i + 1}. {label}", font=f(26, "b"), fill="#22282A")
sheet.save(f"{out}/SHEET.jpg", quality=90)
