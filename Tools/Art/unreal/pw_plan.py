"""Every decision of the import, without Unreal: which file becomes which asset, with which master, parameters and mesh settings.

check_kit.py prints and checks these decisions; bake_kit.py carries out exactly the same ones. Plain Python 3, no packages.
"""
import functools
import hashlib
import json
import os
import shutil
import re

ROOT = "/Game/PW"
MAPS = ("BC", "N", "ORMH")
RECIPE = "1"            # raise it when a setting here or in pw_meshes/pw_materials changes, so that finished assets are made again
TOLERANCE_CM = 0.6
LONG_CM = 1500.0        # longer pieces are open shells of a building or the ground: more Lumen cards and a two-sided distance field, or
                        # their walls are black in reflections and black patches stand in arcades and under ledges
SMALL_CM = 100.0        # a piece smaller than this in every direction gets no distance field
MAX_TEXTURE = 2048      # 13 scans are 4096: at 2 to 3 m a tile, 2048 is already about 1 to 1.5 mm a texel

SURFACE_SCALARS = {"UseMeshUV", "TileMetres", "TintAmount", "NormalStrength", "RoughnessBias", "WetResponse", "Streaks", "GroundSplash",
                   "MacroVariation", "Vary", "TintWhole"}
WORN_SCALARS = {"LowWear", "LowWearBase", "LowWearSpan"}
SCALARS = {
    "M_PW_Surface": SURFACE_SCALARS, "M_PW_SurfaceDisp": SURFACE_SCALARS | {"ReliefAmount", "ReliefGain"}, "M_PW_SurfaceCoat": SURFACE_SCALARS | {"ClearCoat", "ClearCoatRoughness"},
    "M_PW_SurfaceWorn": SURFACE_SCALARS | WORN_SCALARS, "M_PW_SurfaceWornCoat": SURFACE_SCALARS | WORN_SCALARS | {"ClearCoat", "ClearCoatRoughness"},
    "M_PW_GlassClear": {"Dust", "Roughness", "Specular"},
    "M_PW_Plain": {"Roughness", "Metallic"}, "M_PW_PlainCoat": {"Roughness", "Metallic", "ClearCoat", "ClearCoatRoughness"},
    "M_PW_Emissive": {"Strength", "Roughness", "NightOnly"}, "M_PW_Glass": {"Lit", "NightLit", "DayFill", "Wave", "Roughness", "Specular"},
    "M_PW_Prop": {"WetResponse", "RoughnessBias"}, "M_PW_PropMasked": {"WetResponse", "RoughnessBias"},
    "M_PW_Foliage": {"WetResponse", "RoughnessBias", "Translucency"}, "M_PW_Leaf": {"Roughness", "Translucency", "Sway"}}
# pw_campus.MASTERS has the defaults; the names stand here too because this file also runs without the engine.
SCALARS.update({"M_PW_CampusGlass": {"Gap", "Line", "Glow", "Roughness", "Specular"}, "M_PW_CampusGlow": {"Day", "Night", "Roughness"}, "M_PW_CampusField": {"Glow", "Base", "Edge", "Cell", "Scan"},
                "M_PW_CampusVeil": {"Glow", "Rest", "Cell"}, "M_PW_CampusWater": {"Waves", "Roughness", "Deep"}, "M_PW_CampusFar": {"Lit"}})
MOVING = ("surfaces_transit.json", "surfaces_vehicle.json")  # a world-mapped texture would swim over anything that drives
BENT = ("corrugated_iron", "sheet_rusted")  # the wall frame turns in steps, so its texture jumps at every rib; these sheets carry a continuous UV
COAT = (1.0, 0.12)  # strength and roughness for rows that only say "clearcoat"
KNOWN_KEYS = {"id", "set", "tile_m", "kind", "tint", "scalars", "roughness", "metallic", "strength", "masked", "foliage", "two_sided",
              "treat", "clear_coat", "clear_coat_roughness", "see_through", "displace", "master", "tint_whole", "relief", "young", "sway", "glow"}
EMPTY_MASK = 0.35       # a tint mask with less than this share of the picture is no paint at all: the maker of the set left it black


ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path, data):
    """Whole or not at all: this machine is switched off without warning."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=1)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(path + ".new", path)


def write_failure(path, trace, **facts):
    """The report of a script that raised. A crash of the editor leaves no report at all."""
    if path:
        write_json(path, dict(facts, ok=False, failed=True, seconds=0, error=trace, problems=["the script stopped: " + trace.strip().splitlines()[-1]]))


def srgb_to_linear(value):
    c = value / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def file_hash(path):
    total = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            total.update(block)
    return total.hexdigest()


def stamp(*parts):
    return hashlib.sha256(json.dumps([RECIPE, *parts], sort_keys=True).encode()).hexdigest()[:24]


# ------------------------------------------------------------------ surfaces
def surface_rows(art):
    """id -> row from surfaces.json and every surfaces_<family>.json. A repeated id is an error, never a silent win."""
    rows, coated = {}, set()
    for name in sorted(os.listdir(art)):
        if not (name.startswith("surfaces") and name.endswith(".json")):
            continue
        table = read_json(os.path.join(art, name))
        coated |= set(table.get("treatments", {}).get("clear_coat", []))
        for row in table["surfaces"]:
            if row["id"] in rows:
                raise RuntimeError(f"surface id defined twice: {row['id']}")
            rows[row["id"]] = dict(row, file=name)
    for ident in coated:
        rows[ident].setdefault("treat", "clearcoat")
    return rows


@functools.lru_cache(None)
def slot_rules():
    """(swaps, clear). swaps: family -> {slot: surface}, from "slots" in surfaces_<family>.json: that family's meshes show another surface in
    the slot, so that a tram's varnished wood need not be a school desk's. clear: the surfaces one can see through."""
    swaps = {}
    for name in sorted(os.listdir(ART)):
        if name.startswith("surfaces_") and name.endswith(".json"):
            swaps[name[9:-5]] = read_json(os.path.join(ART, name)).get("slots", {})
    rows = surface_rows(ART)
    lost = sorted({s for swap in swaps.values() for pair in swap.items() for s in pair} - set(rows))
    if lost:
        raise RuntimeError(f"slots: no such surface {lost}")
    return swaps, {i for i, r in rows.items() if r.get("see_through")}


@functools.lru_cache(None)
def own_colours():
    """set -> share of the tint mask, mean linear colours of the paint and of what is under it, measured by pw_sets.py --measure. A set that
    is not in it has a full mask."""
    return read_json(os.path.join(ART, "unreal", "set_colours.json"))


def box_surfaces(art):
    """The surfaces that the game puts on its own coloured boxes. They are always baked, all of them: PWArt::Surface leaves the flat paint
    on a box whose surface is missing, so a part of them would show textured and painted boxes side by side. check_kit.py compares this
    file with the table in PerfectWorldArt.cpp."""
    return {i for i in read_json(os.path.join(art, "colour_surfaces.json")).values() if i}


def mask_problem(row, tex):
    """What is wrong with the tint mask of a surface that asks for a tint, or None. Such a surface shows a colour nobody asked for, and
    nothing else would say so."""
    if "tint" not in row or not row.get("set") or row.get("kind", "surface") != "surface":
        return None
    seen = own_colours().get(row["set"])
    if seen and seen["bytes"] != os.path.getsize(texture_files(tex, row["set"])[0]):
        return f"set {row['set']} was made again after its tint mask was measured; run pw_sets.py --measure"
    if seen and seen["share"] < EMPTY_MASK and not row.get("tint_whole"):
        return (f"the tint mask of {row['set']} is empty (share {seen['share']:.2f}), so the tint {row['tint']} would hardly show; "
                "choose another set, drop the tint, or tint the whole picture with \"tint_whole\": true")
    return None


def texture_files(tex, name):
    return [os.path.join(tex, f"T_{name}_{suffix}.png") for suffix in MAPS]


def surface_plan(row, tex):
    """(instance, notes). instance = master, set, scalars, vectors (linear). A note is a wish in the table that is not carried out."""
    kind, notes = row.get("kind", "surface"), []
    scalars, vectors = {}, {}
    tint = [srgb_to_linear(c) for c in row["tint"]] if "tint" in row else None
    coat = "clear_coat" in row or row.get("treat") == "clearcoat"
    unknown = sorted(set(row) - KNOWN_KEYS - {"file"})
    if unknown:
        notes.append(f"unknown keys {unknown}")
    if row.get("displace") or row.get("treat") == "displacement":
        notes.append("displacement is not built: the surface stays flat with its normal map")
    if kind == "surface":
        worn = "LowWear" in row.get("scalars", {})
        master = "M_PW_Surface" + ("Worn" if worn else "") + ("Coat" if coat else "")
        if "relief" in row and master == "M_PW_Surface":     # [share of 4 cm, factor that brings the face of the map up to 1]
            master = "M_PW_SurfaceDisp"
            scalars.update(ReliefAmount=float(row["relief"][0]), ReliefGain=float(row["relief"][1]))
        scalars["TileMetres"] = float(row["tile_m"])
        if row["file"] in MOVING or row["id"] in BENT:
            scalars["UseMeshUV"] = 1.0
        if tint:  # the paint's own mean colour is divided out, so the painted part averages exactly the colour asked for
            seen = own_colours().get(row["set"])
            if seen and not row.get("tint_whole") and seen["share"] >= EMPTY_MASK:
                mean, vectors["Own"] = seen["paint"], seen["own"]
            else:
                mean = read_json(os.path.join(tex, f"T_{row['set']}.json"))["mean_linear"]
                if seen:
                    scalars["TintWhole"] = 1.0  # the shader keeps only light and dark
                    mean = [0.2126 * mean[0] + 0.7152 * mean[1] + 0.0722 * mean[2]] * 3
            vectors["TintNorm"] = [1.0 / max(c, 0.02) for c in mean]
            scalars["TintAmount"] = 1.0
    elif kind == "plain":
        master = "M_PW_PlainCoat" if coat else "M_PW_Plain"
        scalars.update(Roughness=float(row["roughness"]), Metallic=float(row["metallic"]))
    elif kind == "leaf":  # a leaf that is a face of its own, no picture: two tones, light through it, wind in centimetres
        master = "M_PW_Leaf"
        scalars.update(Roughness=float(row.get("roughness", .55)), Translucency=float(row.get("glow", .5)), Sway=float(row.get("sway", 2)))
        vectors["Young"] = [srgb_to_linear(c) for c in row["young"]]
    elif kind == "emissive":  # glass_lit is a lamp in the table but a window in the world
        master = "M_PW_Glass" if row["id"] == "glass_lit" else "M_PW_Emissive"
        scalars.update({"Lit": 5.0} if master == "M_PW_Glass" else {"Strength": float(row.get("strength", 4))})
    elif kind == "glass":
        if row.get("see_through"):
            master = "M_PW_GlassClear"
        else:
            master = "M_PW_Glass"
            vectors["Pane"], tint = [c / max(tint) for c in tint], None
    elif kind == "prop":
        master = "M_PW_Foliage" if row.get("foliage") else "M_PW_PropMasked" if row.get("masked") else "M_PW_Prop"
        if row.get("two_sided") and master == "M_PW_Prop":
            notes.append("two_sided is asked for but the solid prop master is one-sided")
    elif kind == "campus":  # a master of pw_campus.py, named in the row
        master = row["master"]
    else:
        raise RuntimeError(f"{row['id']}: unknown kind {kind}")
    if tint:
        vectors["Tint"] = tint
    if coat and master.endswith("Coat"):
        scalars.update(ClearCoat=float(row.get("clear_coat", COAT[0])), ClearCoatRoughness=float(row.get("clear_coat_roughness", COAT[1])))
    elif coat:
        notes.append(f"clear coat is not built for {master}")
    for name, value in row.get("scalars", {}).items():
        if name in SCALARS[master]:
            scalars[name] = float(value)
        else:
            notes.append(f"scalar {name} does not exist in {master}")
    return dict(master=master, set=row.get("set"), scalars=scalars, vectors=vectors), notes


# ------------------------------------------------------------------ meshes
def families(fbx):
    return sorted(d for d in os.listdir(fbx) if os.path.isdir(os.path.join(fbx, d)) and fbx_files(fbx, d))


def fbx_files(fbx, family):
    """stem -> path. Folders below the family (review material) are not read."""
    folder = os.path.join(fbx, family)
    return {f[:-4]: os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(".fbx")}


def manifest(fbx, family):
    """asset -> row. Only kit_*.json files are listings; placements beside them are not. If two listings name one asset, the newer file
    wins; check_kit compares the winner with the FBX file itself, so a wrong winner cannot pass."""
    folder, rows = os.path.join(fbx, family), {}
    swap, clear = slot_rules()[0].get(family, {}), slot_rules()[1]
    names = [n for n in os.listdir(folder) if n.startswith("kit_") and n.endswith(".json")]
    for name in sorted(names, key=lambda n: (os.path.getmtime(os.path.join(folder, n)), n)):
        for row in read_json(os.path.join(folder, name)):
            surfaces = [swap.get(s, s) for s in row["slots"]]
            rows[row["asset"]] = dict(row, surfaces=surfaces, clear=bool(clear & set(surfaces)))
    return rows


def asset_name(ident):
    """kit.<family>.<piece> -> SM_<family>_<piece>, as PWArt::PieceAssetPath in C++."""
    parts = ident.split(".")
    if len(parts) != 3 or parts[0] != "kit" or not all(re.fullmatch(r"[a-z0-9_]+", p) for p in parts):
        raise ValueError(f"bad piece id {ident}")
    return f"SM_{parts[1]}_{parts[2]}"


def mesh_plan(row):
    """Settings of one mesh. Nanite draws opaque and masked surfaces, and then no LODs are needed. A mesh with see-through glass is drawn the
    classic way with three LODs, because one translucent slot takes the whole mesh out of Nanite. Such a piece is also one that people
    look into, so Lumen gets a finer distance field and more cards for its inside."""
    size = [b - a for a, b in zip(row["min_cm"], row["max_cm"])]
    plan = dict(nanite=True, distance_field=0.0 if max(size) < SMALL_CM else 1.0, collision="none", lightmap=4,
                slots=[f"{ROOT}/Surfaces/MI_{s}" for s in row["surfaces"]])
    if row["clear"]:
        plan.update(nanite=False, lods=[[1.0, 1.0], [0.45, 0.30], [0.12, 0.10]])
        if max(size) >= SMALL_CM:
            plan.update(distance_field=2.0, cards=32)
    elif max(size) > LONG_CM:
        plan.update(cards=32, open_shell=True)
    if any("_leaf_" in i or "_petal_" in i or "_grass" in i for i in row["surfaces"]) and row["asset"].startswith(("SM_mahakaran_", "SM_campus_green_")):
        plan.update(leaves=True, distance_field=0.0 if "_green_" in row["asset"] else 1.0)   # the far versions: Nanite keeps the area of the leaves
        plan.pop("open_shell", None)
    if "_solid_" in row["asset"]:                                  # never drawn: triangles for bodies, no Nanite, no light
        plan.update(nanite=False, distance_field=0.0, cards=0, lods=[[1.0, 1.0]], solid="triangles")
    return plan


def expected_bounds(row):
    """Blender's +Y is Unreal's -Y."""
    low, high = row["min_cm"], row["max_cm"]
    return [(low[0], high[0]), (-high[1], -low[1]), (low[2], high[2])]


def bounds_problem(got, row):
    want = expected_bounds(row)

    def off(other):
        return max(max(abs(g[0] - w[0]), abs(g[1] - w[1])) for g, w in zip(got, other))

    if off(want) <= TOLERANCE_CM:
        return None
    if off(list(zip(row["min_cm"], row["max_cm"]))) <= TOLERANCE_CM:
        return "Y is not mirrored as expected: its front faces the wrong way"
    big = max(b - a for a, b in got) / max(max(b - a for a, b in want), 1e-6)
    size = f" (size is {big:.4g} times the listing: a unit error)" if not 0.8 < big < 1.25 else ""
    return f"bounds {[[round(v, 1) for v in g] for g in got]} differ from {[[round(v, 1) for v in w] for w in want]}{size}"


# ------------------------------------------------------------------ what a run has finished
class State:
    """asset path -> stamp and file size, written after each saved asset, so that a killed run goes on where it stopped."""

    def __init__(self, path, content):
        self.path, self.content = path, content
        self.done = {}
        for source in (path, path + ".bak"):  # a power cut can leave the newest list empty; the one before it is then used
            try:
                self.done = read_json(source)
                break
            except (OSError, ValueError):
                continue

    @staticmethod
    def whole(path):
        """A package starts and ends with Unreal's tag; a file that a power cut left full of zeros does not."""
        with open(path, "rb") as f:
            head = f.read(4)
            f.seek(-4, os.SEEK_END)
            return head == f.read(4) == b"\xc1\x83\x2a\x9e"

    def file(self, asset):
        return os.path.join(self.content, *asset.split("/")[2:]) + ".uasset"

    def current(self, asset, mark):
        """True only when this exact source was baked and the saved file is still whole."""
        entry = self.done.get(asset)
        try:
            return bool(entry) and entry["stamp"] == mark and entry["bytes"] == os.path.getsize(self.file(asset)) > 0 and self.whole(self.file(asset))
        except OSError:
            return False

    def finish(self, asset, mark):
        with open(self.file(asset), "rb+") as f:  # really on the disk before the list says so
            os.fsync(f.fileno())
        self.done[asset] = dict(stamp=mark, bytes=os.path.getsize(self.file(asset)))
        if os.path.exists(self.path) and len(self.done) % 10 == 0:
            try:
                read_json(self.path)
                shutil.copyfile(self.path, self.path + ".bak")
            except (OSError, ValueError):
                pass
        write_json(self.path, self.done)
        with open(os.path.join(os.path.dirname(self.path), "finished.txt"), "a", encoding="utf8") as f:
            f.write(asset + "\n")
