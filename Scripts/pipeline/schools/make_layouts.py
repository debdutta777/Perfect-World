# Authoring helper: writes the twelve campus_layout records. The records are the source of truth for the game.
import json, os, math
C = 'D:/PWWork/worktrees/w-school/Data/Content/campus_layout/'
os.makedirs(C, exist_ok=True)

def b(id, name, wings, uses, floors=None, turn=None, hall=False, rnd=False, arcades=None, turns=None, over=None):
    out = {'id': id, 'name': name}
    if hall: out['hall'] = True
    if rnd: out['round'] = True
    if floors: out['floors'] = floors
    if turn: out['turn'] = turn % 360
    out['wings'] = wings
    if arcades: out['arcades'] = arcades
    if turns: out['wingTurns'] = [v % 360 for v in turns]
    if over: out['over'] = over
    out['uses'] = list(uses); out['counts'] = list(uses.values())
    return out

def bc(id, name, cx, cy, w, d, turn, uses, **k):  # by centre
    return b(id, name, [round(cx - w / 2), round(cy - d / 2), w, d], uses, turn=turn, **k)

def g(id, use, x, y, w, d, shape='rect', turn=None, inside=None):
    out = {'id': id, 'use': use, 'shape': shape, 'box': [x, y, w, d]}
    if inside: out['inside'] = inside
    if turn: out['turn'] = turn % 360
    return out

def gc(id, use, cx, cy, w, d, shape='rect', turn=None):
    return g(id, use, round(cx - w / 2), round(cy - d / 2), w, d, shape, turn)

def p(id, kind, width, *pts): return {'id': id, 'kind': kind, 'width': width, 'points': [c for q in pts for c in q]}
def ring(id, width, cx, cy, rx, ry): return {'id': id, 'kind': 'walk', 'width': width, 'ring': [cx, cy, rx, ry]}
def gate(id, role, x, y, w): return {'id': id, 'role': role, 'x': x, 'y': y, 'width': w}
def grove(x, y, w, d, species, spacing): return {'box': [x, y, w, d], 'species': species, 'spacing': spacing}

def practice(x, y): return b('practice_hall', 'Practice arena', [x, y, 54, 34], {'practice_hall': 1}, hall=True)
def practice_c(cx, cy, turn): return bc('practice_hall', 'Practice arena', cx, cy, 54, 34, turn, {'practice_hall': 1}, hall=True)
SPORT = {'indoor_sports_hall': 1, 'gym': 1}
def sports(x, y): return b('sports_hall', 'Sports hall and gym', [x, y, 56, 38], SPORT, hall=True)
def aud(x, y, name='Auditorium'): return b('auditorium', name, [x, y, 44, 30], {'auditorium': 1}, hall=True)
def canteen(x, y, w=34, d=22, name='Canteen'): return b('canteen', name, [x, y, w, d], {'canteen': 1}, hall=True)
def track(x, y, turn=None): return g('running_track', 'running_track', x, y, 177, 93, 'stadium', turn)

def spire(x, y, r=3): return {'id': 'heart_spire', 'kind': 'heart_spire', 'at': [x, y], 'radius': r}
def bridge(i, a, bb, floor, x0, y0, x1, y1): return {'id': 'bridge_%d' % i, 'kind': 'floating_bridge', 'from': a, 'to': bb, 'floor': floor, 'at': [x0, y0, x1, y1]}
def canopy(id, x, y, w, d, shape='oval'): return {'id': id, 'kind': 'canopy', 'box': [x, y, w, d], 'shape': shape}
def glass(x, y, w=30, d=16, turn=None): return b('glasshouse', 'Gate-plant glasshouse', [x, y, w, d], {'glasshouse': 1}, hall=True, turn=turn)
def hover(x, y, w=40, d=22, turn=None): return g('hover_court', 'hover_court', x, y, w, d, turn=turn)
def chain(cx, cy, r, angles, depth, apart=False):  # wings on an arc: each one stands across its radius
    step = abs(angles[1] - angles[0]) if len(angles) > 1 else 30
    length = math.ceil(2 * r * math.tan(math.radians(step / 2)))
    if apart: length = int(2 * (r - depth / 2) * math.tan(math.radians(step / 2)))  # no overlap with the next building
    wings = [v for a in angles for v in (round(cx + r * math.cos(math.radians(a)) - length / 2), round(cy + r * math.sin(math.radians(a)) - depth / 2), length, depth)]
    return wings, [a - 90 for a in angles]
VEILS = [{'id': 'court_veil', 'kind': 'rain_veil', 'ground': 'assembly_ground'}, {'id': 'field_veil', 'kind': 'rain_veil', 'ground': 'running_track'}]

def rooms(classroom, labs, comp, offices, staff, art, music, library=0, seminar=0, **more):
    out = {'medical_room': 1, 'offices': offices, 'staff_room': staff, 'science_lab': labs, 'computer_lab': comp}
    if library: out = {'medical_room': 1, 'library': library, **{k: v for k, v in out.items() if k != 'medical_room'}}
    if art: out['art_room'] = art
    if music: out['music_room'] = music
    if seminar: out['seminar_room'] = seminar
    out['classroom'] = classroom
    out.update(more)
    return out

def write(key, name, style, size, idea, seed, boundary, gates, buildings, grounds, paths, tree, at, avenue, edge, groves, devices):
    # The bus shed became the pod stop, and one bench hall of every workshop is the rune workshop.
    text = json.dumps([gates, grounds, paths]).replace('bus_gate', 'pod_gate').replace('bus_stand', 'pod_stop').replace('bus_walk', 'pod_walk').replace('bus_road', 'pod_road').replace('"bus"', '"pod"')
    gates, grounds, paths = json.loads(text)
    for o in buildings:
        if o['id'] == 'workshop':
            o['name'] = o['name'].replace('Workshop', 'Rune workshop')
            o['uses'].append('rune_workshop'); o['counts'].append(1); o['counts'][0] = max(1, o['counts'][0] - 1)
    rec = {'type': 'campus_layout', 'id': 'campus_layout.' + key, 'name': name + ' campus', 'institution': 'institution.' + key, 'style': style,
           'sizeClass': size, 'idea': idea, 'seed': seed, 'boundary': [c for q in boundary for c in q], 'gates': gates, 'buildings': buildings,
           'grounds': grounds, 'paths': paths, 'devices': devices + VEILS, 'landmarkTree': tree, 'landmarkAt': [c for q in at for c in q], 'avenueTrees': avenue,
           'boundaryTrees': edge, 'groves': groves}
    with open(C + 'campus_layout.' + key + '.json', 'w', encoding='utf-8', newline='\n') as f:
        # One line per small record keeps a plan readable and its changes easy to see.
        f.write('{\n')
        items = list(rec.items())
        for i, (k, v) in enumerate(items):
            end = ',' if i + 1 < len(items) else ''
            if isinstance(v, list) and v and isinstance(v[0], dict):
                f.write('  "%s": [\n' % k + ',\n'.join('    ' + json.dumps(o, ensure_ascii=False) for o in v) + '\n  ]' + end + '\n')
            else:
                f.write('  "%s": %s%s\n' % (k, json.dumps(v, ensure_ascii=False), end))
        f.write('}\n')

# 1 ---------------------------------------------------------------- Nabapara: the open court
write('nabapara_vidyalaya', 'Nabapara Vidyalaya', 'leaf_roof', 'public',
      'Three low blocks step up round a rain tree, and one great leaf of a roof shelters them all.', 11,
      [(0, 0), (360, 0), (360, 258), (24, 258), (0, 238)],
      [gate('main_gate', 'main', 92, 0, 8), gate('bus_gate', 'bus', 0, 104, 8), gate('field_gate', 'side', 360, 136, 4)],
      [b('west_block', 'West Block', [34, 48, 18, 80], {'library': 1, 'computer_lab': 2, 'offices': 2, 'classroom': 8}, floors=2),
       b('east_block', 'East Block', [132, 48, 18, 80], {'medical_room': 1, 'staff_room': 2, 'art_room': 2, 'music_room': 1, 'classroom': 14}, floors=2),
       b('north_block', 'North Block', [58, 144, 68, 18], {'science_lab': 3, 'classroom': 20}, floors=3),
       aud(30, 172), canteen(84, 174, 32, 22), b('workshop', 'Workshop', [124, 172, 38, 20], {'workshop': 3}, hall=True),
       practice(20, 212), glass(118, 8, 26), b('hostel', 'Hostel', [84, 228, 78, 14], {'hostel_room': 60}, floors=3), sports(176, 104)],
      [hover(8, 8), g('forecourt', 'forecourt', 70, 4, 44, 22), g('assembly_ground', 'assembly_ground', 60, 78, 64, 50),
       track(176, 157), g('cricket_ground', 'cricket_ground', 246, 12, 106, 108, 'oval'), g('courts', 'courts', 174, 16, 62, 36),
       g('swimming_pool', 'swimming_pool', 176, 62, 56, 32), g('pond', 'pond', 258, 128, 66, 22, 'oval'), g('garden', 'garden', 84, 203, 78, 18),
       g('bus_stand', 'bus_stand', 5, 82, 20, 46)],
      [p('avenue', 'avenue', 6, (92, 0), (92, 78)), p('north_walk', 'walk', 4, (92, 126), (55, 133), (55, 166), (168, 166), (168, 100)),
       p('field_walk', 'walk', 4, (168, 150), (240, 150), (240, 8)), p('bus_walk', 'walk', 4, (15, 82), (27, 40), (92, 34)), p('bus_road', 'road', 7, (0, 104), (12, 104)),
       p('south_walk', 'walk', 4, (92, 34), (168, 34), (168, 100))],
      'rain_tree', [(92, 112)], 'debdaru', 'neem',
      [grove(6, 135, 22, 60, 'mango', 9), grove(328, 122, 28, 30, 'krishnachura', 9), grove(4, 6, 60, 34, 'krishnachura', 12)],
      [spire(92, 84), canopy('leaf_roof', 26, 38, 132, 130), bridge(1, 'west_block', 'north_block', 1, 46, 128, 62, 146), bridge(2, 'east_block', 'north_block', 1, 138, 128, 122, 146)])

# 2 ---------------------------------------------------------------- Lalkuthi: the closed quadrangle
west, west_turns = chain(150, 92, 66, [150, 180, 210], 16)
east, east_turns = chain(150, 92, 66, [30, 0, 330], 16)
write('lalkuthi_government', 'Lalkuthi Government School', 'garden_tower', 'public',
      'A tower of stacked learning gardens rises behind the small old gatehouse, and two curved wings hold the court between them.', 22,
      [(0, 0), (300, 0), (300, 380), (0, 380)],
      [gate('main_gate', 'main', 150, 0, 9), gate('bus_gate', 'bus', 268, 0, 8), gate('field_gate', 'side', 0, 236, 4)],
      [b('gatehouse', 'The Old Gatehouse', [114, 28, 7, 9, 129, 28, 7, 9], {'seminar_room': 1}, floors=2, arcades=[121, 28, 8, 9]),
       b('learning_tower', 'The Learning Tower', [116, 134, 68, 44], {'medical_room': 1, 'offices': 3, 'staff_room': 3, 'science_lab': 4, 'computer_lab': 3, 'classroom': 27}, floors=8, rnd=True),
       b('west_wing', 'West Wing', west, {'art_room': 3, 'music_room': 3, 'classroom': 8}, floors=4, turns=west_turns),
       b('east_wing', 'East Wing', east, {'seminar_room': 3, 'classroom': 10}, floors=4, turns=east_turns),
       b('library', 'The Living Library', [131, 183, 38, 38], {'library': 3, 'seminar_room': 3}, floors=4, rnd=True),
       aud(14, 60, 'Assembly Hall'), canteen(16, 106, 40, 20), practice(8, 140), b('hostel', 'Hostel', [4, 190, 62, 14], {'hostel_room': 70}, floors=4),
       sports(238, 60), b('workshop', 'Workshop', [240, 112, 48, 18], {'workshop': 3}, hall=True), glass(240, 146, 42, 16),
       b('masters_lodge', 'Boarders\' House', [236, 184, 56, 14], {'hostel_room': 40}, floors=3)],
      [g('forecourt', 'forecourt', 106, 4, 88, 24), g('assembly_ground', 'assembly_ground', 102, 46, 96, 86, 'oval'),
       g('spire_pool', 'pond', 136, 78, 28, 28, 'oval', inside='assembly_ground'),
       track(6, 274), g('cricket_ground', 'cricket_ground', 189, 264, 104, 108, 'oval'), g('courts', 'courts', 14, 224, 72, 34),
       g('swimming_pool', 'swimming_pool', 222, 222, 58, 32), g('pond', 'pond', 116, 230, 72, 26, 'oval'), g('garden', 'garden', 8, 10, 56, 38),
       g('bus_stand', 'bus_stand', 226, 14, 64, 26), hover(192, 220, 22, 40)],
      [p('avenue', 'avenue', 7, (150, 0), (150, 60)), p('court_ring', 'walk', 6, (150, 60), (126, 68), (119, 92), (126, 116), (150, 126), (174, 116), (181, 92), (174, 68), (150, 60)),
       p('west_walk', 'walk', 4, (150, 46), (112, 41), (88, 33), (74, 32), (70, 40), (70, 214)), p('east_walk', 'walk', 4, (150, 44), (188, 34), (226, 32), (230, 44), (230, 214)),
       p('cross_walk', 'walk', 4, (70, 180), (124, 180)), p('cross_walk_east', 'walk', 4, (230, 180), (176, 180)), p('north_walk', 'walk', 4, (6, 214), (128, 214)), p('north_walk_east', 'walk', 4, (172, 214), (294, 214)),
       p('bus_walk', 'walk', 4, (226, 24), (190, 20)), p('bus_road', 'road', 7, (268, 0), (268, 16))],
      'rain_tree', [(114, 106)], 'palm', 'debdaru',
      [grove(10, 12, 50, 34, 'krishnachura', 11), grove(94, 224, 20, 38, 'neem', 9)],
      [spire(150, 92, 4), bridge(1, 'west_wing', 'learning_tower', 3, 104, 134, 122, 146), bridge(2, 'east_wing', 'learning_tower', 3, 196, 134, 178, 146),
       bridge(3, 'learning_tower', 'library', 2, 150, 176, 150, 186)])

# 3 ---------------------------------------------------------------- Sonajhuri: five fingers on a covered street
write('sonajhuri_government', 'Sonajhuri Government High School', 'solar_street', 'public',
      'Five long wings share one golden solar roof, and the covered street below them is full of life.', 33,
      [(0, 14), (60, 0), (472, 0), (472, 216), (0, 216)],
      [gate('main_gate', 'main', 166, 0, 9), gate('bus_gate', 'bus', 92, 0, 8), gate('yard_gate', 'side', 0, 104, 4)],
      [b('street_block', 'The Solar Street', [62, 112, 13, 58, 106, 112, 13, 58, 150, 112, 13, 58, 194, 112, 13, 58, 238, 112, 13, 58],
         rooms(43, 4, 3, 2, 3, 2, 2, library=1), floors=3, arcades=[56, 100, 204, 12]),
       aud(62, 54), canteen(206, 52, 38, 26), b('workshop', 'Workshop', [10, 60, 40, 20], {'workshop': 3}, hall=True),
       practice_c(29, 150, 90), glass(8, 184, 26), b('hostel', 'Hostel', [66, 188, 96, 14], {'hostel_room': 80}, floors=3), sports(276, 58)],
      [hover(24, 14), g('forecourt', 'forecourt', 144, 4, 44, 26), g('assembly_ground', 'assembly_ground', 120, 54, 76, 38),
       track(288, 118), g('cricket_ground', 'cricket_ground', 350, 6, 112, 106, 'oval'), g('courts', 'courts', 176, 180, 62, 32),
       g('swimming_pool', 'swimming_pool', 278, 12, 58, 32), g('pond', 'pond', 246, 178, 36, 32, 'oval'),
       g('garden', 'garden', 200, 8, 66, 34), g('bus_stand', 'bus_stand', 66, 10, 62, 30),
       g('finger_garden_1', 'kitchen_garden', 79, 116, 23, 50), g('finger_garden_2', 'garden', 123, 116, 23, 50),
       g('finger_garden_3', 'garden', 167, 116, 23, 50), g('finger_garden_4', 'garden', 211, 116, 23, 50)],
      [p('avenue', 'avenue', 7, (166, 0), (166, 100)), p('street_ends', 'walk', 4, (6, 106), (284, 106), (300, 115), (466, 115)),
       p('north_walk', 'walk', 4, (56, 177), (284, 174)), p('west_walk', 'walk', 4, (54, 106), (54, 206)), p('east_walk', 'walk', 4, (268, 108), (268, 50), (200, 47), (166, 47)),
       p('bus_walk', 'walk', 4, (128, 22), (146, 22)), p('bus_road', 'road', 7, (92, 0), (92, 12))],
      'krishnachura', [(140, 74), (184, 80)], 'jarul', 'krishnachura',
      [grove(202, 10, 62, 30, 'mango', 11), grove(6, 24, 50, 32, 'krishnachura', 11)],
      [spire(152, 66), canopy('solar_canopy', 54, 96, 208, 80, 'rect')])

# 4 ---------------------------------------------------------------- Ghatkinara: workshops along the river
def shed(i, name, cx, cy, turn, uses): return bc('river_shed_%d' % i, name, cx, cy, 46, 19, turn, uses, hall=True)
write('ghatkinara_technical', 'Ghatkinara Government Technical School', 'river_docks', 'public',
      'Four dock halls turn one by one to face the bend of the river, with gantries and test rigs that move out over its edge.', 44,
      [(0, 0), (252, 0), (292, 60), (312, 130), (302, 212), (264, 292), (208, 346), (0, 346)],
      [gate('main_gate', 'main', 0, 170, 9), gate('bus_gate', 'bus', 0, 122, 8), gate('ferry_gate', 'side', 307, 171, 5)],
      [b('north_row', 'North Row', [56, 186, 124, 14], rooms(20, 3, 3, 1, 2, 2, 1, library=1), floors=3),
       b('south_row', 'South Row', [56, 140, 124, 14], {'offices': 2, 'staff_room': 1, 'science_lab': 1, 'computer_lab': 1, 'classroom': 24}, floors=3),
       shed(1, 'Boat Dock', 262, 100, 345, {'boathouse': 1, 'workshop': 2}), shed(2, 'Machine Dock', 268, 170, 0, {'workshop': 2, 'rune_workshop': 1}),
       shed(3, 'Composite Dock', 249, 235, 30, {'workshop': 3}), shed(4, 'Energy Loom Dock', 217, 290, 45, {'workshop': 3}),
       aud(206, 14), canteen(206, 54, 34, 20), practice(124, 252), sports(116, 299),
       glass(238, 120, 26), b('hostel', 'Hostel', [12, 210, 104, 14], {'hostel_room': 80}, floors=3)],
      [hover(246, 186), g('forecourt', 'forecourt', 4, 154, 34, 32), g('assembly_ground', 'assembly_ground', 192, 150, 44, 40), track(18, 9),
       g('cricket_ground', 'cricket_ground', 8, 234, 106, 106, 'oval'), g('courts', 'courts', 128, 210, 56, 34),
       g('swimming_pool', 'swimming_pool', 60, 109, 52, 23), g('kitchen_garden', 'kitchen_garden', 122, 109, 60, 22),
       g('pond', 'pond', 196, 100, 38, 36, 'oval'), g('garden', 'garden', 192, 200, 32, 40), g('bus_stand', 'bus_stand', 5, 109, 44, 26)],
      [p('avenue', 'avenue', 7, (0, 170), (192, 170)), p('quay', 'walk', 5, (286, 64), (304, 130), (295, 209), (258, 287), (206, 337)),
       p('ferry_walk', 'walk', 5, (307, 171), (298, 171)), p('shed_walk', 'walk', 4, (240, 190), (228, 214), (190, 246), (184, 256), (184, 338)),
       p('south_walk', 'walk', 4, (188, 150), (188, 96), (200, 90), (200, 8)), p('bus_walk', 'walk', 4, (20, 134), (20, 155)), p('bus_road', 'road', 7, (0, 122), (8, 122))],
      'banyan', [(214, 170)], 'jarul', 'palm',
      [grove(194, 202, 28, 36, 'mango', 9), grove(8, 192, 44, 14, 'neem', 8), grove(242, 30, 24, 40, 'palm', 8)],
      [spire(200, 158), bridge(1, 'north_row', 'south_row', 2, 118, 186, 118, 154)])

# 5 ---------------------------------------------------------------- Purbasha: wrapped round the stadium
write('purbasha_sports', 'Purbasha Sports School', 'stadium_rim', 'public',
      'The school is the rim of a stadium: every classroom deck looks down on the field, and the rain veil closes over it.', 55,
      [(100, 0), (340, 0), (440, 165), (340, 330), (100, 330), (0, 165)],
      [gate('main_gate', 'main', 206, 0, 9), gate('bus_gate', 'bus', 306, 0, 8), gate('west_gate', 'side', 40, 99, 4)],
      [b('north_stand', 'North Rim', [168, 236, 136, 15], rooms(20, 3, 2, 2, 2, 1, 1, library=1), floors=3),
       bc('east_stand', 'East Rim', 356, 222, 64, 15, 120, {'classroom': 8, 'staff_room': 1, 'art_room': 1}, floors=2),
       bc('west_stand', 'West Rim', 126, 236, 64, 15, 60, {'classroom': 8, 'seminar_room': 2, 'music_room': 1}, floors=2),
       practice_c(358, 106, 60), sports(142, 60), aud(216, 64), canteen(270, 68, 36, 24),
       b('workshop', 'Workshop', [176, 264, 40, 18], {'workshop': 3}, hall=True), glass(324, 56, 26), b('hostel', 'Hostel', [160, 296, 140, 14], {'hostel_room': 110}, floors=3)],
      [hover(282, 40), g('forecourt', 'forecourt', 184, 4, 44, 24), g('assembly_ground', 'assembly_ground', 218, 32, 50, 27),
       track(148, 119), gc('cricket_ground', 'cricket_ground', 69, 165, 104, 104, 'oval'), g('courts', 'courts', 114, 12, 62, 36),
       gc('swimming_pool', 'swimming_pool', 114, 82, 54, 28, 'rect', 120), g('pond', 'pond', 108, 284, 42, 32, 'oval'), g('garden', 'garden', 226, 262, 66, 24),
       g('bus_stand', 'bus_stand', 276, 8, 58, 30), gc('archery_ground', 'archery_ground', 332, 280, 60, 16, 'rect', 120)],
      [p('avenue', 'avenue', 6, (206, 0), (206, 106)), ring('stadium_walk', 6, 236, 165, 103, 60), p('north_walk', 'walk', 4, (152, 257), (300, 257), (322, 262)),
       p('bus_walk', 'walk', 4, (276, 16), (227, 16)), p('bus_road', 'road', 7, (306, 0), (306, 10))],
      'neem', [(243, 46)], 'krishnachura', 'neem',
      [grove(228, 264, 62, 20, 'neem', 9), grove(386, 140, 40, 50, 'krishnachura', 10), grove(150, 254, 22, 40, 'neem', 9)],
      [spire(226, 48), bridge(1, 'west_stand', 'north_stand', 1, 146, 258, 168, 246), bridge(2, 'east_stand', 'north_stand', 1, 338, 246, 304, 246)])

# 6 ---------------------------------------------------------------- Jonaki: houses round a pond
houses = []
load = [({'medical_room': 1, 'offices': 2, 'staff_room': 1, 'classroom': 1}, 'Office House'), ({'science_lab': 3, 'classroom': 1}, 'Science House'),
        ({'computer_lab': 2, 'classroom': 5}, 'Lamp House'), ({'art_room': 2, 'music_room': 2, 'classroom': 2}, 'Song House'), ({'classroom': 7}, 'Fern House'),
        ({'classroom': 7}, 'Neem House'), ({'staff_room': 1, 'seminar_room': 2, 'classroom': 4}, 'Quiet House')]
for i, (use, nm) in enumerate(load):
    a = [0, 45, 90, 135, 180, 225, 315][i]
    houses.append(bc('house_%d' % (i + 1), nm, 100 + 62 * math.cos(math.radians(a)), 230 + 60 * math.sin(math.radians(a)), 26, 26, 0, use, floors=2, rnd=True))
write('jonaki_vidyapith', 'Jonaki Vidyapith', 'lantern_houses', 'public',
      'Seven round lantern houses stand about a pond, and in the evening they light up like fireflies.', 66,
      [(0, 0), (202, 0), (202, 170), (384, 170), (384, 326), (0, 326)],
      [gate('main_gate', 'main', 76, 0, 8), gate('bus_gate', 'bus', 0, 137, 8), gate('field_gate', 'side', 384, 218, 4)],
      houses + [practice(9, 24), aud(14, 64), glass(18, 152, 26), b('hostel', 'Hostel', [9, 104, 54, 14], {'hostel_room': 48}, floors=3), canteen(84, 122, 28, 20),
                b('library', 'Evening Library', [118, 122, 44, 18], {'library': 1, 'seminar_room': 4, 'classroom': 1}, floors=2),
                b('workshop', 'Workshop', [168, 120, 28, 20], {'workshop': 2}, hall=True), sports(208, 177)],
      [hover(118, 291), g('forecourt', 'forecourt', 66, 3, 22, 18), g('assembly_ground', 'assembly_ground', 172, 264, 24, 56), track(202, 226),
       g('cricket_ground', 'cricket_ground', 92, 6, 104, 106, 'oval'), g('courts', 'courts', 326, 176, 52, 40),
       g('swimming_pool', 'swimming_pool', 270, 178, 50, 30), g('pond', 'pond', 72, 212, 56, 36, 'oval'), g('garden', 'garden', 8, 296, 62, 24),
       g('bus_stand', 'bus_stand', 5, 125, 58, 24)],
      [p('avenue', 'avenue', 5, (76, 0), (76, 150), (100, 168), (100, 196)), ring('pond_walk', 4, 100, 230, 40, 34),
       p('cross_walk', 'walk', 4, (76, 148), (192, 148), (192, 220), (380, 218)), p('field_walk', 'walk', 4, (192, 220), (192, 264)),
       p('bus_walk', 'walk', 4, (62, 137), (76, 137)), p('bus_road', 'road', 7, (0, 137), (8, 137))],
      'banyan', [(184, 246)], 'jarul', 'mango',
      [grove(10, 298, 58, 20, 'mango', 9), grove(6, 160, 34, 50, 'mango', 10)],
      [spire(184, 300), bridge(1, 'house_1', 'house_2', 1, 159, 242, 149, 262), bridge(2, 'house_2', 'house_3', 1, 132, 278, 112, 286), bridge(3, 'house_3', 'house_4', 1, 88, 286, 68, 278)])

# 7 ---------------------------------------------------------------- Chhobighar: studios round a stage
fan = []
load = [('Music Shell', {'music_room': 6, 'classroom': 5}), ('Print Shell', {'studio': 3, 'classroom': 4}), ('Paint Shell', {'studio': 2, 'art_room': 3, 'classroom': 3}),
        ('Clay Shell', {'studio': 2, 'art_room': 3, 'classroom': 3}), ('Science Shell', {'science_lab': 3, 'computer_lab': 2, 'classroom': 4}),
        ('Word Shell', {'medical_room': 1, 'classroom': 11}), ('Office Shell', {'offices': 2, 'staff_room': 2, 'classroom': 4})]
for i, (nm, use) in enumerate(load):
    a = [0, 45, 90, 135, 180, 225, 315][i]
    fan.append(bc('shell_%d' % (i + 1), nm, 112 + 59 * math.cos(math.radians(a)), 158 + 59 * math.sin(math.radians(a)), 46, 16, a, use, floors=2))
write('chhobighar_arts', 'Chhobighar School of Arts', 'light_shells', 'private',
      'Seven folded shells that change colour with the light stand round an open stage, so every class ends in front of an audience.', 77,
      [(0, 0), (372, 0), (372, 300), (312, 362), (0, 362)],
      [gate('main_gate', 'main', 112, 0, 9), gate('bus_gate', 'bus', 222, 0, 8), gate('canal_gate', 'side', 0, 262, 4)],
      fan + [aud(20, 26, 'Theatre'), canteen(150, 28, 36, 24), b('library', 'Round Library', [80, 270, 36, 36], {'library': 1, 'seminar_room': 4}, floors=2, rnd=True),
             practice(12, 316), glass(8, 6, 26), b('hostel', 'Hostel', [78, 336, 90, 14], {'hostel_room': 70}, floors=3),
             b('workshop', 'Scene Shop', [14, 270, 46, 22], {'workshop': 4}, hall=True), bc('sports_hall', 'Sports hall and gym', 238, 66, 56, 38, 90, SPORT, hall=True)],
      [hover(260, 199), g('forecourt', 'forecourt', 90, 4, 44, 26), g('assembly_ground', 'assembly_ground', 88, 134, 48, 48, 'oval'),
       gc('running_track', 'running_track', 318.5, 112.5, 177, 93, 'stadium', 90), g('cricket_ground', 'cricket_ground', 214, 224, 108, 108, 'oval'),
       gc('courts', 'courts', 238, 190, 40, 40), gc('swimming_pool', 'swimming_pool', 238, 134, 56, 32, 'rect', 90),
       g('pond', 'pond', 136, 262, 58, 40, 'oval'), g('garden', 'garden', 176, 312, 40, 40), g('bus_stand', 'bus_stand', 192, 6, 62, 22)],
      [p('avenue', 'avenue', 6, (112, 0), (112, 134)), ring('fan_walk', 5, 112, 158, 89, 89), p('north_walk', 'walk', 4, (6, 262), (112, 256), (204, 250), (204, 346)),
       p('field_walk', 'walk', 4, (201, 166), (266, 166), (266, 14), (250, 14)), p('bus_walk', 'walk', 4, (193, 14), (133, 14)), p('bus_road', 'road', 7, (222, 0), (222, 10))],
      'banyan', [(112, 174)], 'krishnachura', 'jarul',
      [grove(178, 314, 36, 36, 'krishnachura', 10), grove(4, 74, 36, 40, 'jarul', 10), grove(4, 210, 40, 44, 'jarul', 10), grove(334, 206, 34, 80, 'neem', 11)],
      [spire(112, 144)])

# 8 ---------------------------------------------------------------- Surjamukhi: the sunflower
petals = []
load = [('First Petal', {'classroom': 11}), ('Second Petal', {'classroom': 11}), ('Third Petal', {'science_lab': 4, 'classroom': 5}), ('Fourth Petal', {'classroom': 11}),
        ('Fifth Petal', {'medical_room': 1, 'offices': 2, 'staff_room': 3, 'art_room': 1, 'music_room': 1}), ('Sixth Petal', {'library': 1, 'computer_lab': 3, 'classroom': 2})]
for i, (nm, use) in enumerate(load):
    a = 60 * i
    petals.append(bc('petal_%d' % (i + 1), nm, 106 + 54 * math.cos(math.radians(a)), 226 + 54 * math.sin(math.radians(a)), 45, 18, a + 90, use, floors=2 if i != 4 else 2))
petals[1]['counts'] = [13]; petals[3]['counts'] = [13]
write('surjamukhi_academy', 'Surjamukhi Academy', 'sun_petals', 'private',
      'Six petal blocks open and close their shades with the sun, and everyone meets in the round court at the heart of the flower.', 88,
      [(0, 40), (60, 0), (352, 0), (352, 350), (0, 350)],
      [gate('main_gate', 'main', 106, 0, 9), gate('bus_gate', 'bus', 216, 0, 8), gate('north_gate', 'side', 226, 350, 4)],
      petals + [aud(24, 58), canteen(28, 104, 38, 24), sports(124, 54), practice(126, 104), glass(44, 24, 26), b('hostel', 'Hostel', [22, 322, 120, 14], {'hostel_room': 90}, floors=3),
                b('workshop', 'Workshop', [158, 318, 44, 20], {'workshop': 3}, hall=True)],
      [hover(131, 18), g('forecourt', 'forecourt', 84, 4, 44, 26), g('assembly_ground', 'assembly_ground', 80, 200, 52, 52, 'oval'),
       gc('running_track', 'running_track', 299.5, 112.5, 177, 93, 'stadium', 90), g('cricket_ground', 'cricket_ground', 236, 230, 110, 110, 'oval'),
       gc('courts', 'courts', 218, 150, 64, 38, 'rect', 90), gc('swimming_pool', 'swimming_pool', 218, 70, 58, 32, 'rect', 90),
       g('pond', 'pond', 186, 200, 44, 38, 'oval'), g('garden', 'garden', 184, 252, 46, 52), g('bus_stand', 'bus_stand', 184, 6, 60, 22),
       g('kitchen_garden', 'kitchen_garden', 6, 140, 36, 40)],
      [p('avenue', 'avenue', 5, (106, 0), (106, 154)), p('heart_walk', 'walk', 4, (106, 154), (106, 202)), ring('flower_walk', 4, 106, 226, 74, 74),
       p('east_walk', 'walk', 4, (106, 46), (190, 46), (190, 184), (176, 210)), p('north_walk', 'walk', 4, (106, 300), (106, 312), (226, 312), (226, 350)),
       p('bus_walk', 'walk', 4, (185, 14), (127, 14)), p('bus_road', 'road', 7, (216, 0), (216, 10))],
      'krishnachura', [(94, 238)], 'debdaru', 'jarul',
      [grove(184, 254, 42, 48, 'krishnachura', 10), grove(4, 280, 30, 36, 'mango', 10), grove(4, 186, 24, 60, 'jarul', 10)],
      [spire(106, 226)] + [bridge(k + 1, 'petal_%d' % (k + 1), 'petal_%d' % ((k + 1) % 6 + 1), 1, *[round(v) for a in (60 * k + 24, 60 * k + 36) for v in (106 + 55 * math.cos(math.radians(a)), 226 + 55 * math.sin(math.radians(a)))]) for k in (0, 1, 2, 3, 5)])

# 9 ---------------------------------------------------------------- Anweshan: the great ring
arc = []
load = [('Physics', {'science_lab': 3, 'classroom': 5}), ('Robotics', {'workshop': 1, 'computer_lab': 3, 'classroom': 5}), ('Mathematics', {'classroom': 13}),
        ('Life Sciences', {'science_lab': 3, 'classroom': 5}), ('Chemistry', {'science_lab': 3, 'classroom': 5}), ('Commons', {'medical_room': 1, 'offices': 2, 'staff_room': 3, 'art_room': 1, 'music_room': 1}),
        ('Computing', {'computer_lab': 3, 'classroom': 8})]
for i, (nm, use) in enumerate(load):
    a = [0, 45, 90, 135, 225, 270, 315][i]
    w, turns = chain(200, 240, 83, [a - 15, a, a + 15], 17, True)
    arc.append(b('ring_%d' % (i + 1), nm, w, use, floors=2, turns=turns))
arc[3]['counts'] = [3, 6]; arc[6]['counts'] = [3, 9]
write('anweshan_science', 'Anweshan Science School', 'particle_ring', 'private',
      'The laboratories close into one great ring, and a particle of light runs round it above everyone.', 99,
      [(130, 0), (310, 0), (440, 130), (440, 310), (310, 440), (130, 440), (0, 310), (0, 130)],
      [gate('main_gate', 'main', 0, 240, 9), gate('bus_gate', 'bus', 440, 152, 8), gate('south_gate', 'side', 220, 0, 4)],
      arc + [b('library', 'Central Library', [181, 246, 38, 38], {'library': 2, 'seminar_room': 4}, floors=2, rnd=True),
             b('observatory', 'Observatory', [338, 354, 22, 22], {'observatory': 2, 'seminar_room': 1}, floors=3, rnd=True),
             aud(180, 350), canteen(234, 352, 40, 24), b('workshop', 'Workshop', [128, 352, 44, 20], {'workshop': 3}, hall=True), practice(236, 392),
             bc('hostel', 'North Hostel', 84, 344, 96, 14, 45, {'hostel_room': 110}, floors=4), glass(90, 50, 26), b('hostel_east', 'East Hostel', [140, 398, 84, 14], {'hostel_room': 90}, floors=4),
             bc('sports_hall', 'Sports hall and gym', 348, 314, 56, 38, 135, SPORT, hall=True)],
      [hover(310, 50), g('forecourt', 'forecourt', 4, 224, 34, 31), g('assembly_ground', 'assembly_ground', 164, 192, 72, 44), track(131, 14),
       gc('cricket_ground', 'cricket_ground', 364, 226, 108, 108, 'oval'), g('courts', 'courts', 22, 160, 66, 40),
       gc('swimming_pool', 'swimming_pool', 82, 108, 58, 32, 'rect', 135), g('pond', 'pond', 318, 82, 52, 34, 'oval'), g('garden', 'garden', 22, 256, 60, 34),
       g('bus_stand', 'bus_stand', 376, 138, 58, 26)],
      [p('avenue', 'avenue', 7, (0, 240), (126, 240)), ring('great_ring', 7, 200, 240, 104, 104), p('inner_walk', 'walk', 5, (96, 240), (150, 240), (164, 222)),
       p('south_walk', 'walk', 4, (220, 0), (220, 10), (136, 11), (118, 60), (118, 170)), p('field_walk', 'walk', 4, (296, 200), (304, 150), (376, 150)), p('north_walk', 'walk', 4, (120, 344), (300, 344), (330, 340)),
       p('bus_walk', 'walk', 4, (377, 150), (368, 150)), p('bus_road', 'road', 7, (440, 152), (430, 152))],
      'rain_tree', [(178, 206)], 'jarul', 'debdaru',
      [grove(24, 258, 56, 30, 'mango', 10), grove(300, 118, 60, 26, 'jarul', 9), grove(380, 290, 50, 34, 'sal', 7), grove(306, 380, 34, 30, 'sal', 7)],
      [spire(206, 214, 4), bridge(1, 'ring_4', 'ring_5', 1, 124, 273, 124, 207)])

# 10 ---------------------------------------------------------------- Shalbon Heights: zigzag in the sal wood
zig = []
upper = [('Languages', {'classroom': 14}), ('Humanities', {'classroom': 14}), ('Library', {'library': 1, 'seminar_room': 6, 'computer_lab': 1}), ('Commerce', {'classroom': 14}), ('Sciences', {'science_lab': 6, 'computer_lab': 2})]
lower = [('Music', {'music_room': 5, 'classroom': 7}), ('Sal House', {'classroom': 14}), ('Front House', {'medical_room': 1, 'offices': 3, 'staff_room': 4}), ('Fine Arts', {'art_room': 5, 'classroom': 5}), ('Computing', {'computer_lab': 3, 'science_lab': 1, 'classroom': 3})]
for i in range(5):
    zig.append(bc('upper_%d' % (i + 1), upper[i][0], 72 + 59 * i, 292 if i % 2 else 284, 32, 32, 0, upper[i][1], floors=3, rnd=True))
    zig.append(bc('lower_%d' % (i + 1), lower[i][0], 72 + 59 * i, 216 if i % 2 else 224, 32, 32, 0, lower[i][1], floors=3, rnd=True))
write('shalbon_heights', 'Shalbon Heights School', 'tree_houses', 'private',
      'Ten round houses of timber and glass stand among sal trees, joined by bridges at the height of the branches.', 110,
      [(30, 0), (480, 0), (480, 330), (400, 402), (60, 402), (0, 300), (0, 80)],
      [gate('main_gate', 'main', 200, 0, 9), gate('bus_gate', 'bus', 286, 0, 8), gate('wood_gate', 'side', 0, 200, 4)],
      zig + [aud(62, 112, 'Concert Hall'), practice(56, 40), sports(226, 80), canteen(226, 138, 44, 26, 'Dining Hall'),
             b('workshop', 'Workshop', [290, 140, 46, 20], {'workshop': 3}, hall=True),
             glass(46, 9, 26), b('hostel', 'West Boarding House', [72, 352, 90, 14], {'hostel_room': 80}, floors=3), b('hostel_east', 'East Boarding House', [214, 352, 90, 14], {'hostel_room': 80}, floors=3)],
      [hover(100, 5), g('forecourt', 'forecourt', 178, 4, 44, 28), g('assembly_ground', 'assembly_ground', 124, 142, 84, 44), gc('running_track', 'running_track', 426.5, 112.5, 177, 93, 'stadium', 90),
       gc('cricket_ground', 'cricket_ground', 412, 272, 116, 116, 'oval'), g('courts', 'courts', 296, 40, 72, 38),
       g('swimming_pool', 'swimming_pool', 298, 90, 60, 34), g('pond', 'pond', 124, 72, 62, 44, 'oval'), g('garden', 'garden', 62, 242, 250, 22),
       g('bus_stand', 'bus_stand', 248, 8, 78, 26), g('west_pond', 'pond', 14, 160, 36, 28, 'oval')],
      [p('avenue', 'avenue', 7, (200, 0), (202, 60), (212, 100), (200, 142)), p('court_walk', 'walk', 5, (160, 186), (160, 192), (346, 192), (346, 320), (40, 324), (40, 192), (160, 192)),
       p('garden_walk', 'walk', 4, (40, 253), (346, 253)), p('wood_walk', 'walk', 4, (0, 200), (40, 200)), p('field_walk', 'walk', 4, (202, 60), (290, 60), (290, 34)),
       p('house_walk', 'walk', 4, (188, 322), (188, 380)), p('bus_walk', 'walk', 4, (249, 20), (221, 20)), p('bus_road', 'road', 7, (286, 0), (286, 10))],
      'banyan', [(136, 164)], 'sal', 'sal',
      [grove(4, 200, 32, 120, 'sal', 7), grove(20, 326, 380, 72, 'sal', 7), grove(26, 80, 34, 80, 'sal', 7), grove(66, 244, 240, 18, 'sal', 8), grove(30, 6, 140, 32, 'sal', 7)],
      [spire(186, 164)] + [bridge(4 * o + i + 1, '%s_%d' % (nm, i + 1), '%s_%d' % (nm, i + 2), 2, 87 + 59 * i, ya if i % 2 == 0 else yb, 116 + 59 * i, yb if i % 2 == 0 else ya) for o, (nm, ya, yb) in enumerate((('upper', 286, 290), ('lower', 222, 218))) for i in range(4)] + [bridge(9, 'lower_3', 'upper_3', 1, 190, 240, 190, 268)])

# 11 ---------------------------------------------------------------- Dighirpar: along the lake
shore = [('West Shore', 158, 286, 45, {'classroom': 24, 'staff_room': 1}), ('Language Shore', 226, 324, 15, {'classroom': 23, 'seminar_room': 4}), ('Lake Centre', 300, 334, 0, {'medical_room': 1, 'offices': 4, 'staff_room': 3, 'computer_lab': 4, 'seminar_room': 4}),
         ('Science Shore', 374, 324, 345, {'science_lab': 7, 'classroom': 12}), ('Media Shore', 442, 286, 315, {'studio': 4, 'art_room': 3, 'music_room': 3, 'classroom': 7})]
write('dighirpar_international', 'Dighirpar International School', 'lake_terraces', 'elite',
      'Five terraced houses step down to the school\'s own lake, and three classrooms float out on it.', 121,
      [(60, 0), (520, 0), (602, 90), (602, 360), (520, 424), (90, 424), (0, 330), (0, 70)],
      [gate('main_gate', 'main', 296, 0, 10), gate('bus_gate', 'bus', 344, 0, 8), gate('east_gate', 'side', 602, 205, 4)],
      [bc('shore_%d' % (i + 1), nm, x, y, 64, 17, t, use, floors=3) for i, (nm, x, y, t, use) in enumerate(shore)] +
      [b('library', 'Lake Library', [122, 196, 42, 42], {'library': 2, 'seminar_room': 4}, floors=2, rnd=True), aud(316, 72, 'Lakeside Theatre'), canteen(276, 356, 48, 26, 'Dining Hall'),
       *[b('floating_class_%d' % (k + 1), 'Floating Classroom %d' % (k + 1), [x - 10, y - 10, 20, 20], {'classroom': 1}, floors=1, rnd=True, over='lake') for k, (x, y) in enumerate(((254, 254), (301, 260), (348, 254)))],
       b('boathouse', 'Glass Boathouse', [436, 206, 40, 20], {'boathouse': 1, 'changing_room': 2}, hall=True), sports(518, 104), practice(520, 214),
       b('workshop', 'Makers\' Hall', [470, 330, 46, 22], {'workshop': 3}, hall=True),
       glass(120, 6, 26), b('hostel', 'North Boarding House', [150, 384, 100, 14], {'hostel_room': 90}, floors=3), b('hostel_east', 'East Boarding House', [350, 384, 100, 14], {'hostel_room': 90}, floors=3)],
      [hover(248, 36), g('forecourt', 'forecourt', 272, 4, 44, 28), g('assembly_ground', 'assembly_ground', 248, 112, 100, 26), track(62, 26), g('cricket_ground', 'cricket_ground', 376, 14, 124, 122, 'oval'),
       g('courts', 'courts', 520, 272, 70, 44), g('swimming_pool', 'swimming_pool', 518, 160, 62, 36), g('lake', 'lake', 186, 160, 230, 122, 'oval'),
       g('pond', 'pond', 34, 146, 56, 40, 'oval'), g('garden', 'garden', 26, 206, 76, 62), g('kitchen_garden', 'kitchen_garden', 46, 296, 62, 44),
       g('bus_stand', 'bus_stand', 324, 6, 48, 28)],
      [p('avenue', 'avenue', 8, (296, 0), (296, 114)), ring('lake_walk', 5, 301, 221, 126, 71), p('shore_steps', 'walk', 7, (298, 136), (298, 152)), p('house_walk', 'walk', 4, (120, 300), (160, 344), (300, 350), (440, 344), (480, 310), (510, 260), (510, 90)),
       p('west_walk', 'walk', 4, (176, 217), (172, 150), (112, 136), (112, 290)), p('east_walk', 'walk', 4, (602, 205), (510, 205), (500, 197), (424, 197)), p('north_walk', 'walk', 4, (300, 350), (268, 350), (268, 404)), p('float_deck_1', 'deck', 4, (254, 287), (254, 266)), p('float_deck_2', 'deck', 4, (301, 292), (301, 272)), p('float_deck_3', 'deck', 4, (348, 287), (348, 266)),
       p('bus_walk', 'walk', 4, (325, 18), (315, 18)), p('bus_road', 'road', 7, (344, 0), (344, 10))],
      'rain_tree', [(268, 125), (328, 125)], 'palm', 'debdaru',
      [grove(28, 208, 72, 58, 'krishnachura', 12), grove(20, 270, 26, 50, 'mango', 11), grove(100, 344, 46, 70, 'mango', 11), grove(456, 360, 60, 50, 'mango', 11), grove(540, 326, 50, 40, 'krishnachura', 11), grove(8, 80, 48, 60, 'jarul', 11), grove(378, 142, 116, 40, 'jarul', 11), grove(436, 232, 60, 44, 'palm', 9), grove(180, 122, 60, 28, 'jarul', 10)],
      [spire(298, 122), bridge(1, 'shore_1', 'shore_2', 2, 180, 308, 196, 314), bridge(2, 'shore_2', 'shore_3', 2, 257, 332, 268, 334), bridge(3, 'shore_3', 'shore_4', 2, 332, 334, 343, 332), bridge(4, 'shore_4', 'shore_5', 2, 404, 314, 420, 308)])

# 12 ---------------------------------------------------------------- Rajhansa House: the formal estate
def house(i, nm, west, y):
    w = [30, y, 14, 62, 44, y, 26, 13, 44, y + 49, 26, 13] if west else [456, y, 14, 62, 430, y, 26, 13, 430, y + 49, 26, 13]
    return b('house_%d' % i, nm, w, {'hostel_room': 60}, floors=3)
swan_east, east_turns = chain(250, 180, 105, [72 + 3, 60, 45, 30], 19)
swan_west, west_turns = chain(250, 180, 105, [105, 120, 135, 150], 19)
write('rajhansa_house', 'Rajhansa House School', 'floating_wings', 'elite',
      'Two white halls spread like the wings of a swan and float over still water, at the end of one long avenue.', 132,
      [(20, 0), (480, 0), (500, 20), (500, 540), (480, 560), (20, 560), (0, 540), (0, 20)],
      [gate('main_gate', 'main', 250, 0, 11), gate('bus_gate', 'bus', 0, 206, 8), gate('stable_gate', 'side', 0, 500, 5)],
      [b('west_wing_hall', 'West Wing Hall', swan_west, {'medical_room': 1, 'offices': 4, 'staff_room': 5, 'science_lab': 6, 'classroom': 28}, floors=4, turns=west_turns, over='mirror_lake'),
       b('east_wing_hall', 'East Wing Hall', swan_east, {'computer_lab': 4, 'seminar_room': 6, 'classroom': 28}, floors=4, turns=east_turns, over='mirror_lake'),
       b('library', 'The Living Library', [226, 348, 48, 26], {'library': 3, 'seminar_room': 4}, floors=4), aud(160, 346, 'Assembly Hall'), b('canteen', 'Dining Hall', [296, 346, 44, 30], {'canteen': 2}, hall=True),
       house(1, 'North Star House', True, 250), house(2, 'River House', True, 340), house(3, 'Swan House', False, 250), house(4, 'Banyan House', False, 340),
       b('arts_house', 'Arts House', [116, 424, 62, 16], {'art_room': 4, 'music_room': 5}, floors=2), b('workshop', 'Workshop', [322, 422, 62, 20], {'workshop': 4}, hall=True),
       sports(24, 146), practice(330, 150), b('stable', 'Stables', [186, 504, 34, 20], {'stable': 1}, hall=True), glass(30, 440, 44, 18)],
      [g('forecourt', 'forecourt', 210, 4, 80, 30), g('mirror_lake', 'lake', 122, 202, 256, 134), g('assembly_ground', 'assembly_ground', 204, 206, 92, 58, 'oval', inside='mirror_lake'),
       track(20, 34), g('cricket_ground', 'cricket_ground', 326, 14, 136, 124, 'oval'),
       g('courts', 'courts', 398, 146, 80, 42), g('swimming_pool', 'swimming_pool', 96, 146, 64, 38), g('pond', 'pond', 239, 74, 22, 108), g('garden', 'garden', 196, 398, 108, 76),
       g('riding_ground', 'riding_ground', 44, 474, 126, 66), g('hockey_ground', 'hockey_ground', 336, 476, 100, 62), g('bus_stand', 'bus_stand', 6, 194, 62, 26), hover(104, 7),
       g('west_lawn', 'lawn', 205, 74, 14, 108), g('east_lawn', 'lawn', 281, 74, 14, 108)],
      [p('avenue', 'avenue', 9, (250, 0), (250, 58)), p('west_drive', 'avenue', 6, (250, 58), (228, 68), (228, 184), (250, 194)), p('east_drive', 'avenue', 6, (250, 58), (272, 68), (272, 184), (250, 194)),
       p('island_deck', 'deck', 9, (250, 194), (250, 210)), p('hall_deck', 'deck', 7, (250, 258), (250, 344)), p('hall_front', 'deck', 6, (241, 282), (259, 282)), p('front_walk', 'walk', 5, (84, 194), (416, 194)), p('pod_link', 'walk', 5, (64, 206), (84, 206)),
       p('arena_walk', 'walk', 4, (272, 130), (330, 130), (344, 137), (344, 146)), p('pool_walk', 'walk', 4, (228, 130), (174, 130), (174, 165), (164, 165)),
       p('sports_walk', 'walk', 4, (84, 194), (40, 194), (40, 186)), p('court_walk', 'walk', 4, (416, 194), (474, 194)),
       p('west_wing_deck', 'deck', 5, (120, 262), (160, 262)), p('east_wing_deck', 'deck', 5, (380, 262), (340, 262)),
       p('axis_walk', 'walk', 5, (250, 342), (214, 342), (214, 388), (250, 388), (250, 552)),
       p('axis_walk_east', 'walk', 5, (250, 342), (286, 342), (286, 388), (250, 388)), p('west_house_walk', 'walk', 5, (84, 194), (84, 464), (180, 464)), p('east_house_walk', 'walk', 5, (416, 194), (416, 464), (320, 464)),
       p('west_shore', 'walk', 5, (84, 262), (120, 262)), p('east_shore', 'walk', 5, (416, 262), (380, 262)), p('house_cross', 'walk', 5, (84, 386), (416, 386)), p('north_cross', 'walk', 5, (180, 464), (196, 484), (304, 484), (320, 464)), p('stable_walk', 'walk', 4, (0, 500), (24, 500), (24, 466), (84, 464)),
       p('bus_road', 'road', 7, (0, 206), (10, 206))],
      'rain_tree', [(226, 242), (274, 242)], 'debdaru', 'debdaru',
      [grove(198, 400, 46, 72, 'krishnachura', 14), grove(258, 400, 44, 72, 'krishnachura', 14), grove(446, 460, 46, 90, 'mango', 12), grove(94, 230, 22, 100, 'jarul', 11), grove(388, 290, 22, 60, 'jarul', 11), grove(4, 420, 24, 40, 'mango', 12)],
      [spire(250, 228, 4), bridge(1, 'west_wing_hall', 'east_wing_hall', 2, 224, 283, 276, 283)])
