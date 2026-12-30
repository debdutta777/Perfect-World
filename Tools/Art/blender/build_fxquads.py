"""Quads for the leaves and the mist of a place that has no city streamer (mahakaran_fx.py). blender -b --python build_fxquads.py -- <out dir>

Every quad is a millimetre wide at the pivot; the material M_PW_Fx* moves its corners. UV0 is the corner, UV1 to UV3 are the quad's own numbers
and its rank, as PerfectWorldCityParticles.cpp makes them in the game. V is turned round because Unreal's importer turns it back.
"""
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pwkit  # noqa: E402

out = sys.argv[sys.argv.index("--") + 1]
for name, count in (("leaf", 260), ("mist", 60)):
    pwkit.reset()
    rng, e = random.Random(5), .0005
    me = bpy.data.meshes.new("q")
    v, f = [], []
    for i in range(count):
        z = i * 1e-6
        f.append(tuple(range(len(v), len(v) + 4)))
        v += [(-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z)]
    me.from_pydata(v, [], f)
    layers = [me.uv_layers.new(name=f"UV{k}") for k in range(4)]
    for i, poly in enumerate(me.polygons):
        own = [(rng.random(), rng.random()) for _ in range(2)] + [((i + .5) / count, rng.random())]
        for corner, li in enumerate(poly.loop_indices):
            for layer, uv in zip(layers, [((0, 1, 1, 0)[corner], 1 - (0, 0, 1, 1)[corner]), *own]):
                layer.data[li].uv = uv
    me.materials.append(pwkit.slot("quads"))
    ob = bpy.data.objects.new(f"SM_fxquads_{name}", me)
    bpy.context.scene.collection.objects.link(ob)
    pwkit.export_fbx(ob, out)
print("FXQUADS_OK")
