"""An open umbrella for the people of kit_people.py: the hand is at the origin, the cloth above. blender -b --python kit_people_umbrella.py -- <out folder>
The second UV set names the part as in kit_people.PARTS: cloth 2, shaft 9, grip 6."""
import math
import os
import sys

import bmesh
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
uv, part = bm.loops.layers.uv.new("UVMap"), bm.loops.layers.uv.new("Part")


def face(points, kind, coords=None):
    f = bm.faces.new([bm.verts.new(p) for p in points])
    f.smooth = True
    for i, l in enumerate(f.loops):
        l[uv].uv = coords[i] if coords else (points[i][0], points[i][1])
        l[part].uv = ((kind + .5) / 16, .5)


def rod(a, b, r, kind, n=8):
    for k in range(n):
        p, q = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        face([(a[0] + r * math.cos(p), a[1] + r * math.sin(p), a[2]), (a[0] + r * math.cos(q), a[1] + r * math.sin(q), a[2]), (b[0] + r * math.cos(q), b[1] + r * math.sin(q), b[2]), (b[0] + r * math.cos(p), b[1] + r * math.sin(p), b[2])], kind)


TOP, R, RIBS, RINGS = .82, .54, 8, 6
rod((0, 0, -.04), (0, 0, TOP + .07), .0055, 9)
rod((0, 0, -.13), (0, 0, .05), .013, 6, 10)


def cloth(t, a):
    """t from the top 0 to the hem 1; between two ribs the cloth is pulled in and up."""
    s = abs(math.sin(a * RIBS / 2))
    r = R * math.sin(t * 1.18) / math.sin(1.18) * (1 - .055 * s * t)
    return r * math.cos(a), r * math.sin(a), TOP - .27 * (1 - math.cos(t * 1.18)) / (1 - math.cos(1.18)) + .020 * s * t


N = RIBS * 4
for under in (0, 1):
    for i in range(RINGS):
        for k in range(N):
            a, b, t, u = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N, i / RINGS, (i + 1) / RINGS
            ring = [cloth(t, a), cloth(u, a), cloth(u, b), cloth(t, b)]
            ring = ring[1:] if i == 0 else ring
            ring = [(x, y, z - .003 * under) for x, y, z in ring]
            face(ring[::-1] if under else ring, 2)
for k in range(RIBS):                                                # ribs and stretchers
    a = 2 * math.pi * k / RIBS
    x, y, z = cloth(.55, a)
    for p, q in (((0, 0, TOP - .30), (x, y, z - .008)), ((0, 0, TOP - .012), (x, y, z - .008)), ((x, y, z - .008), tuple(c - (.006 if j == 2 else 0) for j, c in enumerate(cloth(1, a))))):
        w = .0022
        nx, ny = -math.sin(a) * w, math.cos(a) * w
        face([(p[0] - nx, p[1] - ny, p[2]), (q[0] - nx, q[1] - ny, q[2]), (q[0] + nx, q[1] + ny, q[2]), (p[0] + nx, p[1] + ny, p[2])], 9)
        face([(p[0] + nx, p[1] + ny, p[2]), (q[0] + nx, q[1] + ny, q[2]), (q[0] - nx, q[1] - ny, q[2]), (p[0] - nx, p[1] - ny, p[2])], 9)
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts], dist=.0004)
me = bpy.data.meshes.new("SM_people_umbrella")
bm.to_mesh(me)
ob = bpy.data.objects.new("SM_people_umbrella", me)
bpy.context.scene.collection.objects.link(ob)
me.materials.append(bpy.data.materials.new("wear"))
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(sys.argv[sys.argv.index("--") + 1], "SM_people_umbrella.fbx"), use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", path_mode="STRIP")
print("UMBRELLA", len(me.polygons))
