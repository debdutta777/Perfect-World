# Kolkata city: how Unreal 5.9 should build and stream it

Survey date 2026-12-29. Read only: no build, editor launch, download or project change was made. **No frame time, VRAM or streaming cost below has been measured.** Section 7 is the experiment that measures them.

**Labels.** [src] = read in engine or project source on this disk. [measured] = I ran it. [web] = sourced, URL in section 10. [est] = my estimate, to be replaced by the experiment.
Paths: `E/` = `D:\TOOLS\Epic Games\UE_5.9\Engine\`, `P/` = `D:\dev\Perfect World\`, `U/` = `Source/PerfectWorld/Private/`.

## 1. Recommendation

**Option (c), a mix that leans to runtime.**

| Part | How it is made | Why |
|---|---|---|
| Building walls, street furniture, trees | Runtime: instances of the baked kit, placed from compact tile data | A few hundred meshes serve the whole city; data is about 20 MB |
| Ground, roads, kerbs, roofs, river banks | Baked by a commandlet: one Nanite mesh per 256 m tile | Real footprints and road shapes are unique geometry. Nanite and distance fields can only be built in the editor (section 2.4) |
| Far city | Runtime: one box or prism instance per building | Costs one instance per building, no HLOD bake |
| Collision | Runtime: one body per tile, boxes and convexes from the same tile data | Never from visible meshes; works with art missing |
| Hero places (Nabapara, Gate sites, landmarks) | The existing C++ emitters, or cooked levels loaded as `ULevelStreamingDynamic` | Existing work is kept |
| World Partition | Not used for the city | Its benefits need a cooked map; the streamer already exists |

This matches the project's written rule (`Docs/WORLD_SCALE.md` section 5: "a project streamer, not World Partition") and the prototype in `U/PerfectWorldKolkataStream.cpp`.

**First thing to prove:** tile publication without hitches. The engine's off-thread collision path is experimental and off by default, and the present prototype registers everything on the game thread.

## 2. What the engine offers in 5.9

### 2.1 Status table

Status is from the `.uplugin` flags or source text. "No flag" means neither beta nor experimental is set; that is not a promise from Epic.

| Feature | Status in 5.9 | Use |
|---|---|---|
| World Partition, Data Layers, level instances, HLOD | Engine core; `WorldPartitionHLODUtilities` 1.0, no flag, on by default [src] | Fallback only |
| FastGeo Streaming | **Experimental** 0.1, off [src]. Epic staff: no roadmap for leaving experimental [web 1] | Test as an optional accelerator |
| PCG | 1.0, no flag, on [src]; production-ready since 5.7 [web 2] | Not needed at runtime. Our rules core places things and must stay authoritative |
| PCG FastGeo interop, PCG Biome, PCG Nanite Assemblies interop | **Experimental** [src] | No |
| Nanite | Core. 5.9 has faster multi-pass culling in large scenes [web 3] | Yes, for all opaque kit and tile meshes |
| Nanite Foliage | **Experimental** in the project setting's own label [src] | No. Ordinary Nanite or masked trees |
| Nanite Assembly tools, Dynamic Wind | **Experimental** [src] | No |
| Lumen | Core. Medium GI (irradiance field, screen-space reflections) targets medium-spec PC at 60 fps [web 4] | Yes, software tracing |
| Lumen far field | `r.LumenScene.FarField` defaults to 0 and is hardware ray tracing only [src] | No |
| MegaLights | Production-ready since 5.8 [web 5], but the 5.9 setting tooltip still says "Experimental" [src]. **Requires hardware ray tracing** [src] | Not at first: `P/Config/Windows/WindowsEngine.ini` sets `r.RayTracing=False` |
| Mass core (`MassEntity`) | Now an engine runtime module, not a plugin [src] | Possible later |
| MassGameplay, MassAI, MassCrowd, ZoneGraph, InstancedActors | **Experimental** [src] | Avoid. Use our own lane graph |
| MassTraffic (City Sample's traffic) | **Not in the engine** [src] | No |
| SmartObjects, StateTree, GeoReferencing | No flag [src] | Optional |
| Water plugin | **Experimental** 0.1 [src] | No. River is a baked flat mesh with a water material |
| Mesh Partition / Mesh Terrain | **Experimental** [src] | No |
| Landscape | Core | No. Kolkata is nearly flat, and runtime creation is not supported in practice; tile meshes cover it |
| Large World Coordinates | Core | Nothing to do: tens of km is far inside its range. Keep tile-local integer or float32 offsets |
| Chaos async body creation | `p.Chaos.EnableAsyncInitBody`: "[Experimental] Master switch", **default false**, read-only, must be set before world init [src] | Test; see 2.3 |
| Runtime navigation around invokers | Core (`bGenerateNavigationOnlyAroundNavigationInvokers`) [src] | Yes, small radius |
| DLSS | Not in this engine install [src]. TSR is built in | TSR |

### 2.2 FastGeo at runtime: useful but limited

`UFastGeoContainer::CreateRuntime` exists, is exported, and drives registration over several frames [src: `E/Plugins/Experimental/FastGeoStreaming/Source/FastGeoStreaming/Internal/FastGeoContainer.h:190`]. Limits found in source:

- The off-thread render path is cooked-only. In editor and PIE the same work runs time-sliced on the game thread (`FastGeo.AllowAsyncRenderWork` help text).
- At runtime only `FFastGeoProceduralISMComponent` can be filled from plain data. It forces `bCollisionEnabled = false` and reports no navigation relevance. The instanced type that has collision is initialised from a component only under `WITH_EDITOR`.
- Its headers are in an `Internal` folder. Unreal Build Tool gives that path to engine modules; a game module would need an added include path. **Not compiled, so not confirmed.**

So FastGeo can speed up drawing data but never supplies our collision. Keep it behind one interface with ordinary `UInstancedStaticMeshComponent` as the default.

### 2.3 Collision is the main streaming risk

- Components in *streamed levels* can pre-register and create physics off-thread (`ULevel::IncrementalPreRegisterComponents`). Components created with `NewObject` + `RegisterComponent`, as the prototype does, do not enter that path [src: `Level.cpp:1870-1965`].
- `FPhysScene_Chaos::PushAsyncCreatePhysicsStateJob(IAsyncPhysicsStateProcessor*)` is exported, so a custom tile component could use the queue directly. It needs the experimental switch above.
- An instanced component makes **one body per instance** (`CreateAllInstanceBodies`). Thousands of facade pieces with collision per tile would be the wrong design. One body holding about 1,000 to 1,500 simple shapes is the right one [est].
- Safe default without any experimental switch: split each tile's collision into 16 sub-cells of 64 m and publish one per frame.

### 2.4 What cannot be done at runtime

- `NaniteBuilder` is an editor module [src: `NaniteBuilder.Build.cs`]. A mesh built in the packaged game is not Nanite.
- Mesh distance fields and Lumen cards are also editor-built [est from general engine knowledge; not traced in source]. A runtime ground mesh would therefore be missing from software Lumen. This is why ground and roofs are baked.

### 2.5 Useful measured or fixed limits

| Item | Value | Source |
|---|---|---|
| Max instances in the GPU scene | 16,777,216 | [src] `SceneDefinitions.h` |
| Instance transform record | 48 bytes compressed, 64 uncompressed, plus custom data | [src] `InstanceUniformShaderParameters.h` |
| Nanite streaming pool default | 512 MB, root pages extra (2,048 initial x 32 KB = 64 MB) | [src] |
| Texture pool by quality 0 to 4 | 400 / 600 / 800 / 1000 / 3000 MB | [src] `BaseScalability.ini` |
| Virtual shadow pages at quality 2 | 2,048 | [src] |
| Level streaming time slice | 5 ms per frame | [src] `BaseEngine.ini` |
| Lumen at High / Epic, 1080p | about 4 ms / 8 ms on consoles | [web 4] |
| Ray tracing scene advice | under 100,000 instances | [web 4] |
| City Sample | about 4 x 4 km; asks for 64 GB RAM, 12 cores, at least 8 GB VRAM | [web 6] |
| This GPU | 8,151 MiB, 316 MiB in use while idle | [measured] |

City Sample is a warning: Epic's own 16 km2 city asks for about three times this machine's RAM. That is the authoring project; it does not show what a packaged game needs.

## 3. The three options compared

City size used: 206 km2, the municipal area [web 7]. At 256 m a side that is about 3,150 tiles.

| Test | (a) Baked World Partition | (b) Fully runtime | (c) Mix |
|---|---|---|---|
| Frame time when still | Good | Same instances, so similar | Similar |
| Streaming hitches | Best supported path | Our work to solve | Our work, plus one async asset load per tile |
| VRAM | HLOD textures and meshes per cell | Lowest | Low; ground meshes add about 50 to 100 MB resident [est] |
| RAM | Cooked cells in and out | Lowest | Low |
| Disk in package | 5 to 15 GB [est] | under 0.1 GB plus kit | 0.5 to 1.5 GB plus kit [est] |
| Bake and cook | Map generation, then HLOD at 0.5 to 2 min per cell: **about 26 to 105 hours** [est], needs `-AllowCommandletRendering` [src] | None beyond the kit | 1 to 5 s per tile: **1 to 4.5 hours** [est] |
| Host power-offs | Poor to fair: many packages, long steps, a map that may be half written | Excellent | Good: each tile is one file with a hash; restart skips finished tiles |
| Manual editor work | None in principle (builders are commandlets) | None | None |
| Public repository | Map must stay out of git | Tile data fits | Tile data in git or a release file; baked meshes never |
| Collision everywhere | Built in | Must be written | Must be written |
| Ground quality, real footprints, Lumen | Best | Weak: boxes, or meshes unknown to Lumen | Good |
| Change one rule, see it | Hours | Seconds | Seconds for walls, minutes for the affected tiles |

(a) loses on bake time, power-offs and disk. (b) loses on ground, roofs and lighting. (c) keeps the strong side of each.

**Tile data size** [measured on synthetic random data]: 200 buildings with footprints and 40 road lines take 7.4 KB raw and 6.6 KB compressed. For 3,150 tiles that is about 21 MB. Real data should compress better than random data. At 350 buildings per tile it is about 34 MB.

## 4. Design

### 4.1 Tiles and rings

The prototype uses 128 m tiles (16 cells x 8 m), keeps 5 x 5 loaded, and so shows at most about 320 m [src]. A city needs a far view.

| Ring | Distance | Content | Update unit |
|---|---|---|---|
| R0 collision | 0 to 192 m | Boxes and convexes, walkable ground | 64 m sub-cell |
| R1 full detail | 0 to 384 m | Every facade bay, balcony, sign, wire, prop | 256 m tile |
| R2 simple | 384 m to 1.2 km | One panel per facade, roof tank, big trees | 256 m tile |
| R3 skyline | 1.2 to 6 km | One box or prism per building, landmarks as own meshes | 1,024 m block |
| Beyond | over 6 km | Haze, sky, a few landmark silhouettes | always loaded |

Unload each ring 64 to 128 m later than it loads, so walking along a border does not thrash. Street canyons and Kolkata haze hide most R2 and R3 changes. R3 for the whole city may simply stay in memory: 500,000 buildings x about 100 bytes = 50 MB [est].

### 4.2 Budgets per tile (256 m) [all est]

Assumption: 130 to 260 buildings per dense tile (2,000 to 4,000 per km2). Real density must come from the map data survey.

| Item | Typical | Hard cap |
|---|---|---|
| R1 instances (a facade bay is **one** mesh, not separate window parts) | 12,000 | 20,000 |
| Different meshes, so instanced components | 60 | 100 |
| R2 instances | 1,500 | 3,000 |
| R3 instances | 200 | 350 |
| Collision shapes | 1,200 | 2,000 |
| Baked ground and roof mesh | 8,000 to 20,000 triangles, 120 to 300 KB | 50,000 |
| CPU memory, R1 tile with instance data and collision | 3 MB | 5 MB |
| Worker time to build | 20 ms | 60 ms |
| Game-thread time to publish, total and per frame | 15 ms in slices of at most 1.5 ms | 2 ms in any one frame |

### 4.3 Budgets for the loaded world [all est]

| Item | Budget |
|---|---|
| Instances in the GPU scene | 200,000 near + 60,000 mid + 200,000 far = about 460,000; cap 800,000 |
| Kit meshes resident | 400 at most; facade bay 0.5k to 4k triangles, hero props as in `KIT_RULES.md` |
| Source triangles drawn through instances | Unlimited in principle; watch overlap, not count. Aim for at most 25 M Nanite triangles rasterised per frame |
| Material types on Nanite | 60 at most, all sharing 4 or 5 parent materials; colour and dirt by per-instance custom data |
| Non-Nanite draw calls | 1,500 (project cap is 2,500 [src]) |
| Vehicles | 40 moving, 150 parked (parked are instances) |
| People | 12 full skeletal, 40 simple skeletal at reduced rate, 150 far instanced figures |
| Shadow-casting local lights at night | 8; the rest unshadowed or emissive |

### 4.4 VRAM on 8 GB [est except where marked]

| Item | MB |
|---|---|
| Windows, desktop, other apps | 500 (316 [measured] idle) |
| Render targets and TSR history, 1080p output | 900 |
| Nanite pool and root pages | 650 (512 + 64 are engine defaults [src]) |
| Virtual shadow pages, quality 2 | 350 |
| Lumen, High or Medium | 450 |
| Distance fields | 300 |
| Texture pool | 1,500 (set by hand; the presets are 1,000 or 3,000 [src]) |
| Non-Nanite meshes, skinned people | 350 |
| GPU scene, buffers, shaders, water, effects | 500 |
| **Total** | **5,500**, leaving about 2,600 spare |

Hardware ray tracing would add acceleration structures for the kit and hundreds of thousands of instances. Leave it off until the city holds 60 fps. RAM target for the packaged game: 8 GB, cap 10 GB of 22 GB.

### 4.5 Frame at 60 fps: 1080p output, about 67% internal (1284 x 722), TSR [est]

| GPU | ms | | CPU game thread | ms |
|---|---|---|---|---|
| Nanite visibility and materials | 3.5 | | Rules, player, camera | 2.0 |
| Virtual shadows | 2.5 | | People and vehicles | 3.5 |
| Lumen GI and reflections | 3.0 | | Tile publication | 1.5 |
| Lights, sky, fog, cloud | 1.8 | | Physics, navigation | 1.5 |
| Non-Nanite, people, glass | 1.2 | | UI, audio, other | 2.0 |
| TSR and post | 1.5 | | | |
| **Total** | **13.5** (project cap 14 [src]) | | **Total** | **10.5** (project cap 12 [src]) |

Settings to start from: shadow, GI, reflection and texture quality 2; GI 1 (Medium) is the first fallback. Trees and hanging cloth should not use world-position offset beyond about 40 m, because motion invalidates shadow pages.

### 4.6 Streaming speed

On foot (6 m/s sprint) a 256 m border is crossed about every 43 s. In a car at 20 m/s it is every 13 s, bringing about 4 to 6 new R1 tiles, so 0.3 to 0.5 tiles per second. With a 15 ms publish cost that is easily spread out. Fast travel uses a scene transition and waits for R0 and R1. Rule: if collision under or ahead of the player (64 m) is missing, the vehicle slows or the transition holds. The player must never fall through.

### 4.7 Walking, navigation, interiors

- Collision, routes and signs all come from the tile data in the portable core. Art may be absent.
- Pedestrians and traffic follow a lane graph derived from roads, not a navigation mesh. A navigation mesh is generated only around invokers (about 60 m) for fights and free movement. A user reports navigation trouble with FastGeo [web 8].
- "Walk everywhere" means every street, lane, yard and ground surface. Interiors for every building are not realistic; open interiors are hero places plus generated ones loaded when a door opens.

## 5. Bake and restore pipeline

1. Source map download (other survey) to `D:\PWWork`, then a script writes one compact file per tile plus a manifest with hashes.
2. Kit FBX build in Blender, then the existing `Tools/Art/unreal/bake_kit.py` import.
3. New commandlet: for each tile, build one ground and roof static mesh with Nanite and distance field. Write to a temporary file, reopen and check it, rename, then add a line to the ledger. A restart skips tiles whose input hash matches.
4. Batches of about 50 tiles per process, so a power-off loses minutes and memory does not grow.
5. Cook as usual, with the city in its own pak chunk. Store finished bakes as a release file if licences allow; GitHub limits a release file to under 2 GB [est from general knowledge].

Baked tile meshes: 3,150 x 120 to 300 KB = 0.4 to 0.95 GB [est].

## 6. Changes needed to the existing streamer

1. Timer at 0.12 s publishes a whole tile in one call (`Publish` -> `Commit`): replace with a queue that registers a few components per frame under a time limit.
2. Every solid colour bucket carries per-instance collision: move collision to one tile body.
3. `MakeCityTile` runs on the pool already: keep that shape.
4. The plan is 4 x 3 districts of 512 m, so 2.05 x 1.54 km [src]. Replace the generated grid with a tile source that can be map data **or** the generator, with stable IDs.
5. No far ring: add R2 and R3.
6. Visible instances use `UInstancedStaticMeshComponent`; hide that behind `ICityTileRenderer` so FastGeo can be tried without touching rules.
7. Decide the compass before importing map data; `canon.md` in this folder reports that the present one is inconsistent.

## 7. The experiment: prove or kill in one to two days

**Scene:** 3 x 3 km (144 tiles) from synthetic data shaped like north Kolkata: 200 buildings per tile, 12,000 R1 instances, at least 60 real kit meshes, ground meshes baked for all 144 tiles, R2 and R3 rings, sun plus haze, 40 cars and 50 people as stand-ins. Packaged **Test** build, 1080p, TSR 67%, quality 2.

**Runs** (automatic camera, CSV profiler, 3 repeats): walk 5 minutes; drive 20 m/s for 5 minutes; rooftop view across the city; 40 teleports; 30-minute soak loop.

**Arms:** A = ordinary instanced components, collision in 64 m sub-cells, no experimental switch. B = A with `p.Chaos.EnableAsyncInitBody=1` and the job queue. C = B with FastGeo runtime containers. Baseline W = 1 km2 baked in World Partition with HLOD, only to time the bake.

| Measure | Pass | Fail |
|---|---|---|
| GPU frame, 95th percentile, walk | up to 14 ms | over 17 ms at GI Medium too |
| Game thread, 95th percentile, drive | up to 11 ms | over 14 ms |
| Worst frame while driving, after first minute | up to 33 ms, and at most 2 frames over 25 ms per minute | any over 50 ms caused by streaming |
| Publish cost in one frame | up to 2 ms | over 4 ms |
| Tile request to visible and solid | up to 1.5 s | over 4 s |
| VRAM peak | up to 6.5 GB | over 7.3 GB |
| Process RAM peak | up to 8 GB | over 11 GB |
| Growth over the soak | under 200 MB | over 500 MB |
| Falls through ground, or missing walls (10,000 downward and sideways traces) | 0 | any that repeats |
| Bake per tile | up to 5 s | over 20 s |
| Kill the bake process at a random time, restart | no lost or bad tile, 5 of 5 | any bad tile accepted |

**Decision.** A passes: ship A and drop B and C. A fails only on publication: take B, or C if B also fails. GPU fails: use the reductions in section 8, retest once. If still failing, cut density and range, not map size. If collision or hitches fail in all arms, use streamed cooked levels per tile (section 8, fallback 1).

**Order:** half a day for the synthetic tile source and arm A; half a day for the ground bake and restart test; one day for packaging, runs, B, C and W. This is a plan estimate; builds and cooks on this machine dominate it and power-offs can stretch it.

## 8. Risks and fallbacks

| Risk | Sign | Fallback |
|---|---|---|
| 1. Game-thread cost of registering tiles | Hitches at tile borders | Cook each tile as a small level and load it with `ULevelStreamingDynamic`: this gets the engine's own incremental registration without a World Partition map. Costs a few GB of disk |
| 2. Experimental switches crash or vanish in 5.10 | Rare crashes under B or C | Arm A stays complete and is the default |
| 3. GPU over budget | Over 14 ms | In order: GI Medium; 58% internal; shadow quality 1; R1 to 256 m; fewer props |
| 4. Masked trees, grilles and wires are expensive in Nanite and shadows | High raster time in lanes | Real geometry for grilles, simple tree crowns, no shadow from thin wires beyond 40 m |
| 5. Many overlapping pieces | Lumen and Nanite overdraw | One mesh per facade bay; no hidden walls between touching houses |
| 6. Software Lumen leaks through thin walls and coarse distance fields | Light in closed rooms | Walls at least 20 cm in distance field; solid inner box per building |
| 7. Night city needs many lights | Shadow cost | Emissive windows, few shadowed lights; MegaLights only after a separate ray tracing test |
| 8. City looks repeated | Same fronts in view | At least 60 facade bays, colour and dirt variation by instance data, hero streets by hand |
| 9. 22 GB RAM during editor bakes and compiles | Paging, killed process | Small batches, never bake during a C++ build |
| 10. Drive wiped | All bakes gone | Scripts and manifest in git, tile bakes in a release file |
| 11. Real map density far above the assumption | Caps exceeded | Merge small huts into row pieces; per-tile cap enforced in data build |

## 9. Size and the owner's "bigger than any other game"

- 206 km2 of continuous walkable city would be about 13 times City Sample's 16 km2 [web 6, 7].
- It cannot honestly be called bigger than **every** game: procedurally generated and older games claim far larger land. A fair claim is "one of the largest walkable real cities in a game", after a check by the design survey.
- With option (c), area costs little at run time: memory depends on the rings, not on city size. It costs bake time and disk in a straight line: 50 km2 is about 0.1 to 0.25 GB and up to 1 hour; 206 km2 about 0.4 to 0.95 GB and 1 to 4.5 hours; 500 km2 about 1 to 2.3 GB and 2 to 11 hours [est].
- Suggested order: 9 km2 test, then 50 km2 of the core along the river, then the full municipal area. Variety of art, not streaming, will be the real limit.

## 10. Sources and gaps

1. https://forums.unrealengine.com/t/fast-geometry-plugin-support-roadmap/2887116 (seen through search results)
2. https://unrealengine.com/en-US/news/unreal-engine-5-7-is-now-available (search result)
3. https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes (read in parts through a summariser)
4. https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine
5. https://tomlooman.com/unreal-engine-5-8-performance-highlights/
6. https://dev.epicgames.com/documentation/en-us/unreal-engine/city-sample-project-unreal-engine-demonstration
7. https://en.wikipedia.org/wiki/Kolkata_Municipal_Corporation (205 or 206.08 km2, search result)
8. https://forums.unrealengine.com/t/does-fastgeo-break-navigation-meshes/2702176 (search result only)

**Not established:** any real frame time or memory; whether a game module compiles against FastGeo's internal headers; real building density; Epic's FastGeo guide (the page returned no text); cook and HLOD times on this machine; whether the current 5.9 project build works.
