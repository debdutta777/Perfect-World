"""Write the 2042 school kit as FBX for Unreal, with a list of where each piece stands.
blender -b --factory-startup --python bake_magischool.py -- [lalkuthi,rajhansa,rooms] [folder]
Every mesh is saved once, about its own origin, in metres. placements_<what>.json holds one row for each copy: mesh name and a 4 by 4
matrix (rows), from the south-west corner of the campus, X east, Y north, Z up. People and trees are not written: they come from their own kits
and are listed as "from another kit"."""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_magischool as S
import kit_magischool_lib as L
import pwkit
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[:1] + ["--", "none"]  # view_magischool reads its own arguments when it is loaded
import view_magischool as V
import view_magischool_more as M


def main():
    args = ARGS
    what = (args[0] if args else "lalkuthi,rajhansa,rooms").split(",")
    out = args[1] if len(args) > 1 else "D:/PWWork/artlab/fbx/schools"
    os.makedirs(out, exist_ok=True)
    L.looks()
    M.extra()
    done = {}
    for name in what:
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        for me in list(bpy.data.meshes):
            bpy.data.meshes.remove(me)
        S.MESH.clear()
        if name == "rooms":
            import kit_magischool_rooms as R
            for i, make in enumerate((R.classroom, R.library, R.arena)):
                make()
            for piece in (R.desk, R.chair, R.leaf_book, R.shelf, R.float_deck, R.carrier):
                L.place(S.once(piece.__name__, piece))
        else:
            K = __import__("kit_magischool_" + name)
            K.build(S.read_plan(V.PLANS, {"lalkuthi": "lalkuthi_government", "rajhansa": "rajhansa_house"}[name]))
        bpy.context.view_layer.update()
        for me in bpy.data.meshes:  # the same name for another shape, such as the grounds of the second school
            if me.name in done and done[me.name]["faces"] != len(me.polygons):
                me.name = me.name + "_" + name
        rows, first = [], {}
        for ob in list(bpy.data.objects):
            if ob.type != "MESH":
                continue
            if "." in ob.data.name:
                ob.data.name = ob.data.name.replace(".", "_")
            own = ob.data.name.startswith("SM_magischool_") or "plant_" in ob.data.name
            rows.append(dict(mesh=ob.data.name if own else "from another kit: " + ob.data.name, at=[[round(v, 4) for v in r] for r in ob.matrix_world]))
            if own:
                first.setdefault(ob.data.name, ob.data)
        for n, me in first.items():
            if n in done and done[n]["faces"] == len(me.polygons):
                continue
            ob = bpy.data.objects.new("x", me)
            bpy.context.scene.collection.objects.link(ob)
            for other in bpy.data.objects:
                if other.name == n:
                    other.name = n + "_placed"
            ob.name = n
            pwkit.export_fbx(ob, out)
            me.calc_loop_triangles()
            done[n] = dict(faces=len(me.polygons), triangles=len(me.loop_triangles), slots=[m.name for m in me.materials if m], size_m=[round(v, 2) for v in ob.dimensions])
            bpy.data.objects.remove(ob)
        json.dump(rows, open(f"{out}/placements_{name}.json", "w"), separators=(",", ":"))
        tris = sum(done[r["mesh"]]["triangles"] for r in rows if r["mesh"] in done)
        print("BAKED", name, len(first), "meshes", len(rows), "copies", tris, "triangles without trees and people", flush=True)
    json.dump(done, open(f"{out}/kit_magischool.json", "w"), indent=1)


if __name__ == "__main__":
    main()
