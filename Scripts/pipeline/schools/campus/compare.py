"""One sheet that compares the two schools that stand, each view side by side: compare.py. Reads the final pictures of both, writes results/schools/TWO_SCHOOLS.jpg."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = "D:/PWWork/results/schools"
PAIRS = (("The way in", "01_gate_day", "01_gate_day"), ("The heart", "02_court_day", "03_court_day"), ("Golden evening", "03_tower_golden", "02_lake_golden"), ("Rainy night", "04_court_rainy_night", "04_lake_rainy_night"),
         ("A Class XI room", "06_class_xi", "07_class_xi"), ("The library", "08_library", "09_library"), ("The great hall", "10_assembly_hall", "11_theatre"), ("The practice arena", "12_arena", "13_arena"))
W, H, GAP, TOP, ROW = 940, 529, 20, 150, 46
font = lambda size, bold=False: ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if bold else ""), size)
sheet = Image.new("RGB", (2 * W + 3 * GAP, TOP + len(PAIRS) * (H + ROW) + GAP), (18, 24, 34))
draw = ImageDraw.Draw(sheet)
for i, (name, note) in enumerate((("Lalkuthi Government School", "Free. A garden tower in the city"), ("Rajhansa House", "The most expensive. White wings over a lake"))):
    draw.text((GAP + i * (W + GAP), 14), name, (240, 238, 230), font(40, True))
    draw.text((GAP + i * (W + GAP), 70), note, (170, 196, 200), font(26))
draw.text((GAP, 108), "Pictures from the game, run from the editor (not yet a packaged game).", (150, 156, 166), font(20))
missing = 0
for j, (title, *names) in enumerate(PAIRS):
    y = TOP + j * (H + ROW)
    draw.text((GAP, y + 6), title, (226, 206, 160), font(25, True))
    for i, (school, name) in enumerate(zip(("lalkuthi", "rajhansa"), names)):
        path = f"{ROOT}/{school}/final/{name}.png"
        if not os.path.exists(path):
            print("missing", path)
            missing += 1
            continue
        sheet.paste(Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS), (GAP + i * (W + GAP), y + ROW - 2))
sheet.save(f"{ROOT}/TWO_SCHOOLS.jpg", quality=88)
print("sheet", sheet.size, "missing", missing)
