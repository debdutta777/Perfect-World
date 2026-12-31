"""Shapes of the New Life screens that screens.py does not draw: an icon for each trait and stream, the seven-pane window in
layers, and the doorways. export_ui.py turns them into pictures (job "creation"). Everything here is drawn by hand as paths."""
import math
import screens
from logo import petal, polar

# 48 box, drawn lines, the same hand as screens.ICON. Trait icons carry the trait's stable ID, so the game needs no table.
ICON = {
'physical_presence': '<circle cx="24" cy="10" r="5.500"/><path d="M14 43V28c0-5.500 4-8.500 10-8.500S34 22.500 34 28v15M24 32v11M7 20c-2.500 4-2.500 9 0 13M41 20c2.500 4 2.500 9 0 13"/>',
'personal_presentation': '<path d="M24 15v-2.500c4-1 5-3 5-5a5 5 0 0 0-10 0M24 15 5 28h38ZM12 28v15h24V28"/>',
'household_resources': '<path d="M6 17h36v24H6ZM6 17l27-10 3 10M30 25.500h12v8H30a4 4 0 0 1 0-8Z"/>',
'guardian_support': '<circle cx="17" cy="10" r="5.500"/><path d="M7 43V28c0-5 4-8.500 10-8.500S27 23 27 28v2"/><circle cx="34" cy="24" r="4"/><path d="M27 43v-5c0-4 3-6.500 7-6.500s7 2.500 7 6.500v5M17 32v11"/>',
'housing_stability': '<path d="M5 15v28M5 36h38v7M43 36v-4c0-4-3-6-7-6H19v10"/><circle cx="12" cy="29" r="3.500"/><path d="M36 5c-5 1-7 5-6 9s5 6 10 4c-5-3-6-8-4-13Z"/>',
'vitality': '<path d="M24 42C11 33 5 26 5 17.500 5 11 9.500 7 14.500 7c4 0 7.500 2 9.500 6 2-4 5.500-6 9.500-6C38.500 7 43 11 43 17.500 43 26 37 33 24 42ZM12 23h7l3-6 4 11 3-5h7"/>',
'strength': '<path d="M17 19c-4-5-3-13 7-13s11 8 7 13M17 19h14c5 3 8 8 8 13 0 6-4 10-8 10H17c-4 0-8-4-8-10 0-5 3-10 8-13ZM17 31c1-3 3-5 6-5"/>',
'agility': '<circle cx="31" cy="8" r="4.500"/><path d="m10 21 8-6 9 3-6 11 9 5-3 10M21 29l-4 7H7M27 18l4 7h8"/>',
'technical_aptitude': '<circle cx="24" cy="24" r="12.500"/><circle cx="24" cy="24" r="4.500"/><path d="M24 4.500v7M24 36.500v7M4.500 24h7M36.500 24h7M10.200 10.200l5 5M32.800 32.800l5 5M10.200 37.800l5-5M32.800 15.200l5-5"/>',
'creative_aptitude': '<path d="M24 6C13 6 5 14 5 24s8 18 18 18c3 0 4-2 3-4.500-1.500-4 0-7 4-7h6c4 0 7-3 7-7.500C43 13 35 6 24 6Z"/><circle cx="14.500" cy="20" r="2.200"/><circle cx="23.500" cy="14" r="2.200"/><circle cx="33" cy="18.500" r="2.200"/><circle cx="14.500" cy="30" r="2.200"/>',
'athletic_aptitude': '<path d="M30 11 12 32c-2 3-2 6 0 8s5 2 8 0l18-22ZM34 14.500 42 5M29 11l10 8"/><circle cx="37" cy="37" r="5.500"/>',
'empathy': '<path d="M25 24c-6-4-9-7.500-9-11.500C16 9.500 18 7.500 20.500 7.500c2 0 3.500 1 4.500 3 1-2 2.500-3 4.500-3 2.500 0 4.500 2 4.500 5 0 4-3 7.500-9 11.500ZM5 31h6c4 0 6 3 10 3h5c3.500 0 3.500 4.500 0 4.500h-7M27 36l11-5c4-1.500 6 3 2.500 5L28 43H13l-8-2"/>',
'confidence': '<path d="M24 5a6 6 0 0 1 6 6v10a6 6 0 0 1-12 0V11a6 6 0 0 1 6-6ZM11 21c0 8.500 5 13 13 13s13-4.500 13-13M24 34v9M16 43h16"/>',
'community_connections': '<path d="M5 7h26v18H18l-8 7v-7H5ZM36 16h7v18h-5v7l-8-7H20v-3M12 13.500h12M12 18.500h8"/>',
'academic_foundation': '<path d="M24 9 3 19l21 10 21-10ZM11 23v12c7 6.500 19 6.500 26 0V23M42 21v13"/>',
'practical_experience': '<path d="m6 17 11-11 9 3 6 6-8 8-5-4-4 4ZM21 20.500 41 41M26.500 17.500 43 34"/><path d="M41 41c2.500 1 4-1 3.500-3L43 34"/>',
'adversity_resilience': '<path d="M24 42V20M24 30C14 30 9 25 8 15c10 0 16 5 16 15ZM24 22c0-9 5-14 16-15 0 10-6 15-16 15ZM7 42h34"/>',
'science': '<path d="M18 5h12M20.500 5v13L8.500 37.500c-1.500 3 0 5.500 3 5.500h25c3 0 4.500-2.500 3-5.500L27.500 18V5M14 30h20"/><circle cx="21" cy="36" r="1.500"/><circle cx="28" cy="34" r="1.500"/>',
'commerce': '<path d="M5 43h38M9 43V29h7v14M20.500 43V20h7v23M32 43V11h7v32M8 18 20 8l6 4L37 3"/>',
'humanities': '<path d="M41 5C24 7 13 18 11.500 36 27 36 39 25 41 5ZM11.500 36 7 43M13 32c5-8 11-14 19-18M17 43h22"/>',
'person': '<circle cx="24" cy="15" r="8"/><path d="M8 43c0-10 6-16 16-16s16 6 16 16Z"/>',
'calendar': '<path d="M7 10h34v32H7ZM7 19h34M15 5v9M33 5v9M15 27h4M29 27h4M15 34h4M29 34h4"/>',
# the school page
'award': '<circle cx="24" cy="18" r="13"/><path d="m24 11 2.200 4.700 5.100.6-3.800 3.500 1 5.100L24 22.400l-4.500 2.500 1-5.100-3.800-3.500 5.100-.6ZM16 28.500 11 43l7-2.500 4 4.500 2-8 2 8 4-4.500 7 2.500-5-14.500"/>',
'closed': '<path d="M9 21h30v22H9ZM15 21v-7a9 9 0 0 1 18 0v7M24 29v6"/><circle cx="24" cy="29" r="2"/>',
'clock': '<circle cx="24" cy="24" r="18"/><path d="M24 13v11l8 5"/>',
'pod': '<path d="M5 28c0-10 8-16 19-16s19 6 19 16c0 3-2 5-5 5H10c-3 0-5-2-5-5ZM8 24h32M24 12v12M11 40h8M29 40h8"/>',
'campus': '<path d="M5 12l12-5 14 5 12-5v29l-12 5-14-5-12 5ZM17 7v29M31 12v29"/>',
'uniform': '<path d="m17 6-12 7 4 10 5-2v22h20V21l5 2 4-10-12-7c-1 4-3 6-7 6s-6-2-7-6ZM24 12v31"/>',
'morning': '<path d="M4 37h40M12 37a12 12 0 0 1 24 0M24 9v8M7 20l5 5M41 20l-5 5M12 43h24"/>',
}

# ---- the window -------------------------------------------------------------------------------------------------------------
# Order of the core's seven trait groups. The icons are part of the picture, so a new order needs a new picture; the
# automation test PerfectWorld.AttributeRadar checks the core's order against the one in SPWTraitWindow.cpp.
GROUPS = ('appearance', 'family', 'physical', 'cognition', 'talents', 'social', 'prior')
BOX = (-236, -236, 472, 250)            # the hub is at 0,0; SPWTraitWindow.cpp has the same numbers
HUB, RIM, ICON_AT = 66, 212, 154
STEP = 180 / 7
def pane(i):
    a1 = 180 - i * STEP
    return petal(HUB, RIM, a1 - STEP, a1, 1.5, .80)
def window_layer(layer):
    o = []
    grads = '''<defs><radialGradient id=wt gradientUnits="userSpaceOnUse" cx="0" cy="0" r="215"><stop offset=".3" stop-color="#e2fff8"/><stop offset=".62" stop-color="#74e6d8"/><stop offset="1" stop-color="#1fa8a1"/></radialGradient>
    <radialGradient id=wa gradientUnits="userSpaceOnUse" cx="0" cy="0" r="215"><stop offset=".3" stop-color="#fffae6"/><stop offset=".66" stop-color="#ffdf9f"/><stop offset="1" stop-color="#eba84e"/></radialGradient></defs>'''
    def icons(colour):
        for i, name in enumerate(GROUPS):
            x, y = polar(ICON_AT, 180 - (i + .5) * STEP)
            o.append(f'<g transform="translate({x - 17:.2f} {y - 17:.2f}) scale(.71)" fill="none" stroke="{colour}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">{screens.ICON[name]}</g>')
    if layer == 'base':
        o.append('<path d="M-228 0A228 228 0 0 1 228 0Z" fill="#051d22" stroke="#e0b566" stroke-width="4"/>')
        o += [f'<path d="{pane(i)}" fill="#0a2a30"/>' for i in range(7)]
        icons('#e0b566')
    elif layer == 'lit':
        o += [f'<path d="{pane(i)}" fill="url(#{"wa" if i % 2 else "wt"})"/>' for i in range(7)]
        icons('#04191d')
    elif layer == 'lines':
        o += [f'<path d="{pane(i)}" fill="none" stroke="#c2924a" stroke-width="2.2"/>' for i in range(7)]
        o.append('<path d="M-60 0A60 60 0 0 1 60 0Z" fill="#061f25" stroke="#e0b566" stroke-width="2.5"/><path d="M-234 1.5H234" stroke="#e0b566" stroke-width="5"/>')
    else:                                # pick_even, pick_odd: white, tinted by the game
        o += [f'<path d="{pane(i)}" fill="none" stroke="#fff" stroke-width="4.6" stroke-linejoin="round"/>' for i in range(layer == 'pick_odd', 7, 2)]
    return f'<svg width="{BOX[2]}" height="{BOX[3]}" viewBox="{" ".join(map(str, BOX))}">{grads}{"".join(o)}</svg>'
WINDOW = ('base', 'lit', 'lines', 'pick_even', 'pick_odd')

# ---- the doorways -----------------------------------------------------------------------------------------------------------
P = screens.person
DOORS = {                                # by the household's stable ID, and the children's home of Household Resources rank 0
'parent_household': lambda c: P(117, 116, 17, c) + P(162, 108, 17, c, 1),
'extended_family': lambda c: P(89, 104, 15, c, 1) + P(122, 116, 16, c) + P(157, 107, 15, c, 1) + P(190, 112, 15, c),
'grandparent_household': lambda c: P(117, 103, 17, c, 1) + P(161, 106, 17, c, 2) + f'<path d="M185 237V188c0-8 10-8 10-1" stroke="{c}" stroke-width="3.500" fill="none"/>',
'adult_sibling_household': lambda c: P(140, 114, 17, c),
'appointed_guardian': lambda c: P(136, 113, 17, c, 2, True),
'childrens_home': lambda c: P(89, 98, 15, c) + P(119, 90, 14, c, 1) + P(153, 114, 16, c, 2) + P(189, 95, 15, c, 1),
}
def door(name, lit):
    svg = screens.door(f'{name}{int(lit)}', lit, DOORS[name]('#32150f' if lit else '#061a1e'))
    return svg.replace('width=100% height=100%', 'width="336" height="250"', 1)
