"""Dry run of the art import: checks names, slots, textures, units, axes and sizes of every family, without Unreal or Blender.

  python check_kit.py --art <Tools/Art> --tex <packed textures> --fbx <family folders> [--family a,b] [--report file.json] [--cost]

It reads the FBX files themselves, so it finds what a listing would hide. Prints one line for each family, then the problems (which
stop the import) and the notes (which do not). The last line is DRY_OK or DRY_BAD; the exit code is 0 or 1.
"""
import argparse
import collections
import json
import math
import os
import re
import struct
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pw_fbx  # noqa: E402
import pw_plan as plan  # noqa: E402

# Bytes on disk and in video memory for one triangle or one map. Estimates from the formats, to be replaced by the bake report.
NANITE_BYTES, BC_BYTES = 14.0, 4.0 / 3.0  # Nanite: Epic's published average is about 14 bytes a triangle; BC5/BC7: 1 byte a texel plus mips


def png_problem(path):
    try:
        with open(path, "rb") as handle:
            head = handle.read(26)
            handle.seek(-12, os.SEEK_END)
            tail = handle.read(12)
    except OSError:
        return "missing"
    if head[:8] != b"\x89PNG\r\n\x1a\n" or tail[4:8] != b"IEND":
        return "not a whole PNG file"
    width, height = struct.unpack(">II", head[16:24])
    if width != height or width & (width - 1):
        return f"{width} x {height} is not a square power of two"
    channels = {2: 3, 6: 4}.get(head[25])
    if head[24] != 8 or channels is None or (channels != 4 and not path.endswith("_N.png")):
        return f"bit depth {head[24]}, colour type {head[25]}"
    return None


def check_mesh(stem, path, row, surfaces):
    """(problems, notes, facts) for one FBX file."""
    bad, notes = [], []
    try:
        fbx = pw_fbx.Fbx(path)
    except Exception as error:  # any parse error means the file cannot be trusted
        return [f"cannot be read: {error}"], [], None
    if len(fbx.geometries) != 1 or len(fbx.models) != 1:
        return [f"{len(fbx.geometries)} geometries and {len(fbx.models)} models; one of each is expected"], [], None
    if fbx.other_models:
        notes.append(f"{len(fbx.other_models)} models that are not meshes")
    if fbx.name != stem:
        notes.append(f"the object inside is called {fbx.name}")
    unit = fbx.world.get("UnitScaleFactor")
    if unit != 100.0:
        bad.append(f"unit is {unit} cm; 100 (metres) is expected")
    matrix = fbx.linear()
    if pw_fbx.determinant(matrix) >= 0:
        bad.append("handedness is wrong: the mesh would be mirrored")
    low, high = fbx.unreal_bounds()
    if row is None:
        bad.append("no row in the kit_*.json listings")
    else:
        try:
            if plan.asset_name(row["id"]) != stem:
                bad.append(f"id {row['id']} is asset {plan.asset_name(row['id'])} for the game")
        except ValueError as error:
            bad.append(str(error))
        wrong = plan.bounds_problem(list(zip(low, high)), row)
        if wrong:
            bad.append(wrong)
        if fbx.slots != row["slots"]:
            bad.append(f"slots {fbx.slots} differ from the listing {row['slots']}")
        if fbx.triangles != row["tris"]:
            bad.append(f"{fbx.triangles} triangles, the listing says {row['tris']}")
    used = set(fbx.face_slots)
    if used and max(used) >= len(fbx.slots):
        bad.append("a face uses a slot that does not exist")
    for number, slot in enumerate(fbx.slots):
        if slot not in surfaces:
            bad.append(f"slot {slot} is not a row of any surfaces table")
        if "_skin" in slot.lower():
            bad.append(f"slot {slot}: Unreal cuts names at _SKIN")
        if number not in used:
            notes.append("a slot has no faces, so Unreal will not have it")
    if len(set(fbx.slots)) != len(fbx.slots):
        bad.append("a slot name is repeated")
    if fbx.normals is None:
        notes.append("no normals: Unreal computes them")
    if not fbx.uv_sets:
        bad.append("no UV set")
    mapped = [i for i, s in enumerate(fbx.slots) if s in surfaces and surfaces[s][0]["scalars"].get("UseMeshUV")]
    for slot, (density, empty) in fbx.uv_density(mapped).items() if fbx.uv_sets else ():
        if not 0.5 <= density <= 2.0:
            notes.append(f"slot {fbx.slots[slot]}: UV is {density:.2f} per metre, 1 is expected")
        if empty > 0.05:
            notes.append(f"slot {fbx.slots[slot]}: over {5 if empty < 0.25 else 25 if empty < 0.75 else 75} % of its faces have no UV area, so the texture smears there")
    return bad, notes, dict(triangles=fbx.triangles, slots=fbx.slots, points=len(fbx.points) // 3)


def seams(path, surfaces):
    """slot name -> metres of texture jump, for slots that take their texture from world space (see FRAME in pw_shaders.py)."""
    fbx = pw_fbx.Fbx(path)
    world = [i for i, s in enumerate(fbx.slots) if s in surfaces and surfaces[s][0]["master"].startswith("M_PW_Surface")
             and not surfaces[s][0]["scalars"].get("UseMeshUV")]
    return {fbx.slots[i]: v for i, v in fbx.seams(world, math.pi / 32, math.pi / 16).items()} if world else {}


def placement_pieces(path):
    """Assets that a placement file asks for, whichever of the kit's four layouts it uses."""
    data = plan.read_json(path)
    rows = [r for k in ("pieces", "items", "placements", "optional_placements") if isinstance(data.get(k), list) for r in data[k]]
    return collections.Counter(r.get("asset") or plan.asset_name(r["piece"]) for r in rows)


def catalogue(source):
    """Pieces the game asks for by id, read from the C++ table."""
    path = os.path.join(source, "PerfectWorldArtCatalogue.cpp")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as handle:
        return set(re.findall(r'TEXT\("(kit\.[a-z0-9_]+\.[a-z0-9_]+)"\)', handle.read()))


def box_table(source):
    """Colour -> surface id from the table in PerfectWorldArt.cpp, which is what the game really uses."""
    with open(os.path.join(source, "PerfectWorldArt.cpp"), encoding="utf-8") as handle:
        rows = re.findall(r'\{EArtColour::(\w+), TEXT\("([a-z0-9_]*)"\)\}', handle.read())
    return {colour: surface for colour, surface in rows if surface}


def box_problems(art, source, surfaces):
    """The bake always makes every surface of the game's own boxes. This proves that the list it uses is the whole list of the game."""
    table = box_table(source)
    if not table:
        return ["the colour table in PerfectWorldArt.cpp was not found: the box surfaces cannot be checked"]
    out = [f"box surface {s} is used by the game but colour_surfaces.json leaves it out" for s in sorted(set(table.values()) - plan.box_surfaces(art))]
    return out + [f"box surface {s} has no usable row in any surfaces table" for s in sorted(set(table.values()) | plan.box_surfaces(art)) if s not in surfaces]


def main():
    ask = argparse.ArgumentParser()
    for name in ("--art", "--tex", "--fbx"):
        ask.add_argument(name, required=True)
    ask.add_argument("--family", default="")
    ask.add_argument("--report")
    ask.add_argument("--cost", action="store_true", help="list the heaviest pieces")
    ask.add_argument("--seams", action="store_true", help="measure texture jumps on round walls (adds about 10 s)")
    args = ask.parse_args()
    started, problems, notes = time.time(), [], []
    present = plan.families(args.fbx)
    chosen = [f.strip() for f in args.family.split(",") if f.strip()] or present
    if set(chosen) - set(present):
        raise SystemExit(f"unknown families {sorted(set(chosen) - set(present))}; present: {present}")
    surfaces, wishes = {}, {}
    for ident, row in plan.surface_rows(args.art).items():
        if row.get("set") and not os.path.exists(os.path.join(args.tex, f"T_{row['set']}.json")):
            problems.append(f"surface {ident}: texture set {row['set']} has no T_{row['set']}.json")
            continue
        instance, wishes[ident] = plan.surface_plan(row, args.tex)
        surfaces[ident] = (instance, row)
        wrong = plan.mask_problem(row, args.tex)
        if wrong:
            problems.append(f"surface {ident}: {wrong}")
    source = os.path.join(args.art, "..", "..", "Source", "PerfectWorld", "Private")
    problems += box_problems(args.art, source, surfaces)
    boxes, round_walls = plan.box_surfaces(args.art), []
    facts, everywhere, used = {}, {}, collections.defaultdict(set)
    for family in present:
        for stem in plan.fbx_files(args.fbx, family):
            other = everywhere.setdefault(stem.lower(), family)
            if other != family:
                problems.append(f"{stem}: exported by {other} and by {family}")
    for family in chosen:
        files = plan.fbx_files(args.fbx, family)
        rows = plan.manifest(args.fbx, family)
        problems += [f"{family}/{a}: listed but there is no FBX file" for a in rows if a not in files]
        triangles = bad_here = 0
        for stem, path in files.items():
            bad, small, fact = check_mesh(stem, path, rows.get(stem), surfaces)
            problems += [f"{family}/{stem}: {b}" for b in bad]
            notes += [f"{family}/{stem}: {n}" for n in small]
            bad_here += bool(bad)
            if fact and args.seams:
                round_walls += [(length, f"{family}/{stem}", slot) for slot, length in seams(path, surfaces).items()]
            if fact:
                facts[stem] = dict(fact, family=family, bytes=os.path.getsize(path))
                triangles += fact["triangles"]
                for slot in rows[stem]["surfaces"] if stem in rows else fact["slots"]:
                    used[slot].add(family)
        folder = os.path.join(args.fbx, family)
        for name in sorted(os.listdir(folder)):
            if name.endswith(".json") and not name.startswith("kit_"):
                pieces = placement_pieces(os.path.join(folder, name))
                gone = sorted(a for a in pieces if a.lower() not in everywhere)
                problems += [f"{family}/{name}: places {a}, which has no FBX file" for a in gone]
                print(f"PLACEMENT {family}/{name}: {sum(pieces.values())} rows, {len(pieces)} pieces, {len(gone)} without a file")
        print(f"FAMILY {family}: {len(files)} files, {len(rows)} listed, {triangles} triangles, {bad_here} with problems, {time.time() - started:.0f} s")
    sets = {surfaces[s][0]["set"] for s in set(used) | boxes if s in surfaces and surfaces[s][0]["set"]} | {"limewash_aged", "weather_noise"}
    all_sets = {i["set"] for i, _ in surfaces.values() if i["set"]}
    for name in sorted(sets):
        for path in plan.texture_files(args.tex, name):
            wrong = png_problem(path)
            if wrong:
                problems.append(f"texture {os.path.basename(path)}: {wrong}")
    for ident in sorted(used):
        notes += [f"surface {ident}: {n}" for n in wishes.get(ident, [])]
    wanted = catalogue(source)
    absent = collections.Counter(i.split(".")[1] for i in wanted if plan.asset_name(i).lower() not in everywhere)
    total = sum(f["triangles"] for f in facts.values())
    png = sum(os.path.getsize(p) for s in sets for p in plan.texture_files(args.tex, s) if os.path.exists(p))
    megabytes = len(sets) * 3 * plan.MAX_TEXTURE ** 2 * BC_BYTES / 2 ** 20
    print(f"TOTAL {len(facts)} meshes, {total} triangles (about {total * NANITE_BYTES / 2 ** 20:.0f} MB of Nanite data), {len(used)} surfaces in use, "
          f"{len(sets)} of {len(all_sets)} texture sets ({png / 2 ** 30:.2f} GB of PNG, {megabytes:.0f} MB in video memory if all were at full size)")
    print(f"BOXES {len(boxes)} surfaces for the game's own boxes, always baked; {len(boxes - set(used))} of them are in no chosen family; "
          f"{len(boxes | set(used))} surfaces in all")
    for length, name, slot in sorted(round_walls, reverse=True):
        if length >= 1.0:
            print(f"SEAMS {name} {slot}: {length:.1f} m of texture jumps on round or bent faces")
    print("MASTERS", dict(collections.Counter(surfaces[s][0]["master"] for s in used if s in surfaces)))
    print(f"GAME asks for {len(wanted)} pieces by id; no FBX here for {dict(absent)} (the game keeps its boxes for those)")
    if args.cost:
        for stem, fact in sorted(facts.items(), key=lambda kv: -kv[1]["triangles"])[:25]:
            print(f"HEAVY {stem} {fact['triangles']} triangles, {len(fact['slots'])} slots, FBX {fact['bytes'] / 2 ** 20:.1f} MB")
    for line in problems:
        print("PROBLEM", line)
    for line, count in collections.Counter(re.sub(r"^(\S+?)/\S+: ", r"\1: ", n) for n in notes).most_common():
        print("NOTE", line, f"(x{count})" if count > 1 else "")
    if args.report:
        inside = [p.split("/")[0] for p in problems if p.split("/")[0] in chosen and "/" in p]
        plan.write_json(args.report, dict(families=chosen, bad_families=sorted(set(inside)), other_problems=len(problems) - len(inside), meshes=facts, problems=problems, notes=notes, texture_sets=sorted(sets), png_bytes=png,
                                          triangles=total, surfaces=sorted(boxes | set(used))))
    print("DRY_BAD" if problems else "DRY_OK", len(facts), "meshes,", len(problems), "problems,", len(notes), "notes,", round(time.time() - started), "s")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
