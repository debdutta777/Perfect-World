r"""Paints the books of the book street: 124 spines, 40 covers, 7 magazine sheets, and the lettering of the review signs.

    D:\TOOLS\venvs\render\Scripts\python.exe -I Tools/Art/textures/kit_bookstreet_books.py [--out D:\PWWork\artlab\tex] [--signs D:\PWWork\artlab\bookstreet\signs]

Sets T_prop_bookstreet_spines_* and T_prop_bookstreet_covers_* (2048 x 2048: BC, N, ORMH). Every title, writer and picture is invented and drawn
by code: no photograph, no download, no real publisher. Letters come from Hind Siliguri (Open Font Licence) through Windows' own text shaper,
because Bengali needs joined letters; Blender and Pillow break them. The same call gives the same pixels.
Cells: spines 32 columns x 4 rows, column 31 is the page edge. Covers 8 columns x 6 rows, 40 covers, cell 47 is the page edge.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import tempfile

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "..", "Content", "UIResources", "Fonts", "HindSiliguri")
SIZE = 2048
CLOTH = ["#7a2a26", "#20486e", "#2f5a3e", "#d8c79c", "#c98a2c", "#4a2f27", "#e8e0cc", "#8c3f22", "#5b6b34", "#3a3f4a", "#b8562c", "#e6b94e", "#6e4430", "#c6b48c", "#1f2a3c",
         "#a63b30", "#ddd2b4", "#5c7a92", "#94753f", "#efe9da", "#334e33", "#c7452f", "#486a8c", "#d59a4a"]
BANGLA = ["নদীর ওপারে আলো", "মেঘের খাতা", "শেষ ট্রামের যাত্রী", "বৃষ্টির দিনলিপি", "ছাদের বাগান", "লাল ঘুড়ির গল্প", "পুরনো শহরের মানচিত্র", "অঙ্কের মজা", "জোনাকির দেশে", "রাতের রেলগাড়ি",
          "পাখির ভাষা", "সহজ জ্যামিতি", "হারানো চাবি", "মাটির গান", "চায়ের কাপে ঝড়", "নীল দরজার বাড়ি", "গাছের ডাক্তার", "সাত রঙের সেতু", "ভোরের ঘাট", "রসায়নের সিঁড়ি", "একটি বেড়ালের ইতিহাস", "কুয়াশার চিঠি"]
ENGLISH = ["Tides and Ledgers", "A Handbook of Monsoons", "Chemistry, Slowly", "Lamps of the Lower City", "Physics for Class XI", "Quiet Engines", "Rivers at Low Water", "The Conductor's Notebook",
           "Rooftop Birds", "Algebra Without Fear", "Bridges and Weather", "The Kite Season", "Small Histories of Rain", "Machines That Mend", "Soil and Memory", "Statistics from Zero",
           "The Lantern Keepers", "Grammar of Stones", "Eleven Winters", "Maps for the Lost", "How Lime Heals", "The Tea Tasters", "Biology for Class XII", "Letters to a Ferry",
           "Clay, Straw, Water", "The Long Veranda", "Sixty Good Problems", "A Clock in the Rain", "Night Market", "The Salt Accountant"]
WRITER = ["R. Sanyalgupta", "M. Dewari", "A. Boral Sen", "T. Lahkar", "শ. মিত্রমল্লিক", "নী. দেবরায়", "I. Rahmatpuri", "K. Pakrasidas"]
SIGNS = [("stall_0", "পাতা ও মলাট", "PATA O MOLAT", "#5a2b20", "#e8c264"), ("stall_1", "কালির দাগ", "KALIR DAG BOOKS", "#5a2b20", "#e8c264"), ("stall_2", "পড়ুয়া কোণ", "PORUA KON", "#5a2b20", "#e8c264"),
         ("stall_3", "নতুন পুরনো বই", "NEW AND OLD BOOKS", "#5a2b20", "#e8c264"), ("stall_4", "ছেঁড়া পাতা সেলাই", "REBINDING WHILE YOU WAIT", "#5a2b20", "#e8c264"),
         ("college", "আলোকদীঘি মহাবিদ্যালয়", "ALOKDIGHI COLLEGE", "#3c3a36", "#d8b064"), ("shop_0", "সাতপাতা পুস্তকালয়", "SATPATA BOOKSHOP", "#22483a", "#f0e6c8"), ("shop_1", "কাগজ-কলম", "PAPER AND PENS", "#5c3822", "#f2dfb0")]
DRAW = r"""
param($job)
Add-Type -AssemblyName System.Drawing
$j = Get-Content -Raw -Encoding UTF8 $job | ConvertFrom-Json
$fonts = New-Object System.Drawing.Text.PrivateFontCollection
$fonts.AddFontFile($j.font)
$fam = $fonts.Families[0]
$fmt = New-Object System.Drawing.StringFormat; $fmt.Alignment = 'Center'; $fmt.LineAlignment = 'Center'
function Get-Col($h) { [System.Drawing.ColorTranslator]::FromHtml($h) }
foreach ($sheet in $j.sheets) {
  $b = New-Object System.Drawing.Bitmap ([int]$sheet.w), ([int]$sheet.h)
  $g = [System.Drawing.Graphics]::FromImage($b); $g.TextRenderingHint = 'AntiAlias'; $g.SmoothingMode = 'AntiAlias'
  $g.Clear((Get-Col $sheet.back))
  foreach ($o in $sheet.ops) {
    $br = New-Object System.Drawing.SolidBrush (Get-Col $o.c)
    if ($o.k -eq 'r') { $g.FillRectangle($br, [single]$o.x, [single]$o.y, [single]$o.w, [single]$o.h) }
    elseif ($o.k -eq 'e') { $g.FillEllipse($br, [single]$o.x, [single]$o.y, [single]$o.w, [single]$o.h) }
    elseif ($o.k -eq 'p') { $pts = @(); for ($i = 0; $i -lt $o.p.Count; $i += 2) { $pts += New-Object System.Drawing.PointF ([single]$o.p[$i]), ([single]$o.p[$i + 1]) }; $g.FillPolygon($br, [System.Drawing.PointF[]]$pts) }
    else {
      $size = [single]$o.s
      do { $f = New-Object System.Drawing.Font $fam, $size, 1, 2
           if ($o.wrap) { $m = $g.MeasureString($o.t, $f, [int]$o.w, $fmt); $ok = ($m.Height -le $o.h) } else { $m = $g.MeasureString($o.t, $f); $ok = ($m.Width -le $o.w) }
           if (-not $ok) { $size = $size * 0.92 } } while (-not $ok -and $size -gt 7)
      $st = $g.Save(); $g.TranslateTransform([single]($o.x + 0), [single]($o.y + 0)); $g.RotateTransform([single]$o.turn)
      $g.DrawString($o.t, $f, $br, (New-Object System.Drawing.RectangleF ([single](-$o.w / 2 - 4)), ([single](-$o.h / 2)), ([single]($o.w + 8)), ([single]$o.h)), $fmt); $g.Restore($st)
    }
  }
  $b.Save($sheet.path); $g.Dispose(); $b.Dispose()
}
"""


def ink_for(c):
    v = int(c[1:3], 16) * .3 + int(c[3:5], 16) * .59 + int(c[5:7], 16) * .11
    return "#f1e4bd" if v < 128 else "#33241c"


def text(t, x, y, w, h, s, c, turn=0, wrap=False):
    return dict(k="t", t=t, x=x, y=y, w=w, h=h, s=s, c=c, turn=turn, wrap=wrap)


def rect(x, y, w, h, c):
    return dict(k="r", x=x, y=y, w=w, h=h, c=c)


def titles(rng, n):
    pool, out = [], []
    while len(out) < n:
        if not pool:
            pool = BANGLA + ENGLISH
            rng.shuffle(pool)
        out.append(pool.pop())
    return out


def spines():
    rng, ops = random.Random(2042), []
    names = titles(rng, 124)
    for i in range(128):
        col, row = i % 32, i // 32
        x, y, w, h = col * 64, row * 512, 64, 512
        if col == 31:                                             # page edges
            ops.append(rect(x, y, w, h, "#e6dcc2"))
            for _ in range(90):
                ops.append(rect(x + rng.random() * 63, y, 1, h, rng.choice(["#d2c6a6", "#c9bc9a", "#efe7d2", "#dbcfb0"])))
            continue
        c = rng.choice(CLOTH)
        ink, kind = ink_for(c), rng.random()
        ops.append(rect(x, y, w, h, c))
        if kind < .35:                                            # half cloth with a label
            lab = "#ece2c8" if ink == "#f1e4bd" else "#7a2a26"
            ops += [rect(x, y + 84, w, 270, lab), rect(x, y + 78, w, 3, ink), rect(x, y + 357, w, 3, ink)]
            ink2 = ink_for(lab)
        elif kind < .7:                                           # gilt bands
            for q in (36, 46, 398, 408, 470):
                ops.append(rect(x, y + q, w, 4, "#c9a24c"))
            ink2 = ink
        else:                                                     # a modern jacket: two colours
            d = rng.choice(CLOTH)
            cut = rng.choice([70, 360, 400])
            ops.append(rect(x, y + cut, w, 512 - cut, d))
            ink2 = ink if cut > 300 else ink_for(d)
        t = names.pop()
        bn = ord(t[0]) > 0x900
        ops.append(text(t, x + 32, y + 218, 262, 60, 44 if bn else 38, ink2, 90))
        ops.append(text(rng.choice(WRITER), x + 32, y + 432, 62, 26, 15, ink_for(c) if kind < .7 else "#f1e4bd" if rng.random() < .5 else "#33241c"))
        ops.append(dict(k="e", x=x + 24, y=y + 478, w=16, h=16, c="#c9a24c"))
    return ops


def picture(rng, x, y, w, h, kind, a, b, c):
    """Small poster-like drawings: sun and river, kite, tram, leaf, houses, waves, geometry, moon."""
    o = [rect(x, y, w, h, a)]
    if kind == 0:
        o += [dict(k="e", x=x + w * .3, y=y + h * .15, w=w * .4, h=w * .4, c=b)] + [rect(x, y + h * (.55 + .09 * i), w, h * .045, c) for i in range(5)]
    elif kind == 1:
        o += [dict(k="p", p=[x + w * .5, y + h * .1, x + w * .8, y + h * .42, x + w * .5, y + h * .74, x + w * .2, y + h * .42], c=b), dict(k="p", p=[x + w * .5, y + h * .1, x + w * .8, y + h * .42, x + w * .5, y + h * .42], c=c),
              dict(k="p", p=[x + w * .49, y + h * .74, x + w * .53, y + h * .74, x + w * .7, y + h, x + w * .66, y + h], c=c)]
    elif kind == 2:
        o += [rect(x + w * .12, y + h * .3, w * .76, h * .42, b), rect(x + w * .12, y + h * .56, w * .76, h * .16, c)] + [rect(x + w * (.17 + .175 * i), y + h * .36, w * .12, h * .15, a) for i in range(4)]
        o += [dict(k="e", x=x + w * q, y=y + h * .68, w=w * .14, h=w * .14, c="#2b2622") for q in (.22, .62)] + [rect(x, y + h * .84, w, h * .03, c)]
    elif kind == 3:
        o += [dict(k="p", p=[x + w * .5, y + h * .05, x + w * .78, y + h * .4, x + w * .5, y + h * .92, x + w * .22, y + h * .4], c=b), rect(x + w * .49, y + h * .1, w * .02, h * .9, c)]
        o += [dict(k="p", p=[x + w * .5, y + h * q, x + w * .7, y + h * (q - .1), x + w * .5, y + h * (q + .025)], c=c) for q in (.35, .5, .65)]
    elif kind == 4:
        for i in range(5):
            q = rng.uniform(.3, .65)
            o += [rect(x + w * .2 * i, y + h * q, w * .19, h * (1 - q), b if i % 2 else c)] + [rect(x + w * (.2 * i + .05), y + h * (q + .08 + .13 * k), w * .09, h * .07, a) for k in range(3)]
    elif kind == 5:
        o += [dict(k="e", x=x + w * (.2 * i + .01), y=y + h * (.1 + .22 * j), w=w * .18, h=w * .18, c=b if (i + j) % 2 else c) for j in range(4) for i in range(5)]
    elif kind == 6:
        o += [dict(k="p", p=[x + w * .15, y + h * .85, x + w * .85, y + h * .85, x + w * .15, y + h * .2], c=b), dict(k="e", x=x + w * .4, y=y + h * .15, w=w * .45, h=w * .45, c=c)]
    else:
        o += [dict(k="e", x=x + w * .5, y=y + h * .08, w=w * .3, h=w * .3, c=b), dict(k="p", p=[x, y + h, x + w * .35, y + h * .45, x + w * .6, y + h * .75, x + w * .8, y + h * .5, x + w, y + h * .8, x + w, y + h], c=c)]
    return o


def covers():
    rng, ops = random.Random(77), []
    names = titles(rng, 48)
    for i in range(48):
        x, y, w, h = (i % 8) * 256, (i // 8) * 341, 256, 341
        if i == 47:
            ops.append(rect(x, y, w, h, "#e6dcc2"))
            for _ in range(160):
                ops.append(rect(x, y + rng.random() * 340, w, 1, rng.choice(["#d2c6a6", "#c9bc9a", "#efe7d2", "#dbcfb0"])))
            continue
        a, b, c = rng.sample(CLOTH, 3)
        ops.append(rect(x, y, w, h, a))
        t = names.pop()
        ink, bn = ink_for(a), ord(t[0]) > 0x900
        if i % 5 == 4:                                            # plain cloth, gilt frame
            ops += [rect(x + 18, y + 18, 220, 3, "#c9a24c"), rect(x + 18, y + 320, 220, 3, "#c9a24c"), rect(x + 18, y + 18, 3, 304, "#c9a24c"), rect(x + 235, y + 18, 3, 304, "#c9a24c")]
            ops.append(text(t, x + 128, y + 120, 190, 130, 46, ink, 0, True))
            ops.append(text(rng.choice(WRITER), x + 128, y + 280, 190, 40, 20, ink))
        else:
            low = i % 2
            ops += picture(rng, x + 14, y + (108 if low else 14), 228, 180, (i * 3 + i // 8) % 8, rng.choice(["#efe6d0", "#1f2a3c", "#e6b94e", "#d9e0d8", "#c7452f"]), b, c)
            ops.append(text(t, x + 128, y + (56 if low else 244), 232, 86, 42 if bn else 36, ink, 0, True))
            ops.append(text(rng.choice(WRITER), x + 128, y + 316, 220, 34, 19, ink))
        ops.append(rect(x, y, 5, h, "#2a211c"))
    return ops


def finish(folder, name, raw, seed):
    img = cv2.imread(raw).astype(np.float32) / 255
    rng = np.random.default_rng(seed)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32), (0, 0), .8)
    broad = cv2.GaussianBlur(rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32), (0, 0), 24)
    broad /= broad.std()
    img = img * .80 + img.mean(2, keepdims=True) * .20           # sun and hands take the edge off printing ink
    img = np.clip(img * (1 + .035 * grain + .03 * broad)[..., None], .02, .93)
    height = grain * .25
    if name == "spines":                                          # rounded backs: the normal turns across each cell
        u = (np.arange(SIZE) % 64 + .5) / 32 - 1
        nx = np.broadcast_to(.75 * u ** 3, (SIZE, SIZE)).copy()
        nx[:, 31 * 64:] = 0
        img *= (1 - .28 * np.abs(np.broadcast_to(u, (SIZE, SIZE))) ** 6)[..., None]
    else:
        nx = np.zeros((SIZE, SIZE), np.float32)
        hinge = np.arange(SIZE) % 256
        img[:, (hinge > 11) & (hinge < 15)] *= .8
    gy, gx = np.gradient(height)
    n = np.dstack([nx - gx * .5, gy * .5, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    rough = np.clip(.52 + .06 * broad + .05 * grain, .3, .8)

    def save(suffix, rgb):
        ok, data = cv2.imencode(".png", np.clip(rgb[..., ::-1] * 255 + .5, 0, 255).astype(np.uint8) if rgb.shape[2] == 3 else np.clip(rgb[..., [2, 1, 0, 3]] * 255 + .5, 0, 255).astype(np.uint8))
        path = os.path.join(folder, f"T_prop_bookstreet_{name}_{suffix}.png")
        with open(path + ".new", "wb") as f:
            f.write(data.tobytes())
        os.replace(path + ".new", path)
    one = np.ones((SIZE, SIZE), np.float32)
    save("BC", np.dstack([img[..., ::-1], one]))
    save("N", n * .5 + .5)
    save("ORMH", np.dstack([one, rough, 0 * one, one * .5]))
    lin = np.where(img <= .04045, img / 12.92, ((img + .055) / 1.055) ** 2.4)[..., ::-1]
    with open(os.path.join(folder, f"T_prop_bookstreet_{name}.json"), "w", encoding="utf-8") as f:
        json.dump(dict(tile_m=1.0, mean_linear=[round(float(v), 4) for v in lin.reshape(-1, 3).mean(0)]), f)
    print("SET", name, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=r"D:\PWWork\artlab\tex")
    ap.add_argument("--signs", default=r"D:\PWWork\artlab\bookstreet\signs")
    a = ap.parse_args()
    os.makedirs(a.signs, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        sheets = [dict(path=os.path.join(tmp, "spines.png"), w=SIZE, h=SIZE, back="#000000", ops=spines()), dict(path=os.path.join(tmp, "covers.png"), w=SIZE, h=SIZE, back="#000000", ops=covers())]
        for name, bn, en, back, ink in SIGNS:
            wide = 2048 if name.startswith(("college", "shop")) else 1024
            sheets.append(dict(path=os.path.join(a.signs, name + ".png"), w=wide, h=320, back=back, ops=[rect(12, 12, wide - 24, 5, ink), rect(12, 303, wide - 24, 5, ink), rect(12, 12, 5, 296, ink), rect(wide - 17, 12, 5, 296, ink),
                                                                                                text(bn, wide / 2, 124, wide - 110, 230, 122, ink), text(en, wide / 2, 256, wide - 110, 80, 54, ink)]))
        job, ps = os.path.join(tmp, "job.json"), os.path.join(tmp, "draw.ps1")
        with open(job, "w", encoding="utf-8") as f:
            json.dump(dict(font=os.path.abspath(os.path.join(FONT, "HindSiliguri-SemiBold.ttf")), sheets=sheets), f, ensure_ascii=False)
        with open(ps, "w", encoding="utf-8") as f:
            f.write(DRAW)
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps, job], check=True)
        finish(a.out, "spines", sheets[0]["path"], 1)
        finish(a.out, "covers", sheets[1]["path"], 2)


main()
