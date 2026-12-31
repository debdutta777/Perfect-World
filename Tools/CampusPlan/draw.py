"""Draws the campus plans written by `pwcampus dump`.

    python draw.py plans.tsv out_folder

Writes plans.png (all twelve at one scale) and one larger picture per school. It draws the finished plan and
decides nothing: every position comes from the core.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

GRASS, LAWN, PAVED, PATH, WALL, INK = '#B9CE94', '#A3C27C', '#E3D8C2', '#EADFC9', '#7A6A55', '#2B2A26'
GROUND = {'running_track': '#C4674A', 'football_ground': '#86B45E', 'cricket_ground': '#93BE68', 'courts': '#5B8FA8', 'swimming_pool': '#D8D2C4',
          'pond': '#6FA9BE', 'lake': '#5F9DB8', 'garden': '#C2D68C', 'kitchen_garden': '#B4B36A', 'lawn': LAWN, 'forecourt': PAVED, 'assembly_ground': '#E8CFA6',
          'pod_stop': '#C9C6BF', 'hover_court': '#39506B', 'archery_ground': '#8DB866', 'hockey_ground': '#6FAF74', 'riding_ground': '#D3B98A', 'plaza': PAVED, 'parking': '#C9C6BF'}
TREE = {'rain_tree': '#4C7A35', 'banyan': '#40692F', 'neem': '#6B9A48', 'krishnachura': '#C9653F', 'debdaru': '#3F7043', 'sal': '#5D8B3E', 'mango': '#557F36',
        'palm': '#7FA653', 'jarul': '#A58BBE'}
ROOF = {'leaf_roof': '#7E9C63', 'garden_tower': '#BF6B4C', 'solar_street': '#D9A441', 'river_docks': '#6E8796', 'stadium_rim': '#C96B3B', 'lantern_houses': '#5E8F76',
        'light_shells': '#6A5FA0', 'sun_petals': '#D8B13A', 'particle_ring': '#5B6A78', 'tree_houses': '#8A6B45', 'lake_terraces': '#3F7F86', 'floating_wings': '#E9E6DC'}
NAMES = {'assembly_ground': 'Assembly', 'running_track': '', 'football_ground': 'Track and football', 'cricket_ground': 'Cricket', 'courts': 'Courts', 'swimming_pool': 'Pool', 'pond': 'Pond',
         'lake': 'Lake', 'garden': 'Garden', 'kitchen_garden': 'Kitchen garden', 'pod_stop': 'Pods', 'hover_court': 'Hover court', 'forecourt': '', 'archery_ground': 'Archery', 'hockey_ground': 'Hockey', 'riding_ground': 'Riding'}


def font(size, bold=False):
    try:
        return ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if bold else 'segoeui.ttf'), max(8, int(size)))
    except OSError:
        return ImageFont.load_default()


def points(cells):
    values = [int(c) for c in cells]
    return list(zip(values[0::2], values[1::2]))


def read(path):
    schools = []
    for line in open(path, encoding='utf-8'):
        c = line.rstrip('\n').split('\t')
        if c[0] == 'school':
            schools.append({'name': c[1], 'id': c[2], 'style': c[3], 'area': int(c[4]), 'idea': c[5], 'ground': [], 'path': [], 'wing': [], 'door': [], 'tree': [], 'gate': [], 'device': []})
        elif c[0] == 'boundary':
            schools[-1]['boundary'] = points(c[1:])
        elif c[0] == 'ground':
            schools[-1]['ground'].append((c[2], (int(c[3]), int(c[4])), int(c[5]), points(c[6:])))
        elif c[0] == 'path':
            schools[-1]['path'].append((c[2], int(c[3]), points(c[4:])))
        elif c[0] == 'wing':
            schools[-1]['wing'].append((c[1], c[2], int(c[3]), c[4] == '1', (int(c[5]), int(c[6])), int(c[7]), int(c[8]), int(c[9]), points(c[10:])))
        elif c[0] == 'door':
            schools[-1]['door'].append(tuple(int(v) for v in c[1:]))
        elif c[0] == 'tree':
            schools[-1]['tree'].append((c[1], int(c[2]), int(c[3]), int(c[4]), c[5] == '1'))
        elif c[0] == 'device':
            schools[-1]['device'].append((c[2], [int(v) for v in c[3:7]], c[7], [int(v) for v in c[8:12]], points(c[12:])))
        elif c[0] == 'gate':
            schools[-1]['gate'].append((c[1], int(c[2]), int(c[3]), int(c[4])))
    return schools


def shade(colour, amount):
    v = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(max(0, min(255, int(x * amount))) for x in v)


def draw_plan(school, metres_w, metres_h, scale, labels):
    ss = 2
    k = scale * ss / 100.0
    width, height = int(metres_w * scale * ss), int(metres_h * scale * ss)
    xs = [p[0] for p in school['boundary']]
    ys = [p[1] for p in school['boundary']]
    ox = (width - (max(xs)) * k) / 2
    oy = (height + (max(ys)) * k) / 2
    at = lambda p: (ox + p[0] * k, oy - p[1] * k)
    img = Image.new('RGB', (width, height), '#F4F1E9')
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon([at(p) for p in school['boundary']], fill=GRASS)

    order = {'garden': 0, 'kitchen_garden': 0, 'lawn': 0}
    soft = [g for g in school['ground'] if g[0] in order]
    hard = [g for g in school['ground'] if g[0] not in order]
    for use, centre, turn, outline in soft:
        d.polygon([at(p) for p in outline], fill=GROUND.get(use, LAWN), outline=shade(GROUND.get(use, LAWN), .85))
    water = ('pond', 'lake')  # under islands, walks and decks
    for use, centre, turn, outline in hard:
        if use in water:
            d.polygon([at(p) for p in outline], fill=GROUND[use], outline=shade(GROUND[use], .8))
    for use, centre, turn, outline in hard:
        if use in ('forecourt', 'assembly_ground', 'pod_stop', 'plaza', 'parking'):
            d.polygon([at(p) for p in outline], fill=GROUND[use])
    for kind, w, pts in school['path']:
        colour = '#CFCBC2' if kind == 'road' else PATH
        r = w * k / 2
        line = [at(p) for p in pts]
        d.line(line, fill=colour, width=max(1, int(2 * r)), joint='curve')
        for x, y in line:
            d.ellipse([x - r, y - r, x + r, y + r], fill=colour)
    for use, centre, turn, outline in hard:
        if use in ('forecourt', 'assembly_ground', 'pod_stop', 'plaza', 'parking') + water:
            continue
        poly = [at(p) for p in outline]
        d.polygon(poly, fill=GROUND.get(use, LAWN), outline=shade(GROUND.get(use, '#888888'), .8))
        # A few white lines so each ground reads as what it is.
        co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        local = lambda u, v: at((centre[0] + u * co - v * si, centre[1] + u * si + v * co))
        white = (255, 255, 255, 190)
        lw = max(1, int(k * 30))
        length = max(math.dist(outline[0], outline[1]), 1)
        depth = math.dist(outline[1], outline[2]) if len(outline) == 4 else 0
        if use == 'running_track':
            for inset in (400, 800):
                ring = [at((centre[0] + (p[0] - centre[0]) * (1 - inset / 8000), centre[1] + (p[1] - centre[1]) * (1 - inset / 4600))) for p in outline] if turn % 180 == 0 else \
                       [at((centre[0] + (p[0] - centre[0]) * (1 - inset / 4600), centre[1] + (p[1] - centre[1]) * (1 - inset / 8000))) for p in outline]
                d.line(ring + [ring[0]], fill=(255, 255, 255, 110), width=lw)
        elif use in ('football_ground', 'hockey_ground'):
            d.line(poly + [poly[0]], fill=white, width=lw)
            d.line([local(0, -depth / 2), local(0, depth / 2)], fill=white, width=lw)
            x, y = local(0, 0); r = 915 * k
            d.ellipse([x - r, y - r, x + r, y + r], outline=white, width=lw)
        elif use == 'cricket_ground':
            d.polygon([local(-150, -1100), local(150, -1100), local(150, 1100), local(-150, 1100)], fill='#D8C28E')
        elif use == 'courts':
            n = max(1, round(length / 1900))
            for i in range(n):
                u = (i + .5) * length / n - length / 2
                a, b = 750, min(depth / 2 - 200, 1400)
                box = [local(u - a, -b), local(u + a, -b), local(u + a, b), local(u - a, b)]
                d.line(box + [box[0]], fill=white, width=lw)
                d.line([local(u - a, 0), local(u + a, 0)], fill=white, width=lw)
        elif use == 'swimming_pool':
            a, b = length / 2 - 300, depth / 2 - 400
            d.polygon([local(-a, -b), local(a, -b), local(a, b), local(-a, b)], fill='#4FB3D0')
            for i in range(1, 6):
                v = -b + i * 2 * b / 6
                d.line([local(-a, v), local(a, v)], fill=(255, 255, 255, 120), width=max(1, lw // 2))

    d.line([at(p) for p in school['boundary']] + [at(school['boundary'][0])], fill=WALL, width=max(2, int(k * 90)))
    small = [t for t in school['tree'] if not t[4]]
    for species, x, y, r, great in small:
        cx, cy = at((x, y)); r *= k
        d.ellipse([cx - r * .8, cy - r * .7, cx + r * 1.2, cy + r * 1.3], fill=(30, 40, 20, 50))
    for species, x, y, r, great in small:
        cx, cy = at((x, y)); r *= k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TREE.get(species, '#5D8B3E'), outline=shade(TREE.get(species, '#5D8B3E'), .8))

    roof = ROOF.get(school['style'], '#A9503A')
    for bid, name, floors, arcade, centre, turn, length, depth, outline in school['wing']:
        drop = (floors * 4 if floors else 11) * 45 * k
        d.polygon([(x + drop, y + drop) for x, y in (at(p) for p in outline)], fill=(40, 36, 30, 80))
    for bid, name, floors, arcade, centre, turn, length, depth, outline in school['wing']:
        colour = '#8C93A0' if not floors else roof
        if bid == 'practice_hall':
            colour = '#3E4A6B'
        if arcade:
            colour = '#%02X%02X%02X' % shade(roof, 1.35)
        poly = [at(p) for p in outline]
        d.polygon(poly, fill=colour, outline=shade(colour, .65))
        if len(outline) == 4:
            co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            half = length / 2 - (depth / 2 if floors and not arcade else 0)
            a, b = (centre[0] - half * co, centre[1] - half * si), (centre[0] + half * co, centre[1] + half * si)
            d.line([at(a), at(b)], fill=shade(colour, 1.25), width=max(1, int(k * 40)))
    for x, y, lx, ly in school['door']:
        cx, cy = at((x, y)); r = max(1.5, 120 * k)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#FFF7D6', outline='#5A4632')
    for species, x, y, r, great in school['tree']:
        if great:
            cx, cy = at((x, y)); r *= k
            d.ellipse([cx - r * .85, cy - r * .85, cx + r * 1.15, cy + r * 1.15], fill=(30, 40, 20, 60))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TREE[species] + 'E0', outline=shade(TREE[species], .7), width=max(1, int(k * 40)))
    teal = (24, 190, 178, 255)
    for kind, (x, y, radius, floor), ground, (x0, y0, x1, y1), outline in school['device']:
        if kind == 'floating_bridge':
            d.line([at((x0, y0)), at((x1, y1))], fill=(24, 90, 96, 255), width=max(2, int(400 * k)))
            d.line([at((x0, y0)), at((x1, y1))], fill=teal, width=max(1, int(150 * k)))
        elif kind == 'heart_spire':
            for r, fill in ((radius * 2.2, (24, 190, 178, 90)), (radius, teal), (radius * .4, (255, 255, 255, 255))):
                cx, cy = at((x, y)); r = max(2, r * k)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
        elif kind == 'canopy':
            line = [at(p) for p in outline + outline[:1]]
            d.polygon(line, fill=(255, 220, 130, 60))
            for a, b in zip(line, line[1:]):
                n = max(1, int(math.dist(a, b) / (9 * ss)))
                for i in range(n):
                    u, v = i / n, (i + .55) / n
                    d.line([(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v)], fill='#8A6B2F', width=max(1, int(k * 60)))
        elif kind == 'rain_veil':
            for use, centre, turn, edge in school['ground']:
                if use == ('running_track' if ground == 'running_track' else 'assembly_ground'):
                    d.line([at(p) for p in edge + edge[:1]], fill=teal, width=max(1, int(k * 90)))
    for role, x, y, w in school['gate']:
        cx, cy = at((x, y)); r = max(4, w * k * .7)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#D13B2E' if role == 'main' else '#F0B429' if role == 'pod' else '#FFFFFF', outline=INK, width=max(1, int(ss)))

    def text(point, words, size, bold=False):
        f = font(size * ss, bold)
        x, y = at(point)
        box = d.textbbox((x, y), words, font=f, anchor='mm')
        d.rounded_rectangle([box[0] - 3 * ss, box[1] - 1 * ss, box[2] + 3 * ss, box[3] + 1 * ss], 3 * ss, fill=(255, 253, 246, 205))
        d.text((x, y), words, font=f, fill=INK, anchor='mm')
    if labels:
        for use, centre, turn, outline in school['ground']:
            if NAMES.get(use, ''):
                text(centre, NAMES[use], labels)
        seen = {}
        for wing in school['wing']:
            seen.setdefault(wing[0], []).append(wing)
        for wings in seen.values():
            biggest = max(wings, key=lambda w: w[6] * w[7])
            text(biggest[4], biggest[1], labels, True)
    return img.resize((width // ss, height // ss), Image.LANCZOS)


def main():
    schools = read(sys.argv[1])
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    big_w = max(max(p[0] for p in s['boundary']) for s in schools) / 100 + 16
    scale, head, cols = 1.5, 78, 4
    pw = int(big_w * scale)
    row_h = [max(max(p[1] for p in s['boundary']) for s in schools[at:at + cols]) / 100 + 16 for at in range(0, len(schools), cols)]
    tops = [90 + int(sum(h * scale + head + 20 for h in row_h[:n])) for n in range(len(row_h) + 1)]
    sheet = Image.new('RGB', (cols * (pw + 20) + 20, tops[-1]), '#F4F1E9')
    d = ImageDraw.Draw(sheet)
    d.text((24, 14), 'The twelve campuses, all at one scale', font=font(34, True), fill=INK)
    d.text((24, 54), 'Red dot main gate, yellow dot pod gate. Dark blue hall: the practice arena, the same in every school. Teal: heart spire, floating bridges, edge of the rain veils. Dashed line: a shared roof.', font=font(17), fill='#555048')
    for i, s in enumerate(schools):
        x, y = 20 + (i % cols) * (pw + 20), tops[i // cols]
        d.text((x + 4, y), '%d. %s' % (i + 1, s['name']), font=font(24, True), fill=INK)
        d.text((x + 4, y + 31), '%.1f hectares' % (s['area'] / 10000), font=font(17), fill='#555048')
        words, line, lines = s['idea'].split(), '', []
        for word in words:
            if d.textlength(line + ' ' + word, font=font(15)) > pw - 130:
                lines.append(line); line = word
            else:
                line = (line + ' ' + word).strip()
        lines.append(line)
        for n, line in enumerate(lines[:2]):
            d.text((x + 122, y + 32 + n * 19), line, font=font(15), fill='#555048')
        sheet.paste(draw_plan(s, big_w, row_h[i // cols], scale, 0), (x, y + head))
        w = max(p[0] for p in s['boundary']) / 100 + 12
        h = max(p[1] for p in s['boundary']) / 100 + 12
        draw_plan(s, w, h, 3.4, 11).save(os.path.join(out, '%02d_%s.png' % (i + 1, s['id'].split('.')[1])))
    sheet.save(os.path.join(out, 'plans.png'))


main()
