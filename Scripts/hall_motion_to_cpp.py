"""Turns the motion files of the practice mock-ups into tables for the game.

  python Scripts/hall_motion_to_cpp.py <folder with motion_runner.json, motion_ram.json, motion_roller.json>

The files come from Tools/Art/blender/kit_practice_motion.py. Angles are stored in tenths of a degree, places in hundredths of a
centimetre, in Blender's axes; PerfectWorldHallRigs.cpp turns them into Unreal's. Run it again whenever the clips change."""
import json
import os
import sys

FAMILIES = ("runner", "ram", "roller")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Source", "PerfectWorld", "Private", "PerfectWorldHallMotionData.cpp")


def main(folder):
    joints, clips, tracks, keys, rigs = [], [], [], [], []
    for family in FAMILIES:
        with open(os.path.join(folder, f"motion_{family}.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        names = list(data["joints"])
        rigs.append((family, len(joints), len(names), len(clips), len(data["clips"])))
        for name, row in data["joints"].items():
            parent = names.index(row["parent"]) if row["parent"] else -1
            assert parent < names.index(name), f"{family}.{name} comes before its parent"
            joints.append((name, row["part"] or "", parent, row["place_cm"], row["rest_deg"]))
        for name, clip in data["clips"].items():
            first = len(tracks)
            for joint, key in clip["keys"].items():
                for kind, scale in (("rot_deg", 10), ("place_cm", 100)):
                    if kind not in key:
                        continue
                    assert len(key[kind]) == clip["frames"], f"{family}.{name}.{joint}"
                    tracks.append((names.index(joint), 0 if kind == "rot_deg" else 1, len(keys)))
                    for row in key[kind]:
                        for value in row:
                            whole = round(value * scale)
                            assert -32768 <= whole <= 32767, f"{family}.{name}.{joint}: {value}"
                            keys.append(whole)
            clips.append((name, clip["seconds"], clip["loop"], clip["frames"], first, len(tracks) - first))
    lines = ['#include "PerfectWorldHallRigs.h"', "", "// Written by Scripts/hall_motion_to_cpp.py. Do not edit by hand.", "", "namespace PWHall", "{", "namespace", "{", "const int16 HallMotionKeys[] = {"]
    for i in range(0, len(keys), 30):
        lines.append("    " + ",".join(str(k) for k in keys[i:i + 30]) + ",")
    lines += ["};", "const FMotionTrack HallMotionTracks[] = {"]
    lines += [f"    {{{j}, {k}, {o}}}," for j, k, o in tracks]
    lines += ["};", "const FMotionJoint HallMotionJoints[] = {"]
    lines += [f'    {{TEXT("{n}"), TEXT("{p}"), {q}, {{{a[0]}f, {a[1]}f, {a[2]}f}}, {{{r[0]}f, {r[1]}f, {r[2]}f}}}},' for n, p, q, a, r in [(n, p, q, [float(v) for v in a], [float(v) for v in r]) for n, p, q, a, r in joints]]
    lines += ["};", "const FMotionClip HallMotionClips[] = {"]
    lines += [f'    {{TEXT("{n}"), {float(s)}f, {"true" if l else "false"}, {f}, {t}, {c}}},' for n, s, l, f, t, c in clips]
    lines += ["};", "const FMotionRig HallMotionRigs[] = {"]
    lines += [f'    {{TEXT("{n}"), {a}, {b}, {c}, {d}}},' for n, a, b, c, d in rigs]
    lines += ["};", "} // namespace", "", "const FMotionTables& MotionTables()", "{", "    static const FMotionTables Tables{HallMotionRigs, HallMotionJoints, HallMotionClips, HallMotionTracks, HallMotionKeys,",
              "                                     UE_ARRAY_COUNT(HallMotionRigs), UE_ARRAY_COUNT(HallMotionKeys)};", "    return Tables;", "}", "} // namespace PWHall", ""]
    with open(OUT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    print(f"{os.path.normpath(OUT)}: {len(joints)} joints, {len(clips)} clips, {len(tracks)} tracks, {len(keys)} numbers")


if __name__ == "__main__":
    main(sys.argv[1])
