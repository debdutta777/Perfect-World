"""Makes every picture the Slate front end loads: cut-corner frames, diamonds, icons, corner work, logo sizes, backdrops.

Run from anywhere:  python Tools/Art/ui/export_ui.py [frames] [icons] [creation] [crests] [logo] [backdrops] [app]     (no word: all of them)
Colours and shapes come from screens.py and logo.py. Icons, corner work and logo go through headless Chrome (SVG to PNG);
the rest is drawn here. Frames and diamonds come in two sizes, one and two pixels for each Slate unit: Slate's own nine-slice
needs the first, and SPWPlate draws the second when the interface is scaled up, so the edges stay crisp from 720p to 4K.
"""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import creation_art
import crest_art
import screens
from logo import lockup

ROOT = Path(__file__).resolve().parents[3]
LOOK = ROOT / 'Content/UIResources/Look'
BRAND = ROOT / 'Content/UIResources/Brand'
RENDERS = Path('D:/PWWork/results/mahakaran/step3_building')
WORK = Path('D:/PWWork/ui_design/out/export')
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
AA = 8          # supersampling inside this script

def rgba(c):
    """'#rrggbb', '#rrggbb/alpha' -> four floats 0..1"""
    c, _, a = c.partition('/')
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] + [float(a) if a else 1.0])

def bleed(im, rounds=6):
    """Copies colour into the clear pixels next to a shape, so filtering never pulls in black."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb, alpha = a[..., :3].copy(), a[..., 3]
    known = alpha > 0
    for _ in range(rounds):
        s = np.zeros_like(rgb); n = np.zeros(alpha.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(known, (dy, dx), (0, 1)); s += np.roll(rgb, (dy, dx), (0, 1)) * k[..., None]; n += k
        new = ~known & (n > 0)
        rgb[new] = s[new] / n[new][:, None]; known |= new
    return Image.fromarray(np.dstack([rgb, alpha]).round().astype(np.uint8), 'RGBA')

def shrink(im, size):
    """Lanczos on premultiplied colour."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:]
    ch = [np.asarray(Image.fromarray(a[..., i], 'F').resize(size, Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1); safe = np.where(al > 1 / 512, al, 1)
    rgb = np.dstack([np.clip(c / safe, 0, 1) for c in ch[:3]]) * (al > 1 / 512)[..., None]
    return bleed(Image.fromarray((np.dstack([rgb, al]) * 255).round().astype(np.uint8), 'RGBA'))

def mask(size, polygon, tex):
    im = Image.new('L', (size[0] * AA, size[1] * AA)); k = tex * AA
    ImageDraw.Draw(im).polygon([(x * k - .5, y * k - .5) for x, y in polygon], fill=255)
    return np.asarray(im.resize(size, Image.BOX)).astype(np.float64) / 255

def ramp(stops, n, hold):
    """Vertical colour ramp over n rows; the first and last 'hold' rows are the frame's fixed corners and keep one colour."""
    t = np.clip((np.arange(n) + .5 - hold) / max(1, n - 2 * hold), 0, 1); stops = [rgba(s) for s in stops]
    x = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(t, x, [s[i] for s in stops]) for i in range(4)], 1)

def frame(name, c, edge, fill, w=1.5, inner=None):
    """A nine-slice cut-corner plate. c cut, w edge width, all in Slate units. inner: a second line inside the first."""
    m = c + 4; u = 2 * m + 24
    for tex in (1, 2): plate(LOOK / f'frame_{name}_{tex}x.png', c, edge, fill, w, inner, m, u, tex)
    print(f'frame_{name}: cut {c}, margin {m}, {u} units')

def plate(path, c, edge, fill, w, inner, m, u, tex):
    n = u * tex
    def cut(i, cc): return [(i + cc, i), (u - i - cc, i), (u - i, i + cc), (u - i, u - i - cc), (u - i - cc, u - i), (i + cc, u - i), (i, u - i - cc), (i, i + cc)]
    slope = 2 - math.sqrt(2)                       # keeps the edge equally wide along the cut
    out, mid = mask((n, n), cut(0, c), tex), mask((n, n), cut(w, c - w * slope), tex)
    e, f = ramp(edge, n, m * tex)[:, None, :], ramp(fill, n, m * tex)[:, None, :]
    layers = [(out - mid, e), (mid, f)]
    if inner:
        iw, icol = inner; deep = mask((n, n), cut(w + iw, c - (w + iw) * slope), tex)
        layers = [(out - mid, e), (mid - deep, rgba(icol)[None, None, :]), (deep, f)]
    pre = sum(np.clip(k, 0, 1)[..., None] * np.concatenate([np.broadcast_to(l[..., :3] * l[..., 3:], (n, n, 3)), np.broadcast_to(l[..., 3:], (n, n, 1))], 2) for k, l in layers)
    a = pre[..., 3:]; rgb = np.where(a > 1e-4, pre[..., :3] / np.maximum(a, 1e-4), 0)
    bleed(Image.fromarray((np.concatenate([rgb, a], 2) * 255).round().astype(np.uint8), 'RGBA')).save(path)

BRASS = ('#e9c47e', '#8b6229', '#d8ab5b'); SOFT = ('#e0b566/.55', '#e0b566/.22'); LIT = ('#8ff5e8', '#24a79c')
PLATE = ('#0b3037', '#061f25')
def frames():
    LOOK.mkdir(parents=True, exist_ok=True)
    frame('panel', 20, BRASS, PLATE)
    frame('inset', 12, SOFT, ('#07272e', '#051b20'), 1.2)
    # Everything that can be pressed has the same 12 unit cut, so one focus ring fits all of it.
    frame('card', 12, SOFT, PLATE)
    frame('card_hover', 12, ('#f3d596', '#b98a45'), ('#10424a', '#092e35'))
    frame('card_pressed', 12, ('#c79a50', '#8b6229'), ('#062329', '#04191e'), 2)
    frame('card_lit', 12, LIT, ('#0f4b4f', '#07292f'), 2)
    frame('card_lit_hover', 12, ('#c4fff6', '#3fd0c2'), ('#146067', '#0a3940'), 2)
    frame('card_off', 12, ('#4b6a6a/.45', '#4b6a6a/.3'), ('#07242a/.85', '#051b20/.85'), 1.2)
    frame('gold', 12, BRASS, ('#f8dc9f', '#d29f4b'))
    frame('gold_hover', 12, ('#fff3d0', '#d8ab5b'), ('#fff0c8', '#e6b862'))
    frame('gold_pressed', 12, ('#8b6229', '#a97a35'), ('#cf9f52', '#b98639'), 2)
    frame('row', 12, ('#e0b566/.35', '#e0b566/.2'), ('#10424a/.75', '#0a3138/.75'), 1.2)
    frame('row_pressed', 12, ('#c79a50', '#8b6229'), ('#062329/.9', '#04191e/.9'), 1.5)
    frame('focus', 12, ('#fffaf0', '#fffaf0'), ('#04171b/0', '#04171b/0'), 2.2, (1.4, '#04171b/.8'))
    # Edges alone, drawn over a picture that fills a card (the doorways).
    clear = ('#04171b/0', '#04171b/0')
    frame('edge', 12, SOFT, clear)
    frame('edge_hover', 12, ('#f3d596', '#b98a45'), clear, 2)
    frame('edge_lit', 12, LIT, clear, 2)
    frame('field', 8, ('#4b6a6a', '#4b6a6a'), ('#041a1f', '#04171b'), 1.2)
    frame('field_hover', 8, ('#e0b566', '#b98a45'), ('#062329', '#041a1f'), 1.2)
    frame('field_focus', 8, ('#fffaf0', '#fffaf0'), ('#062329', '#041a1f'), 2)
    # Soft shadow: 40 units of blur around a dark plate.
    m = 48; u = 2 * m + 16; im = Image.new('L', (u, u)); ImageDraw.Draw(im).rectangle((30, 30, u - 31, u - 31), fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(13))); z = np.zeros((u, u, 3), np.uint8)
    Image.fromarray(np.dstack([z, a]), 'RGBA').save(LOOK / 'frame_shadow.png')
    # Soft round light, white; the game tints it.
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = np.clip(np.hypot(x, y), 0, 1); g = (1 - r) ** 2.4
    Image.fromarray(np.dstack([np.full((256, 256, 3), 255, np.uint8), (g * 255).astype(np.uint8)]), 'RGBA').save(LOOK / 'light_256.png')
    diamonds()

def diamonds():
    """Turned squares. 52 units for ranks and steps, 28 for the small counters, 10 for the mark between menu words."""
    def one(name, u, side, ring, fill, w, tex=0):
        if not tex: return [one(name, u, side, ring, fill, w, k) for k in (1, 2)]
        n = u * tex; h = side / math.sqrt(2); C = u / 2
        d = lambda r: [(C, C - r), (C + r, C), (C, C + r), (C - r, C)]
        out, mid = mask((n, n), d(h), tex), mask((n, n), d(h - w * math.sqrt(2)), tex)
        yy, xx = np.mgrid[0:n, 0:n]; t = np.clip((yy + .5) / n * u, C - h, C + h); t = ((t - (C - h)) / (2 * h))[..., None]
        f0, f1, e = rgba(fill[0]), rgba(fill[-1]), rgba(ring); f = f0 * (1 - t) + f1 * t
        E = np.broadcast_to(e, f.shape); kO, kI = np.clip(out - mid, 0, 1)[..., None], mid[..., None]
        pre = kO * np.dstack([E[..., :3] * E[..., 3:], E[..., 3:]]) + kI * np.dstack([f[..., :3] * f[..., 3:], f[..., 3:]])
        a = pre[..., 3:]; rgb = np.where(a > 1e-4, pre[..., :3] / np.maximum(a, 1e-4), 0)
        bleed(Image.fromarray((np.dstack([rgb, a]) * 255).round().astype(np.uint8), 'RGBA')).save(LOOK / f'diamond_{name}_{n}.png')
    one('off', 52, 36, '#4b6a6a', ('#17383d',), 2)
    one('off_here', 52, 36, '#e0b566', ('#17383d',), 2)
    one('owned', 52, 36, '#e0b566', ('#ffe9b8', '#cf9743'), 2)
    one('proposed', 52, 36, '#8ff5e8', ('#8ff5e8', '#24a79c'), 2)
    one('step_here', 52, 34, '#53d9ca', ('#0f5a5c',), 2)
    one('step_done', 52, 34, '#e0b566', ('#a97a35',), 2)
    one('step_ahead', 52, 34, '#4b6a6a', ('#04171b/.35',), 2)
    one('ring', 60, 42, '#fffaf0', ('#ffffff/0',), 2)
    one('pip_off', 32, 20, '#4b6a6a', ('#04171b/.3',), 2)
    one('pip_on', 32, 20, '#e0b566', ('#ffe9b8', '#cf9743'), 2)
    one('mark', 12, 7, '#e0b566', ('#e0b566',), 1)

def chrome(name, body, w, h, scale=1):
    WORK.mkdir(parents=True, exist_ok=True); page = WORK / f'{name}.html'; png = WORK / f'{name}.png'; png.unlink(missing_ok=True)
    page.write_text(f'<meta charset=utf-8><style>*{{margin:0;padding:0}}body{{width:{w}px;height:{h}px;overflow:hidden}}svg{{display:block}}</style>{body}', encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--user-data-dir=D:\\PWWork\\ui_design\\.chrome',
                    '--allow-file-access-from-files', '--default-background-color=00000000', f'--force-device-scale-factor={scale}',
                    f'--window-size={max(w, 520)},{max(h, 200)}', f'--screenshot={png}', page.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(png).convert('RGBA').crop((0, 0, w * scale, h * scale))

def icons(only=None):
    """Every icon of screens.py as white line work on clear ground, in three sizes; the game tints it and picks the size."""
    LOOK.mkdir(parents=True, exist_ok=True)
    shapes = {**screens.ICON, **creation_art.ICON}; names = list(only or shapes); cell = 48
    style = 'fill:none;stroke:#fff;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round'
    row = '<div style="display:flex">' + ''.join(f'<svg width={cell} height={cell} viewBox="0 0 48 48" style="{style}">{shapes[n]}</svg>' for n in names) + '</div>'
    sheet = chrome('icons', row, cell * len(names), cell, 8)
    for i, n in enumerate(names):
        big = np.asarray(sheet.crop((i * cell * 8, 0, (i + 1) * cell * 8, cell * 8))).copy(); big[..., :3] = 255
        for px in (32, 64, 128, 192):
            a = Image.fromarray(big[..., 3]).resize((px, px), Image.LANCZOS)
            Image.merge('RGBA', [Image.new('L', (px, px), 255)] * 3 + [a]).save(LOOK / f'icon_{n}_{px}.png')
    if only: return
    corner = screens.corner(120).split('</svg>')[0].split('>', 1)[1]
    big = chrome('corner', f'<svg width=120 height=120 viewBox="0 0 120 120" fill="none" stroke="#e0b566" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{corner}</svg>', 120, 120, 8)
    for px in (64, 88, 120, 168, 240): shrink(big, (px, px)).save(LOOK / f'corner_{px}.png')
    print('icons', *names)

def crests():
    """The twelve school crests in colour."""
    LOOK.mkdir(parents=True, exist_ok=True)
    for name in crest_art.CREST:
        big = chrome(f'crest_{name}', crest_art.crest(name), 120, 120, 8)
        for h in (48, 64, 104, 128, 192, 256): shrink(big, (h, h)).save(LOOK / f'crest_{name}_{h}.png', optimize=True)
    print('crests', *crest_art.CREST)

WINDOW_HEIGHTS, DOOR_HEIGHTS = (156, 233, 350, 466), (167, 250, 375, 500)     # 720p, 1080p, 1440p and twice 1080p
def creation():
    """The seven-pane window in layers and the doorways of the New Life screens."""
    LOOK.mkdir(parents=True, exist_ok=True)
    W, H = creation_art.BOX[2:]
    for layer in creation_art.WINDOW:
        big = chrome(f'window_{layer}', creation_art.window_layer(layer), W, H, 6)
        for h in WINDOW_HEIGHTS: shrink(big, (round(W * h / H), h)).save(LOOK / f'window_{layer}_{h}.png')
    for name in creation_art.DOORS:
        for lit in (True, False):
            big = chrome(f'door_{name}', creation_art.door(name, lit), 336, 250, 6).convert('RGB')
            for h in DOOR_HEIGHTS: big.resize((round(336 * h / 250), h), Image.LANCZOS).save(LOOK / f'door_{name}_{"lit" if lit else "dim"}_{h}.png', optimize=True)
    print('creation', *creation_art.WINDOW, *creation_art.DOORS)

def logos():
    svg = lockup('stack', 'full', 't'); W, H = (float(v) for v in svg.split('viewBox="0 0 ')[1].split('"')[0].split())
    # 60 units of room on every side hold the soft shadow that keeps the letters clear of a bright sky.
    P = 60; w, hh = round(W + 2 * P), round(H + 2 * P)
    big = chrome('logo_stack', f'<div style="padding:{P}px">{svg.replace("<svg", f"<svg width={round(W)} height={round(H)}", 1)}</div>', w, hh, 3)
    a = np.asarray(big).astype(np.float32) / 255; al = a[..., 3]
    dark = np.asarray(Image.fromarray((np.roll(al, 34, 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(54))).astype(np.float32) / 255 * .8
    out = al + dark * (1 - al); rgb = a[..., :3] * (al / np.maximum(out, 1e-3))[..., None]
    big = Image.fromarray((np.dstack([rgb, out]) * 255).round().astype(np.uint8), 'RGBA')
    for h in (210, 300, 443, 650, 886): shrink(big, (round(h * w / hh), h)).save(BRAND / f'logo_stack_{h}.png')
    m = lockup('mark', 'flat', 'tt', True).replace('viewBox="0 0 560.00 560"', 'viewBox="30 24 500 500"')
    big = np.asarray(chrome('mark', f'<div style="color:#fff">{m.replace("<svg", "<svg width=512 height=512", 1)}</div>', 520, 512, 2).crop((0, 0, 1024, 1024))).copy()
    for px in (48, 64, 128):
        a = Image.fromarray(big[..., 3]).resize((px, px), Image.LANCZOS)
        Image.merge('RGBA', [Image.new('L', (px, px), 255)] * 3 + [a]).save(BRAND / f'mark_ink_{px}.png')
    print('logo', W, H)

def css_gradient(h, stops):
    """A CSS vertical gradient: positions in percent, colours mixed premultiplied."""
    t = (np.arange(h) + .5) / h; p = [s[1] / 100 for s in stops]; c = np.array([rgba(s[0]) for s in stops]); c[:, :3] *= c[:, 3:]
    return np.stack([np.interp(t, p, c[:, i]) for i in range(4)], 1)[:, None, :]

def save_graded(img, path):
    """Half a level of noise hides banding in the smooth sky."""
    r = np.random.default_rng(7); n = r.random(img.shape) - r.random(img.shape)
    Image.fromarray(np.clip(img * 255 + n * .7, 0, 255).round().astype(np.uint8), 'RGB').save(path, optimize=True)
    print(path.name, path.stat().st_size // 1024, 'KB')

def backdrops():
    W, H = 1920, 1080; src = Image.open(RENDERS / '1_across_the_water.png').convert('RGB')
    # The same move, grade and veils as title() in screens.py: the picture sinks 84 pixels so the sky has room for the logo.
    s = 1.02; inv = (1 / s, 0, W / 2 - W / 2 / s, 0, 1 / s, H - (H + 84) / s)
    im = np.asarray(src.transform((W, H), Image.AFFINE, inv, Image.BICUBIC)).astype(np.float64) / 255
    im = np.clip((im - .5) * 1.08 + .5, 0, 1)
    lum = im @ np.array([.213, .715, .072]); im = np.clip(lum[..., None] + (im - lum[..., None]) * 1.08, 0, 1)
    def over(img, veil): return img * (1 - veil[..., 3:]) + veil[..., :3]
    im = over(im, css_gradient(H, [('#04202a', 0), ('#06323f', 10), ('#083e4a/.80', 27), ('#f0a65c/.42', 41), ('#f0a65c/.12', 52), ('#031c22/.06', 64), ('#031a20/.62', 74), ('#021216/.95', 100)]))
    y, x = np.mgrid[0:H, 0:W] + .5
    vig = np.clip((np.hypot((x - W / 2) / 1200, (y - H / 2) / 900) - .6) / .4, 0, 1)[..., None] * .6
    im = over(im, np.dstack([rgba('#020e12')[:3] * vig, vig]))
    glow = np.clip(1 - np.hypot((x - W / 2) / 700, (y - H * .22) / 420) / .7, 0, 1)[..., None] * .20
    im = over(im, np.dstack([rgba('#53d9ca')[:3] * glow, glow]))
    save_graded(im, BRAND / 'backdrop_title_1080.png')
    # Behind settings, saved games and the five steps of New Life: our own views, out of focus and dark.
    for name, view in (('soft', '6_along_the_road'), ('court', 'b3_court'), ('path', '3_footpath'), ('garden', 'm5_garden'), ('water', '2_across_the_water_centre')):
        soft = Image.open(RENDERS / f'{view}.png').convert('RGB').resize((960, 540), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.2))
        im = np.asarray(soft).astype(np.float64) / 255 * .7
        lum = im @ np.array([.213, .715, .072]); im = lum[..., None] + (im - lum[..., None]) * .8
        im = over(im, css_gradient(540, [('#031418/.90', 0), ('#041b20/.80', 45), ('#031216/.93', 100)]))
        save_graded(im, BRAND / f'backdrop_{name}_540.png')

def app():
    """Program icon and the picture Windows shows while the game starts."""
    (ROOT / 'Build/Windows').mkdir(parents=True, exist_ok=True)
    (ROOT / 'Build/Windows/Application.ico').write_bytes((BRAND / 'PerfectWorld.ico').read_bytes())
    W, H = 640, 360; y, x = np.mgrid[0:H, 0:W] + .5; r = np.clip(np.hypot((x - W / 2) / 420, (y - H * .42) / 300), 0, 1)[..., None]
    im = rgba('#0b3a42')[:3] * (1 - r) + rgba('#04171b')[:3] * r
    base = Image.fromarray((im * 255 + np.random.default_rng(3).random(im.shape) - .5).clip(0, 255).round().astype(np.uint8), 'RGB').convert('RGBA')
    logo = Image.open(BRAND / 'logo_stack_300.png'); base.alpha_composite(logo, ((W - logo.width) // 2, 28))
    (ROOT / 'Content/Splash').mkdir(exist_ok=True); base.convert('RGB').save(ROOT / 'Content/Splash/Splash.bmp')

JOBS = {'frames': frames, 'icons': icons, 'creation': creation, 'crests': crests, 'logo': logos, 'backdrops': backdrops, 'app': app}
if __name__ == '__main__':
    for job in sys.argv[1:] or JOBS: JOBS[job]()
