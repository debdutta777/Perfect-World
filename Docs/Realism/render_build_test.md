# Rendering, build, cook, packaging, acceptance testing

Repo: `C:\Users\Administrator\Documents\GitHub\Perfect-World`, branch `integrate/ui-phase1-lane-week`, HEAD `9bab1d8` plus uncommitted work. Line numbers are from the live files, 2026-12-25.
Short paths: `Priv/` = `Source/PerfectWorld/Private/`.

**How sure is this?** The engine is not installed and nothing was built or run. Marks used below:
- (no mark) read in the repo, the scripts or the D: folders.
- **[E]** general Unreal knowledge, not checked against the 5.8.3 source. Check with `DumpConsoleCommands` or the engine ini files once it is back.
- **[P]** a proposal or an estimate, not measured.

---

## 0. The points that matter most

1. **All outdoor light comes from one function**, `APerfectWorldBlockTestGameMode::BuildSkyAndSun()` (`Priv/PerfectWorldBlockTestGameMode.cpp:217-263`). It runs once in `StartPlay()` (`:105-110`). The sun never moves.
2. **There is no post-process volume, no exposure setting and no camera post-process override** anywhere in the module. Everything is engine default, including auto exposure.
3. **`Config/DefaultEngine.ini:8-12` turns GI and reflections off.** No shader model, RHI, anti-aliasing, shadow or distance-field setting exists.
4. **No `/Game` asset exists.** `Content/` holds 5 files, all fonts and their licence. Assets loaded by a string path will be missing from the package unless a cook rule is added.
5. **No automated check measures frame time, draw calls, triangles or memory.** The budgets exist only in documents. A 10 fps build can PASS every scenario.
6. **Most acceptance checks use collision and coordinates, not visuals.** Keep the block collision and replace only what is drawn, and most of them survive.
7. **An art lab already exists** at `D:\PWWork\artlab`, with ini values, physical light values and a screenshot script (no Unreal render from it exists here yet). Start from it (sections 2 and 5.4).

---

## 1. Lights, sky, fog, exposure, post process

### 1.1 Outdoor rig (all in `Priv/PerfectWorldBlockTestGameMode.cpp`)

| Line | Item | Value set | Left at engine default |
|---|---|---|---|
| 36-37, 229 | Sun rotation | pitch -15, yaw 30 | |
| 234 | Sun mobility | Movable | |
| 235 | Atmosphere sun light | true | intensity, colour, temperature, source angle, cascades, shadow distance |
| 227 | `ASkyAtmosphere` | spawned only | every property |
| 244-247 | `ASkyLight` | Movable, `bRealTimeCapture = true`, `RecaptureSky()` | intensity, lower hemisphere |
| 252 | `AExponentialHeightFog` | at Z = `PWLane::GroundZ` (-200) | volumetric fog (off), colour |
| 40, 257 | Fog density | 0.012 | |
| 41, 258 | Fog height falloff | 0.25 | |
| 259 / 260 | Fog start / max opacity | 1000 cm / 0.75 | |
| absent | Clouds, post-process volume, exposure, moon, weather | none | |

The header comment (`:34-35`) records the intent: low sun raking +X from behind the start camera, right-hand facades warm, left row in shade.

### 1.2 Local lights (all Movable point lights, in lumens)

| Where | Lights | Colour (linear) | Lumens | Radius cm | Shadows |
|---|---|---|---|---|---|
| `Priv/PerfectWorldKolkataLane.cpp:80-101` `SpawnWarmLights` | at most 4 (`WarmLightCount` :44), nearest X 900 (:45) | 1.0, 0.72, 0.42 | 600 | 650 | off |
| `Priv/PerfectWorldKolkataLane.cpp:104-124` `SpawnRoomLights` | every `Scene.RoomLights` | 1.0, 0.78, 0.5 | per spec, default 700 (`PerfectWorldLaneBlocks.h:243`) | per spec | **on**, source radius 6 |
| `Priv/PerfectWorldLaneHomeFurniture.cpp:330-335` | 6 in the opening home | temperature authored 2900/4000 K | 700-900 | 225-300 | on |
| `Priv/PerfectWorldLaneCareInterior.cpp:466-482` | children's home (test allows 5-9) | temperature authored | per table | per table | on |
| `Priv/PerfectWorldSchoolCampus.cpp:164-188` `ScSpawnLights` | indoor | 1.0, 0.82, 0.58 | 900 (Room :149, Office :77) | 700 / 650 | on, source radius 6 |
| same | outdoor | 1.0, 0.74, 0.44 | 700 (Block :119), 1400 (Gate :116) | 650 / 900 | off |
| `Priv/PerfectWorldAwakeningSpawn.cpp:16-37` `AwFlSpawnLights` | dungeon floor | per light | 2500 default, 2000 safe area | per light | off |

Findings:
- **Authored colour temperature is ignored.** `HomeLightSpecs` and `CareLightSpecs` carry `ColourTempK`, but `FLaneRoomLight` receives only position, radius and lumens, and `SpawnRoomLights` uses one constant colour. The 4000 K kitchen looks the same as the 2900 K living room.
- **Lamps and sun are not on one scale.** The sun is at the engine default (about 10 lux **[E]**). A 900 lm point light is about 72 lux at 1 m, so a room lamp outshines the sun. Moving to a physical sun (the lab uses 75,000 lux) without setting exposure per area will make rooms look unlit or the street blown out.
- **Interiors are lit today by unoccluded sky light**, because GI is off. Lumen will occlude it and rooms will get much darker. Plan a room-light and exposure pass.

### 1.3 Time of day

**The clock does not drive any light.** `UPWLaneLifeSubsystem::GetMinuteOfDay()` (`Priv/PerfectWorldLaneLifeClock.cpp:112-115`) is the source of truth. Its only visual user is traffic: `Priv/PerfectWorldTrafficPresenter.cpp:163-164` calls `Vehicle->SetNight(Hour < 5 || Hour >= 18)`.

So 23:00 looks like early morning. `Docs/ASSET_PIPELINE.md:77` describes a sun moving 15 degrees per game hour; that was never built.

**Seam [P]:** move `BuildSkyAndSun` into a new `UWorldSubsystem` or actor that owns the sun, sky, fog and one unbound post-process volume, and applies a curve keyed on `GetMinuteOfDay()`. Notes:
- Read the clock, never write it. Presentation must not touch world state or the world hash.
- The clock jumps (sleep, `JumpClockStep`, year compression). Snap on a jump and reset exposure history, or the next screenshot is wrong.
- Lumen and the real-time sky capture need time to settle after a jump **[E]**.
- `StartPlay` also builds the title view, so the rig must work before a life has started. Fall back to a fixed hour there.

---

## 2. Renderer configuration

### 2.1 Today

`Config/DefaultEngine.ini` (12 lines): `r.Mobile.ShadingPath=0`, `r.DynamicGlobalIlluminationMethod=0`, `r.ReflectionMethod=0`, `r.RayTracing=False`, game mode and Entry map. No code in the module sets a renderer CVar, scalability level or `GameUserSettings`.

Hardware on this machine: RTX 5060, 8151 MiB, driver 610.47.

The committed `DefaultEngine.ini` is clean in both checkouts now. It must stay unmodified, because editor launches add the local token there.

### 2.2 The art lab values (not yet rendered here)

`D:\PWWork\artlab\PWArt\Config\DefaultEngine.ini` already sets Lumen GI (1), Lumen reflections (1), `r.GenerateMeshDistanceFields=True`, `r.Shadow.Virtual.Enable=1`, `r.RayTracing=False`, `r.AntiAliasingMethod=4`, `ExtendDefaultLuminanceRange=True`, `r.AllowStaticLighting=False`, DX12 and SM6. Reuse these so that lab renders match the game.

`D:\PWWork\artlab\py\make_facade_scene.py:53-65` has the matching light values: sun 75,000 lux at pitch -34, 5200 K, source angle 0.8; volumetric clouds; volumetric fog at density 0.012; manual exposure, bias -13.2, physical camera exposure off; bloom 0.35; vignette 0.25.

### 2.3 Proposed new file: `Config/Windows/WindowsEngine.ini` **[P]**

This layer loads over `DefaultEngine.ini` for Windows, in the editor, the Win64 cook and the packaged game **[E]**. It is a new tracked file, so the "never commit" rule on the two Default files is respected.

```ini
[/Script/Engine.RendererSettings]
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.GenerateMeshDistanceFields=True
r.Shadow.Virtual.Enable=1
r.Nanite.ProjectEnabled=True
r.AntiAliasingMethod=4
r.AllowStaticLighting=False
r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange=True
r.SkinCache.CompileShaders=True
r.RayTracing=False

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
-D3D12TargetedShaderFormats=PCD3D_SM5
+D3D12TargetedShaderFormats=PCD3D_SM6
```

Proof that it loaded: the packaged log must show D3D12 and SM6, and the console must report `r.DynamicGlobalIlluminationMethod` = 1. Add this as an acceptance assertion, because a silently ignored ini would still PASS today.

### 2.4 Which setting works where **[E]**

| Setting | Project/platform ini | Runtime CVar | Post-process volume |
|---|---|---|---|
| `r.GenerateMeshDistanceFields` | **only here** (needs restart, rebuilds mesh data) | no | no |
| Shader format SM6, DX12 | **only here** (cook time) | no | no |
| `r.Nanite.ProjectEnabled`, `r.AllowStaticLighting`, `r.SkinCache.CompileShaders`, `r.RayTracing` | **only here** (read-only) | no | no |
| Nanite on or off per mesh | asset property, set at import | `r.Nanite 0` for comparison | no |
| Lumen GI and reflections on/off | yes | yes | **yes** (`DynamicGlobalIlluminationMethod`, `ReflectionMethod`) |
| Lumen quality, view distance, final gather | scalability ini | yes | yes |
| Virtual shadow maps | yes, preferred | possible, keep for comparison | no |
| TSR and screen percentage | yes | yes (`r.ScreenPercentage`) | no |
| Exposure, bloom, colour, vignette | defaults only | partly | **yes, the right place** |
| Texture pool (`r.Streaming.PoolSize`) | yes | yes | no |

A volume can turn Lumen on, but **without distance fields in the ini, software Lumen has little to trace**. The ini file is required; CVars alone are not enough.

### 2.5 Starting point for 1080p60 on 8 GB **[P, unmeasured]**

- Software Lumen first (`r.RayTracing=False`). Hardware ray tracing costs memory for acceleration structures. Test it later as a high option.
- `sg.GlobalIlluminationQuality=2` and `sg.ReflectionQuality=2`. Epic level (3) aims at 30 fps on consoles; High (2) aims at 60 **[E]**.
- TSR at 67% screen percentage, which renders 720p internally.
- `r.Streaming.PoolSize` around 2500-3000 MB, which leaves room for shadow pages, the Nanite pool and Lumen.
- Put these in `Config/Windows/WindowsScalability.ini` or a device profile, not in code.
- Shadow-casting point lights are the main risk. Every room light casts shadows and each one is six shadow views. Limit by distance or room.

Block-specific hazards:
- The world is one engine cube, scaled per instance, in one ISM per colour (`Priv/PerfectWorldLaneBlocks.cpp:156-245`). Each ISM spans the whole lane, so culling is per instance and distance fields of strongly stretched cubes are poor **[E]**.
- The invisible `PropBlock` and `Barrier` ISMs (`:216-220`) must stay hidden and must not affect Lumen.
- Everything is painted by a `Color` vector parameter on `BasicShapeMaterial`. New materials need the same parameter, or the paint call silently does nothing.

### 2.6 Documents that now contradict the owner's decision

`Docs/SYSTEMS.md:350` ("No Lumen, Nanite, World Partition or MetaHuman"), `Docs/ASSET_PIPELINE.md:77` (no Lumen baseline), `AGENTS.md` (blocks until M9). Update them in the same change, or later agents will undo the work.

---

## 3. Cooking content

### 3.1 Today

| `Config/DefaultGame.ini` line | Rule | Effect |
|---|---|---|
| 7 | stage `UIResources` as UFS | fonts |
| 10 | stage `../Data/Content` loose | JSON at `Project/Data/Content` |
| 12 | stage `../Data/Text` loose | text |
| 15 | always cook `/Engine/BasicShapes` | cube and its material |
| 23 | `GameFeatureData`, editor-only | stops a cook error (exit 25) |

- Two packages come in through constructor `FObjectFinder` calls: `BasicShapes` and `/Engine/EngineMaterials/EmissiveMeshMaterial` (`Priv/PerfectWorldTrafficVehicles.cpp:39`). The second has no cook rule; it is cooked because the class constructor loads it **[E]**.
- `LoadObject` by string is used at `PerfectWorldAwakeningSpawn.cpp:50,56`, `PerfectWorldSchoolCampus.cpp:200,206`, `PerfectWorldNeighbourhoodStreetsSpawn.cpp:56-57`, `PerfectWorldVendorCart.cpp:40`. The cooker cannot see these; line 15 covers them.
- **`Data/Assets` and `Data/Contracts` are not staged.** 45 registry entries exist (all `"status": "block"`) with 14 contract files. The parser is `Source/PerfectWorldCore/Private/AssetRegistry.cpp`. **No Unreal-side resolver exists**: nothing in the game module includes it.

### 3.2 What is needed

`DefaultGame.ini` is safe to commit. Add:

```ini
+DirectoriesToAlwaysCook=(Path="/Game/Art")
; only if a runtime resolver reads the registry:
+DirectoriesToAlwaysStageAsNonUFS=(Path="../Data/Assets")
+DirectoriesToAlwaysStageAsNonUFS=(Path="../Data/Contracts")
```

- Always-cook on a folder also brings in everything it references **[E]**. It is the simplest correct rule for C++ soft paths.
- It cooks **unused** assets too. Keep imports, tests and lab maps outside `/Game/Art` (the plan uses `/Game/_Staging`).
- `PrimaryAssetLabel` needs an editor-made asset and gives chunk control. Not needed until downloads are split.
- Asset Manager rules on `/Game/Art` also work, but changes there risk the exit 25 error that line 23 fixes.
- Any logged `Error` during cook can fail it. Import warnings raised as errors will break packaging.
- Engine plugin content (mannequins, sample packs) must be copied under `/Game/Art` or given its own always-cook line.
- **Fail loudly:** at startup, check each registry path with the asset registry and log an Error for any missing one. Then grep that line in acceptance.

### 3.3 Git and LFS

- `.gitattributes` sends `.uasset .umap .fbx .tga .exr .wav` to LFS. `.glb`, `.blend`, `.psd`, `.ogg` are not covered; `.png` is plain git. LFS tracks 0 files today.
- `.gitignore` covers only `Content/Fab/`. `Content/Generated/`, `Content/_Staging/`, `Art/Incoming/`, `Art/Imported/` are not ignored (`Docs/ASSET_PIPELINE.md` section 11 says to add them).
- **Pipeline trap [P]:** `auto_release.ps1:51` fetches into `D:\Dev\PerfectWorld` from a local path and checks out **before** the push at `:65`. Git LFS objects are not carried by a plain fetch, and the clone's LFS endpoint is GitHub, so checkout may fail or leave pointer files. Run `git lfs fetch` from the local remote, or push LFS objects first. Verify that a `.uasset` in the clone is not a ~130-byte text file before cooking.

---

## 4. Compile, package, scenario pipeline

### 4.1 Stages of `D:\PWWork\auto_release.ps1` (resumable through `logs\auto_<Tag>.stages`)

| Lines | Stage | What it does |
|---|---|---|
| 17-20 | branch | worktree `w-rel-<Tag>` from the integration branch |
| 21-35 | merge | merges each branch; auto-resolves only `CMakeLists.txt` and `manifest.json` |
| 37-49 | rung1 | `rung1.ps1`: configure, build `--parallel 6`, regenerate manifest, `ctest -j 4`; needs "100% tests passed" |
| 50-60 | compile | checkout in the D: clone, **deletes UHT output and makefiles**, then `rung2.ps1` (editor target, `-NoUBA`) |
| 61-68 | push | merges into `integrate/ui-phase1-lane-week` and **pushes to origin** |
| 70-76 | package | `job_package_staged.ps1`: `build`, `cook` (`-iterate`), `stage` (pak + archive to `D:\PWBuilds`), each stamped with the commit |
| 78-85 | scenarios | one harness process per scenario, `--start new --timeout-s 900` |
| 86-89 | zip | `zip_release.py` to `release\PerfectWorld-<Tag>-Win64.zip` |

- Line 84 marks a scenario done **whatever its result**. Read the result files; a finished pipeline is not a pass.
- `run_automation.ps1` (editor automation, 330 tests) is not called by `auto_release.ps1`. It uses `-nullrhi`, so it cannot check rendering.

### 4.2 Timings that are recorded

| Step | Time | Source |
|---|---|---|
| Rung 1 | about 8 min (was 30) | `Docs/STATUS.md:2460` |
| First cook of a fresh checkout | "several minutes" | `Docs/DEVELOPMENT_WORKFLOW.md:101` |
| Rung 2, package stages, zip | **not recorded**; the logs were on the wiped drive | |
| Scenario limit | 900 s in the driver (`PerfectWorldAcceptanceSubsystem.cpp:25`), 900 s in the pipeline, 240 s harness default | |

Expect cooking to grow a lot with real assets (shaders, textures, Nanite, distance fields). Measure it on the first asset batch.

### 4.3 Known failure modes

| Failure | Guard today |
|---|---|
| Power-off every 12-60 min, sometimes hours | stage files; iterative cook; `.done` files |
| Truncated or zero-tailed exe treated as up to date | `Test-ExeWhole` (`job_package_staged.ps1:20-30`), exit 99 |
| 0-byte editor DLL makes the cook quit in about 14 s with no log | none; delete the DLL and relink |
| Checkout cut mid-way, package built from old content | `auto_release.ps1:52` restores tracked files |
| Reflection code generation skipped, stale makefiles | `auto_release.ps1:53-55` |
| Clock jumps by hours, incremental builds skip changes | fresh build directories |
| `try`/`catch`/`throw` compiles in the editor, fails in the game target (C4530) | none automatic; grep first |
| Editor-only or modular-only APIs (`FModuleManager::GetModuleFilename`) | same |
| Crash at exit (0xC0000005) from static objects touching engine services | none; harness reports non-zero exit |
| Derived-data cache refuses to write when C: is low (exit 25) | junctions to `D:\UnrealDDC`; recreate targets after a wipe |

**Machine state now:** C: has **2.6 GB free of 80 GB**. D: has 413 GB free of 420 GB. Put the derived-data cache, temp files, imports and builds on D:. Past failures below about 2 GB free on C: were out-of-heap (C1060) and linker errors (LNK1108, LNK1102).

**Editor-only code:** both modules are Runtime (`PerfectWorld.uproject`). There is no editor module. `Build.cs` depends on Core, CoreUObject, Engine, PerfectWorldCore, InputCore, Slate, SlateCore, EnhancedInput. Runtime code must not include import or mesh-build APIs. Skeletal animation needs no extra module; Niagara, if used for combat effects, needs `Niagara` in `Build.cs` and the plugin enabled.

**Release size [P]:** GitHub limits a release file to 2 GB. The zip is one file. Realistic art may cross that, so plan to split it.

---

## 5. Acceptance harness and screenshots

### 5.1 Launch (`Scripts/run_lane_acceptance.py`)

- Flags (`:32-33`): `-RenderOffScreen -unattended -nosplash -nosound -windowed -ResX=1280 -ResY=720 -log`, plus `-UserDir`, `-PWAcceptance`, `-PWAcceptanceOut`, `-PWAcceptanceCommit`, `-PWAcceptanceStart`, `-PWAcceptanceSlot=0` (`:406-409`).
- Runs the inner `PerfectWorld/Binaries/Win64/PerfectWorld.exe`, one at a time, under a lock file. Owner saves are backed up and verified.
- In-game driver: `UPWAcceptanceSubsystem`. Scenario table: `BuildScenario`, `Priv/PerfectWorldAcceptanceLaneScenario.cpp:445-512`, 50 names. Not present in Shipping builds.
- `MakeWorldReadyStep` (`:116-153`) allows **90 s** and requires `APerfectWorldBlockTestGameMode`, at least one seat and one door, and the title menu. Renaming the game mode or slow asset loading fails **every** scenario.

### 5.2 What a screenshot must satisfy (`png_check`, `:71-148`)

PNG, 8-bit RGB or RGBA, not interlaced, larger than 1 KB, at most 16,777,216 pixels, valid checksums, and **at least two different pixel colours**. At least one shot per scenario; `shot_` steps must produce a file.

It does **not** compare images, check brightness or detect missing assets. A black room with a white HUD passes. `TickShot` (`PerfectWorldAcceptanceSubsystem.cpp:376-396`) waits up to 15 s for the file.

`MakeShotStep` (`:220-240`) waits only **0.3 s** before the shot. That is too short for Lumen, TSR, texture streaming and exposure. Add a settle time **[P]** and force full texture streaming before a shot. There are 121 `MakeShotStep(` uses, so change the shared function, not the callers. A 3 s settle adds about 6 minutes across a full run.

### 5.3 Cost notes

- The harness hashes every exe, DLL, pak, utoc and ucas once at the start and **twice per launch** (`:284-288, 393, 404, 433`). A multi-GB package makes this slow on the throttled D: drive.
- PNG decoding is a pure-Python loop per byte. Moving to 1080p multiplies it by 2.25.

### 5.4 Cheap comparison shots

**A. Packaged game, new scenario `look_book` [P].** Recommended for before/after evidence.
1. New file `Priv/PerfectWorldAcceptanceLookBook.cpp` with a table of `{name, position, yaw, pitch, minute}`.
2. Steps: `MakeWorldReadyStep`, `MakeEnterWorldStep`, then for each row: jump the clock (`Stationery::JumpClockStep`), `Pawn->TeleportTo`, `SetControlRotation`, settle, `MakeShotStep`.
3. Add one row to `R88Scenarios`.

Teleport plus control rotation is already used in `PerfectWorldAcceptanceAmbient.cpp:103-110`. Names must be unique, 1-64 characters, letters, digits and underscore. Run the same scenario on the last block build and on each new build, with the same table.

**B. Editor, no package.** `D:\PWWork\artlab\shoot.ps1` with a JSON list of views (`shots_facade.json`): offscreen editor, settle 140 ticks, 500 extra for the first view, 1600x900, 25 min limit. It opens a **saved map**, and the game world is built in code at `StartPlay`, so it suits asset and kit review, not the real lane.

Suggested views (`GroundZ` = -200):

| View | Position | Look | Source |
|---|---|---|---|
| Title street | (-500, -190, -40) | yaw 12, pitch 2, FOV 56 | `PerfectWorldTitleView.cpp:19-24` |
| Lane from the east, facing west | (2200, -150) | yaw 180 | `PerfectWorldAcceptanceAmbient.cpp:107-108` |
| Opening home entry | from `HomeWorldPoint`, frame origin (-300, -400) | towards the living door | `PerfectWorldBlockTestGameMode.cpp:154-155` |
| Also | tea shop, school gate, classroom, dungeon floor, city entry | | reuse the anchors in existing scenarios |

**C. Performance [P].** `ambient_frame_sample` (`PerfectWorldAcceptanceAmbient.cpp:226-245`) averages 120 frames but caps each at 250 ms, asserts nothing and ends with a "stat unit" overlay in the shot. Offscreen runs also differ from a real window. Add a CSV-profiler step at fixed views and assert frame time and GPU memory.

---

## 6. Budgets, audits and tests that realistic meshes could break

### 6.1 Written budgets (nothing enforces them)

| Item | `ASSET_PIPELINE.md` section 4, final art | `SYSTEMS.md:328-346`, blocks |
|---|---|---|
| GPU frame | 14 ms | 13 ms |
| Game thread | 12 ms | 6 ms |
| Draw calls | 2,500 | 2,000 |
| Triangles | 4 M | 2 M |
| Textures | 2.0 GB | 512 MB |
| Process memory | 8 GB | 4 GB |
| Shadow lights | sun + 4 local | 8 per interior |
| Interior load | 1.5 s, 250 MB | 200 ms |

They conflict; pick one set. The triangle limit does not fit Nanite, so replace it with GPU time and memory. The final-art table also assumed a 6 GB GPU.

### 6.2 Tests tied to blocks

| Check | File | Breaks when |
|---|---|---|
| At least 12 static mesh parts per vehicle; part size = relative scale x 50 | `Priv/PerfectWorldTrafficTests.cpp:67-76` | a vehicle becomes one mesh, or a mesh that is not a 100 cm cube |
| Vehicle body size, collision, cannot carry a character | same, `:62-66` | collision comes from the new mesh |
| Campus: more than 1000 instances, more than 10 components, instances = built boxes | `Priv/PerfectWorldSchoolCampusTests.cpp:283-295` | campus is drawn with other meshes |
| Campus: at least 4 indoor lights; lights spawned = lights planned | same, `:232, 309` | lights are merged or replaced |
| Campus walking route, from mesh bounds of every pawn-blocking component | `Priv/PerfectWorldSchoolCampusWalkTests.cpp:71-105` | a new mesh blocks the pawn; bounds are larger than the shape |
| Room light count 5-8 (home), 5-9 (care) | `PerfectWorldHomeLayoutTests.cpp:355`, `PerfectWorldCareInteriorTests.cpp:467` | lights added for realism |
| Tea shop: at least 5 room lights, at most 1 bulb | `PerfectWorldTeaShopTests.cpp:374, 382` | same |
| NPC body has more than 15 blocks | `PerfectWorldNpcLooksTests.cpp:164` | looks no longer come from blocks |
| Bengali school sign has at least 20 block runs | `PerfectWorldSchoolCampusTests.cpp:140` | sign becomes a texture |
| Crowd far figures use cube ISMs | `PerfectWorldCrowdTests.cpp:120-122` | ISM replaced |
| Title view framing of the tea shop | `PerfectWorldTitleViewTests.cpp` | camera or shopfront moves |
| Colour table rows = `ELaneColour` count (compile time) | `PerfectWorldLaneBlocks.cpp:91` | enum edited alone |

### 6.3 Packaged scenarios most at risk

- `crowd_round7`: at most 36 anonymous actors, 48 with named people, 80 far figures (`PerfectWorldAcceptanceCrowdR7.cpp:64`; limits in `AmbientCrowd.h:39`). Near the school this means up to 48 skinned characters.
- `scale_round4`: headroom, doors, seats and stairs by pawn traces, floors within 1.5 cm.
- `streets_round7`: surface heights by a **Visibility** trace. New visual meshes that block Visibility can change the result.
- `traffic_round7`: at most 12 vehicles, clear crossings.
- All `MakeInteractStep` and `TickWalk` steps: a pawn stuck for 3 s fails.

### 6.4 Asset registry tests (Rung 1)

`PerfectWorldAssetData` runs `pwcontent assets Data` (`CMakeLists.txt:343`). An entry with `"status": "real"` must have a non-null `mesh` and `provenance`; a `"block"` entry must have both null (`AssetRegistry.cpp:137-155`). It checks strings only. It does not check that the `.uasset` exists.

### 6.5 The rule that keeps most of this green

**Visual components get `NoCollision`. The existing block boxes stay as hidden collision.** This matches `ASSET_PIPELINE.md` section 5 ("visual components have collision disabled"). `FLaneBlocks::Commit` sets collision per colour in the same component it draws, so it needs a "collision only" mode that hides the ISM and keeps its responses.

---

## 7. Where the asset bake belongs

**Recommended [P]: import and bake once on a workstation, commit the resulting `.uasset` files, and let the release pipeline only verify and cook.** Baking inside each release adds a long, interruptible step on a machine that loses power often.

| Step | Where | Notes |
|---|---|---|
| Author meshes and textures | `D:\PWWork\worktrees\w-real\Tools\Art` (`blender`, `textures`, `unreal`, `surfaces.json`) | outputs in `D:\PWWork\artlab\fbx`, `tex` |
| Import and build materials | `artlab\run_ue_py.ps1` (`-run=pythonscript`, null RHI; `-Render` when needed) | needs `PythonScriptPlugin`, enabled in the lab project but **not** in `PerfectWorld.uproject` |
| Move into the game project | new script | lab assets live at `/Game/PW/...`; asset references store the full path, so use the same path in both projects or migrate through the editor. Never copy files to a different path |
| Verify | new stage before `cook` | each registry path exists, is not an LFS pointer, bounds fit, Nanite flag as intended |
| Cook | existing `cook` stage | `-iterate` keeps progress after a power-off |

If a bake must run in the pipeline: put a `bake` entry between `build` and `cook` in the `$plan` array of `job_package_staged.ps1:14-18`. That array only calls UAT, so it needs a branch for a different command. Make it resumable per asset, with a content hash per output, and write to a temporary name first.

The documents specify C++ commandlets (`PWBakeBlocks`, `PWImportArt`) in a new editor module. Neither exists. The lab's Python route exists. Choose one. If a C++ editor module is added, do not name it `PerfectWorldEditor`: the editor **target** already has that name.

---

## 8. Suggested order

1. Reinstall the engine. Capture `look_book` shots and frame times from the current block build as the baseline.
2. Add `Config/Windows/WindowsEngine.ini`. Prove it in a **packaged** build log. Run all scenarios with blocks still in place, to separate renderer problems from art problems.
3. Move lighting into its own class with fixed exposure, physical sun and clock-driven sun. Use authored colour temperatures.
4. Add the cook rule, one real asset loaded by soft path, and the missing-asset check. Prove it in a package.
5. Test the LFS path through the D: clone.
6. Add the collision-only mode, then replace visuals area by area, with a performance step per area.

## 9. Not established

- Any measured frame time, GPU time, memory use, cook time or package size.
- Whether 5.8.3 still uses each CVar name and default marked **[E]**.
- Whether the art lab scene ever rendered successfully. Its logs cover only textures and mesh openings, and no `ue_facade_*.png` exists in `sheets`, so its light values are unproven here.
- Whether offscreen timing on this virtual machine represents the owner's display.
