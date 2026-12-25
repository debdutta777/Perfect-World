# Rules for building a mesh kit family

Read `blender/pwkit.py` (the modelling library) and `blender/kit_openings.py` (the finished example) first. One family is one
file, `blender/kit_<family>.py`, owned by one person or agent.

## What you may write

| File | Rule |
|---|---|
| `Tools/Art/blender/kit_<family>.py` | Yours. At most 700 lines; split into `kit_<family>_b.py` if it grows |
| `Tools/Art/surfaces_<family>.json` | Yours, only if a surface is really missing. Same row format as `surfaces.json`; ids start with your family name |
| `D:\PWWork\artlab\fbx\<family>\`, `D:\PWWork\artlab\sheets\<family>*.png` | Your build outputs. Never committed |
| Everything else | Read only. If the library lacks a shape, write a helper in your own file. Do not commit |

## Geometry contract

- Metres, Z up. The front of a piece faces **-Y**. Pivot of a wall piece: bottom centre, on the outer wall plane (y = 0); it
  projects to -Y. Pivot of a free-standing piece: floor, centred on its footprint. Doors: on the hinge line at floor level,
  leaf along +X. Vehicles face **+X**, pivot on the ground at the centre.
- Real size, from the numbers in your brief. They match collision that already exists, so stay within 3 cm of the given
  envelope. Seats, table tops, steps and rails must be at the exact height given.
- Asset name: `kit.<family>.<piece>` becomes `SM_<family>_<piece>`. Ids are lower case and permanent.
- UV0 is in metres with the grain along V (`pwkit` does this). Material slots are surface ids from the json files.
- No perfectly sharp edge: bevel everything (2 to 10 mm). No two coplanar faces. No loose or inside-out faces.
- Triangles: small prop 0.5k-6k, furniture 3k-20k, large street object 10k-60k, vehicle 40k-120k. Nanite handles density, so
  spend triangles on silhouettes, thickness and joints, not on flat surfaces.

## What makes it look real

1. **Construction.** Model how the thing is made: frames and panels, legs with stretchers, hinges, bolts, seams, hems, gaskets.
2. **Thickness and gaps.** Doors have a gap, drawers have a reveal, cloth has a hem, sheet metal is folded at the edge.
3. **Use, not dirt.** Slight sag, a cushion dent, a shutter a little askew, one mended part. Poor homes and the children's home
   get the same care as any other; never a grime filter.
4. **Small irregularity.** Use `p.rng`, a degree or a few millimetres. Never random in a way that changes the envelope.
5. **Kolkata.** Teak and painted steel, red oxide floors, iron grilles, enamel and steel vessels, cane, jute, cotton.

## Never

Real brands, badges, logos or copied product designs. Copies of another game's objects. Religious images or objects. Readable text
(leave a flat panel in the slot `sign_face`; the game typesets it). Gore. Anything sexualised.

## Build, look, fix

```
"D:\Tools\blender\blender.exe" -b --factory-startup --python Tools/Art/blender/build_kit.py -- --modules kit_<family> ^
  --out D:\PWWork\artlab\fbx\<family> --textures D:\PWWork\artlab\tex --sheet D:\PWWork\artlab\sheets\<family>_1.png --samples 32 ^
  --only kit.<family>.a,kit.<family>.b
```

- Put 4 to 8 pieces of similar size on one sheet. Seven families share one graphics card: 32 samples is enough.
- **Open every sheet and look at it.** Fix what looks wrong and render again. A piece is finished when you would believe a photo
  of it at two metres. Magenta means a slot has no surface row.
- The run must exit 0 with no `PROBLEM` line, and every printed size must match the brief.
