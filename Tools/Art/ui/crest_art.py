"""The crests of the twelve schools (Docs/SCHOOLS.md): one original emblem each, drawn here as paths. export_ui.py turns them
into pictures (job "crests"). A crest carries the last part of the school's institution ID, so the game needs no table.

Each is a flat enamel badge: a brass rim, the two uniform colours of the school as the field, one sign made from its name or
its place, and one thin teal line of campus energy. They copy no real school, coat of arms or brand. The outline says nothing
about worth: it only keeps twelve badges easy to tell apart at 40 pixels."""
import math

BRASS, BRIGHT, DEEP, TEAL, IVORY = '#e0b566', '#ffe3a6', '#8b6229', '#53d9ca', '#f7ecd4'

def pt(r, deg, cx=60, cy=60): return cx + r * math.cos(math.radians(deg)), cy - r * math.sin(math.radians(deg))
def poly(points): return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in points) + 'Z'
def ngon(n, r, turn=90): return poly([pt(r, turn + i * 360 / n) for i in range(n)])

# Outlines at three insets: rim, inner edge of the rim, field.
def seal(r): return f'M{60 - r} 60A{r} {r} 0 1 1 {60 + r} 60A{r} {r} 0 1 1 {60 - r} 60Z'
def octagon(r): return ngon(8, r * 1.055, 22.5)
def hexagon(r): return ngon(6, r * 1.09, 90)
def shield(r):
    k = r / 54
    p = lambda x, y: f'{60 + (x - 60) * k:.2f} {60 + (y - 60) * k:.2f}'
    return f'M{p(12, 14)}L{p(108, 14)}L{p(108, 62)}C{p(108, 90)} {p(84, 104)} {p(60, 115)}C{p(36, 104)} {p(12, 90)} {p(12, 62)}Z'
def pane(r):
    """The pointed pane of the game's own window."""
    k = r / 54
    p = lambda x, y: f'{60 + (x - 60) * k:.2f} {60 + (y - 60) * k:.2f}'
    return f'M{p(60, 4)}C{p(92, 18)} {p(110, 42)} {p(110, 70)}L{p(110, 112)}L{p(10, 112)}L{p(10, 70)}C{p(10, 42)} {p(28, 18)} {p(60, 4)}Z'

def tree(x, y, s, leaf, trunk):
    o = f'<path d="M{x - 3 * s} {y}C{x - 2 * s} {y - 12 * s} {x - 6 * s} {y - 18 * s} {x - 14 * s} {y - 24 * s}M{x} {y}V{y - 26 * s}M{x + 3 * s} {y}C{x + 2 * s} {y - 12 * s} {x + 6 * s} {y - 18 * s} {x + 14 * s} {y - 24 * s}" stroke="{trunk}" stroke-width="{3.6 * s}" fill="none" stroke-linecap="round"/>'
    for dx, dy, r in ((-17, -27, 11), (17, -27, 11), (-8, -37, 12), (9, -37, 12), (0, -29, 13)):
        o += f'<circle cx="{x + dx * s}" cy="{y + dy * s}" r="{r * s}" fill="{leaf}"/>'
    return o

def petals(n, r0, r1, w, fill, turn=90, extra=''):
    o = ''
    for i in range(n):
        a = turn + i * 360 / n
        x0, y0 = pt(r0, a); x1, y1 = pt(r1, a); m = (r0 + r1) / 2
        lx, ly = pt(m, a + w); rx, ry = pt(m, a - w)
        o += f'<path d="M{x0:.2f} {y0:.2f}Q{lx:.2f} {ly:.2f} {x1:.2f} {y1:.2f}Q{rx:.2f} {ry:.2f} {x0:.2f} {y0:.2f}Z" fill="{fill}" {extra}/>'
    return o

def wave(y, x0=6, x1=114, a=4, n=4):
    s = (x1 - x0) / n; o = f'M{x0} {y}'
    for i in range(n): o += f'q{s / 4:.2f} {-a} {s / 2:.2f} 0t{s / 2:.2f} 0'
    return o

line = lambda d, c, w: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
fill = lambda d, c: f'<path d="{d}" fill="{c}"/>'

# id: outline, top field, lower field, how the field is split, the sign
def nabapara(a, b):   # the great leaf roof over the rain tree
    return (tree(60, 88, 1.08, '#7fd6a0', IVORY) + line('M24 60C32 34 46 25 60 21C74 25 88 34 96 60', BRASS, 4)
            + line('M30 92H90', IVORY, 4) + line('M38 100H82', TEAL, 3))
def lalkuthi(a, b):   # the tower of learning gardens behind the small gate
    o = ''
    for i, w in enumerate((15, 19, 23, 27)):
        y = 26 + i * 13
        o += fill(f'M{60 - w} {y + 9}L{60 - w + 3} {y}H{60 + w - 3}L{60 + w} {y + 9}Z', IVORY) + line(f'M{60 - w + 5} {y + 10.8}H{60 + w - 5}', TEAL, 2.2)
    return (line('M60 12V25', BRASS, 3) + f'<circle cx="60" cy="13" r="4" fill="{TEAL}"/>' + o
            + fill('M30 100V84H47V90A13 13 0 0 1 73 90V84H90V100H73V92A13 13 0 0 0 47 92V100Z', BRASS))
def sonajhuri(a, b):  # five wings under a gold canopy, and the falling yellow flowers of the name
    o = ''.join(fill(f'M{25 + i * 15} 98V{66 - (2 - abs(i - 2)) * 3}H{35 + i * 15}V98Z', IVORY) for i in range(5))
    o += line('M18 58C34 44 46 42 60 42C74 42 86 44 102 58', BRIGHT, 6)
    for x, y in ((38, 30), (49, 23), (60, 31), (71, 23), (82, 30)): o += f'<circle cx="{x}" cy="{y}" r="4.6" fill="#f2c230"/>'
    return o + line('M26 104H94', TEAL, 3)
def ghatkinara(a, b): # a boat hull that is also half a gear, over the river
    o = ''
    for i in range(7):
        x, y = pt(33, i * 30, 60, 66); x2, y2 = pt(41, i * 30, 60, 66); o += line(f'M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}', BRASS, 8)
    o += line('M28 66A32 32 0 0 1 92 66', BRASS, 6) + line('M60 66V44M60 48L76 62', IVORY, 4)
    o += fill('M22 70H98L86 86H34Z', IVORY)
    return o + line(wave(95, 20, 100), TEAL, 3.4) + line(wave(104, 32, 88, 3, 3), TEAL, 2.6)
def purbasha(a, b):   # sunrise over the lanes of a track
    o = ''
    for i in range(9):
        x, y = pt(24, 10 + i * 20, 60, 62); x2, y2 = pt(37 if i % 2 else 42, 10 + i * 20, 60, 62); o += line(f'M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}', BRIGHT, 4)
    o += fill('M42 62A18 18 0 0 1 78 62Z', BRIGHT)
    for i, c in enumerate((IVORY, IVORY, TEAL)):
        r = 46 - i * 12; o += line(f'M{60 - r} {70 + i * 1}A{r} {r * .62:.1f} 0 0 0 {60 + r} {70 + i * 1}', c, 4.4)
    return o
def jonaki(a, b):     # a firefly over the pond
    o = f'<circle cx="60" cy="70" r="25" fill="{BRIGHT}" opacity=".22"/><circle cx="60" cy="70" r="17" fill="{BRIGHT}" opacity=".35"/>'
    o += fill('M60 44C36 24 22 32 24 44C26 56 46 56 60 50Z', IVORY) + fill('M60 44C84 24 98 32 96 44C94 56 74 56 60 50Z', IVORY)
    o += fill('M60 38C67 38 70 46 69 56C69 64 65 84 60 86C55 84 51 64 51 56C50 46 53 38 60 38Z', '#17352a') + fill('M51 60H69C68 70 65 84 60 86C55 84 52 70 51 60Z', BRIGHT)
    o += f'<circle cx="60" cy="33" r="6.500" fill="#17352a"/>' + line('M57 28C55 22 51 19 47 19M63 28C65 22 69 19 73 19', '#17352a', 2.6)
    return o + line(wave(99, 30, 90, 3.4, 3), TEAL, 3.2)
def chhobighar(a, b): # folded shells that open like a fan round a light stage
    o = ''; colours = ('#e8a13a', '#e06a4e', '#c94f7c', '#7f63c9', '#4a86d8', '#46b8b0', '#8cc46a')
    for i, c in enumerate(colours):
        a0, a1 = 172 - i * 23.4, 172 - (i + 1) * 23.4 + 1.6
        p = [pt(16, a0, 60, 82), pt(57, a0 - 1, 60, 82), pt(61, (a0 + a1) / 2, 60, 82), pt(57, a1 + 1, 60, 82), pt(16, a1, 60, 82)]
        o += fill(poly(p), c)
    return f'<g transform="translate(0 2) translate(60 82) scale(.86) translate(-60 -82)">{o}</g>' + fill('M46 84A14 14 0 0 1 74 84Z', IVORY) + line('M30 94H90', TEAL, 3.4) + line('M44 102H76', BRASS, 3)
def surjamukhi(a, b): # the sunflower with six great petals
    o = petals(12, 14, 46, 20, '#d98a1f', 75) + petals(6, 12, 50, 34, '#ffc93c', 90) + petals(6, 12, 44, 26, '#ffdf7e', 90)
    return o + f'<circle cx="60" cy="60" r="16" fill="#5a3a1c"/><circle cx="60" cy="60" r="16" fill="none" stroke="{BRASS}" stroke-width="2.500"/><circle cx="60" cy="60" r="7.500" fill="none" stroke="{TEAL}" stroke-width="3"/>'
def anweshan(a, b):   # the ring with a particle running round it, and the observatory
    o = f'<ellipse cx="60" cy="60" rx="45" ry="17" fill="none" stroke="{TEAL}" stroke-width="3.600" transform="rotate(-24 60 60)"/>'
    o += f'<ellipse cx="60" cy="60" rx="45" ry="17" fill="none" stroke="{IVORY}" stroke-width="3.600" transform="rotate(36 60 60)"/>'
    o += fill('M43 74V60A17 17 0 0 1 77 60V74Z', BRASS) + line('M60 60L73 41', '#232a30', 6) + line('M39 77H81', IVORY, 4.4)
    x, y = 60 + 45 * math.cos(math.radians(-24)), 60 + 45 * math.sin(math.radians(-24))
    return o + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.500" fill="#dffff9"/><circle cx="{x:.1f}" cy="{y:.1f}" r="10.500" fill="{TEAL}" opacity=".35"/>'
def shalbon(a, b):    # three tall sal trees, with a bridge between them
    o = ''
    for x, h, s in ((36, 40, .86), (84, 40, .86), (60, 22, 1.1)):
        o += line(f'M{x} 100V{h + 30 * s:.1f}', IVORY, 4.4 * s)
        for i in range(3):
            y = h + i * 13 * s; w = (12 + i * 4.500) * s
            o += fill(f'M{x} {y:.1f}C{x + w * .5:.1f} {y + 7 * s:.1f} {x + w:.1f} {y + 13 * s:.1f} {x + w:.1f} {y + 19 * s:.1f}H{x - w:.1f}C{x - w:.1f} {y + 13 * s:.1f} {x - w * .5:.1f} {y + 7 * s:.1f} {x} {y:.1f}Z', ('#8fd08a', '#6dbb74', '#4fa466')[i])
    return o + line('M26 86Q48 94 60 86Q72 94 94 86', TEAL, 3.4) + line('M26 101H94', BRASS, 3.4)
def dighirpar(a, b):  # a sail that is an open page, over the lake
    o = fill('M57 18V76H26C30 52 42 30 57 18Z', IVORY) + fill('M63 26C78 34 90 54 93 76H63Z', '#bfe6e2') + line('M60 14V84', BRASS, 4)
    o += line('M36 66H52M42 56H52M47 46H52', '#1f6f74', 2.6) + line('M68 66H86M68 56H82M68 46H76', '#1f6f74', 2.6)
    return o + fill('M24 82H96L88 91H32Z', BRASS) + line(wave(99, 22, 98), TEAL, 3.4) + line(wave(107, 36, 84, 3, 3), TEAL, 2.4)
def rajhansa(a, b):   # a royal swan with raised wings over still water
    o = fill('M34 82C28 66 34 50 48 42C44 52 47 58 52 60C52 48 60 38 74 34C68 44 69 52 74 57C82 63 84 74 76 82Z', IVORY)
    o += line('M75 76C90 70 92 58 84 50C78 44 79 34 87 31', IVORY, 7) + f'<circle cx="87" cy="31" r="5.500" fill="{IVORY}"/>' + fill('M91 28L103 33L91 35.500Z', BRASS)
    o += f'<circle cx="88.500" cy="30" r="1.500" fill="#18213f"/>' + line('M42 72C48 76 58 76 66 70', '#b9c2da', 2.6) + line('M46 63C51 67 58 67 64 62', '#b9c2da', 2.6)
    return o + line('M24 88H96', TEAL, 3.4) + line('M36 96H84', BRASS, 3) + line('M48 103H72', BRASS, 2.4)

CREST = {
'nabapara_vidyalaya': (shield, '#1f2f55', '#2f5f8f', 'chevron', nabapara),
'lalkuthi_government': (seal, '#7d2b20', '#5c1d16', 'plain', lalkuthi),
'sonajhuri_government': (octagon, '#6b4a2f', '#4a3120', 'half', sonajhuri),
'ghatkinara_technical': (hexagon, '#3b4a57', '#22394a', 'half', ghatkinara),
'purbasha_sports': (seal, '#d2502b', '#8f2f16', 'half', purbasha),
'jonaki_vidyapith': (pane, '#2c6b50', '#1f4d3a', 'half', jonaki),
'chhobighar_arts': (octagon, '#28336a', '#1b234c', 'plain', chhobighar),
'surjamukhi_academy': (hexagon, '#2f6330', '#204a26', 'plain', surjamukhi),
'anweshan_science': (seal, '#2b3036', '#1b1f24', 'plain', anweshan),
'shalbon_heights': (shield, '#1d4531', '#123022', 'half', shalbon),
'dighirpar_international': (pane, '#1f6f74', '#14474d', 'half', dighirpar),
'rajhansa_house': (hexagon, '#1c2750', '#101833', 'plain', rajhansa),
}

def crest(name):
    """The whole badge as an SVG in a 120 box."""
    outline, top, low, split, sign = CREST[name]
    cuts = {'half': 'M0 76H120V120H0Z', 'chevron': 'M0 96L60 66L120 96V120H0Z', 'plain': ''}
    g = f'''<defs><linearGradient id="rim" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff0c8"/><stop offset=".38" stop-color="{BRASS}"/><stop offset=".7" stop-color="{DEEP}"/><stop offset="1" stop-color="#d8ab5b"/></linearGradient>
<radialGradient id="shine" cx=".5" cy=".18" r=".85"><stop offset="0" stop-color="#fff" stop-opacity=".26"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></radialGradient>
<clipPath id="field"><path d="{outline(48)}"/></clipPath></defs>'''
    o = [g, f'<path d="{outline(54)}" fill="url(#rim)"/>', f'<path d="{outline(50.2)}" fill="#04171b"/>', '<g clip-path="url(#field)">',
         f'<path d="{outline(48)}" fill="{top}"/>', fill(cuts[split], low) if cuts[split] else '', f'<path d="{outline(48)}" fill="url(#shine)"/>',
         f'<g transform="translate(60 61) scale(.80) translate(-60 -60)">{sign(top, low)}</g>', '</g>',
         f'<path d="{outline(48)}" fill="none" stroke="{BRIGHT}" stroke-opacity=".5" stroke-width="1"/>']
    return f'<svg width="120" height="120" viewBox="0 0 120 120">{"".join(o)}</svg>'
