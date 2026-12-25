# Realistic assets that ship with Unreal Engine 5.8, and their licence limits

**Evidence.** Everything about engine files comes from the interrupted reader's log of the install that existed this morning: UE **5.8.3**, CL 58210709. That install is gone, so **nothing here can be re-checked until UE is re-downloaded**. Paths are relative to `UE_5.8/`. "Inferred" marks conclusions that nobody ran. Project line numbers are from the live repository.

**Not run by anyone:** no asset was opened in an editor, no MetaHuman was generated, no FBX was imported.

## 0. The short version

1. The engine ships **one good human rig with usable melee and firearm animation** (Manny/Quinn). They look like robots/mannequins, not people.
2. It ships **no realistic finished human, no melee weapon and no Kolkata-suitable environment kit**. It does ship good trees, water, sky, a car or two and some concrete textures.
3. A melee fight can start now: 3-hit combo, charged attack, dash, 8 hit reactions, 6 deaths. **Absent: block, parry, dodge roll, knockdown, get-up, any weapon swing.**
4. MetaHuman cannot be assembled offline. It needs the optional Core Data **and** an Epic sign-in, which only the owner can do.
5. **Decision conflict:** `Docs/GAME_PLAN.md:304` (2026-09-20) still says "stylised final art, **not** MetaHuman". The owner's new realism decision must be logged as superseding it before MetaHuman work starts.

## 1. Assets worth using

Each template pack's `FeaturePack/manifest.json` has a `DestinationFilesFolder`; that is the mount folder below. Copy the pack's `Content/*` **into that exact folder** or the internal `/Game/...` references break.

### 1.1 Characters and animation

| Source | Destination | What | Size / quality | Reference |
|---|---|---|---|---|
| `Templates/TemplateResources/High/Characters/Content/Mannequins` | `Content/Characters/Mannequins` | Full rig, meshes, materials, animations | see below | `/Game/Characters/Mannequins/...` |
| `.../Meshes/SKM_Manny_Simple` | same | Male-proportioned body | 92,178 tris, 3 LODs, 89 bones, 0 morphs, 15.8 MB, 180.5 cm tall | `/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple` |
| `.../Meshes/SKM_Quinn_Simple` | same | Female-proportioned body | 87,280 tris, 3 LODs, 89 bones, 16.3 MB, 180.1 cm | `.../SKM_Quinn_Simple` |
| `.../Meshes/SK_Mannequin` | same | Shared skeleton | 0.2 MB; sockets `HandGrip_R`, `HandGrip_L`, `foot_r_Socket`, `foot_l_Socket`, `weapon_r_muzzle` | `.../SK_Mannequin` |
| `.../Rigs/PA_Mannequin` | same | Physics asset (ragdoll) | 0.3 MB | `.../Rigs/PA_Mannequin` |
| `.../Rigs/CR_Mannequin_Body`, `_FootIK`, `_Procedural` | same | Control Rigs: authoring, foot IK, procedural | 17.1 / 0.5 / 2.6 MB | FootIK is used by `ABP_Unarmed` |
| `.../Anims/Unarmed/ABP_Unarmed` | same | Locomotion AnimBlueprint (idle/walk/jog/jump/foot IK) | plain `AnimInstance` parent, **no project C++ dependency** | `...ABP_Unarmed.ABP_Unarmed_C` |
| `.../Anims/Unarmed/BS_Idle_Walk_Run` | same | 2D blend space: Direction -180..180, Speed 0..600 | idle at 0, walk at **300**, jog at **600** cm/s | `.../BS_Idle_Walk_Run` |
| `.../Materials`, `.../Textures` | same | `M_Mannequin` + 4 instances | mostly 1K; `T_Manny_02_BN` is a 21 MB 4K file capped at 1024 | via meshes |

The whole Mannequins folder is self-contained apart from `/Engine/...`, `/ACLPlugin/...` and `/ControlRig/...`; the ACL and Control Rig plugins must be on (both normally default; confirm after re-install). Some locomotion clips carry notifies named `LyraContextEffects`: those classes do not exist in our project, so expect load warnings (inferred).

`High/Mannequin/Content` -> `Content/Mannequin` is the older UE4 mannequin on a **different skeleton**. Do not use it.

### 1.2 Combat, weapons, effects

| Source | Destination | Useful items | Notes |
|---|---|---|---|
| `Templates/TemplateResources/Standard/Variant_Combat/Content` | `Content/Variant_Combat` | `Anims/AM_ComboAttack`, `AM_ChargedAttack`, `ABP_Manny_Combat`; `VFX/NS_Damage` (Niagara hit burst, 144 KB, no outside asset references); `BP_CameraShake_Hit_Enemy/_Player` | Blueprint version. Notifies are Blueprint classes, so it needs no template C++ module |
| `Templates/TP_ThirdPerson/Content/Variant_Combat` | `Content/Variant_Combat` | Same names; `ST_CombatEnemy` StateTree, `EnvQuery_Evade/_Fallback/_Flank` | **Its montages and Blueprints reference `/Script/TP_ThirdPerson.*` classes**, which we do not have. Do not copy this one; use it as a design reference |
| `.../Standard/Weapons/Content` | `Content/Weapons` | `Pistol/Meshes/SM_Pistol` (5,590 tris Nanite, 6x26x19 cm), `Rifle/Meshes/SM_Rifle` (16,033, 79 cm), grenade launcher; skeletal versions too | Only firearms. **No sword, stick, knife or shield anywhere in the engine content the reader listed** |
| `.../Standard/Variant_Shooter/Content` | `Content/Variant_Shooter` | `ABP_TP_Pistol`, `ABP_TP_Rifle`, `ABP_FP_*` | Reference for aim offsets and first-person arms |

### 1.3 Environment

| Source | Destination / reference | What | Verdict |
|---|---|---|---|
| `Engine/Content/EngineSky` | `/Engine/EngineSky/...` (no copy) | `VolumetricClouds/m_SimpleVolumetricCloud_Inst`, `BP_Sky_Sphere`, cloud and star textures | **Use** with SkyAtmosphere + SkyLight + VolumetricCloud. Best realism gain for no asset cost |
| `Engine/Content/EngineLightProfiles` | `/Engine/EngineLightProfiles/...` | 6 IES profiles | Street lamps, interiors |
| `Engine/Plugins/Experimental/ProceduralVegetationEditor/Content/SampleAssets/StarterContent` | plugin `/ProceduralVegetationEditor/SampleAssets/StarterContent/...` | `DeciduousTree_01/PVE_Deciduous_Tree_01` (skeletal, 3,053 fallback tris, **5.9 M Nanite**, 1,564 bones); conifer (**53 M Nanite**); shrub (4.5 M); `Plant_01/PVE_Plant_01` (17,399); `Presets/PVE_Preset_Tropical_01` (grower preset only, not a tree) | High quality. Experimental plugin, off by default, depends on DynamicWind + PCG. Avoid the conifer (wrong climate, huge). The hazel/beech/aspen/maple entries are JSON growth data, not meshes |
| `Engine/Plugins/Experimental/Water/Content` | `/Water/...` | `Materials/WaterSurface/Water_Material_River`, `_Lake`, `_Ocean`; foam, normal, caustic textures | Realistic. For the Hooghly and ponds. Experimental, off by default, pulls in Landmass. A single-layer-water material on a plane is a lower-risk first step |
| `Templates/TemplateResources/Standard/ArchVis/Content` | `Content/ArchVis`; `/Game/ArchVis/SampleScene/...` | Modern glass house: ~90 meshes (12-524 tris), glass and metal materials; `Tree/HillTree_02` (49,495 tris, 11.8 m, 4K atlas) | Tree and glass/metal materials are usable. The house is a modernist villa in fixed pieces, not a modular kit; doors `Door_01_L/R` are 88x210 cm |
| `Templates/TemplateResources/Standard/Building/Content` | `Content/Building` | `SM_StreetLight` (396 tris, 4.2 m), `SM_SplineRoadMesh`; textures `T_PolishedConcrete01_BC` (27.6 MB), `T_FineConcrete01_N` (15.2 MB) | Non-photoreal showcase. Take the **concrete textures**, skip the geometry |
| `Templates/TemplateResources/Standard/Vehicles/Content` | `Content/Vehicles` | `SportsCar/SM_SportsCar` (55,790 Nanite, 4.78 m) + `_Glass` + `_Wheel`; `OffroadCar/SKM_Offroad` (52,620) | Good meshes, wrong cars for Kolkata. One private car at most; no bus, auto, taxi, tram or rickshaw exists |
| `Templates/TemplateResources/Standard/ConceptCar/Content` | `Content/ConceptCar` | `SM_AutomotiveTP_Car` 124,818 tris, no LODs, no Nanite | Skip |
| `Engine/Content/MapTemplates`, `BasicShapes`, `TemplateResources`; `High/LevelPrototyping` | `/Engine/...`, `Content/LevelPrototyping` | Grey-box shapes | Not realism. `SM_Door` and `SM_ChamferCube` are only stand-ins |

**Absent:** Starter Content as a usable pack (`Engine/Content/StarterContent` holds only a `Textures` folder), Megascans, furniture, shop signs, Indian buildings, clothing, hair on a finished head, crowds. These must be generated in-house, modelled, or acquired by the owner.

## 2. Licence: what may be committed

`gh repo view` confirms `debdutta777/Perfect-World` is **PUBLIC** (`Docs/ASSET_PIPELINE.md` §11 wrongly says private). `.gitattributes` sends `*.uasset` to LFS, and that document works from a 1 GB quota.

### What the sources say

| Category | Definition | Source-form sharing | In a packaged game |
|---|---|---|---|
| **Examples** = `Samples/` and `Templates/` in the install directory | mannequins, combat variant, weapons, ArchVis, vehicles | EULA permits distributing Examples, modified or not, in source or object form **to any third party** | Yes |
| **Starter Content** = everything else installed with the engine (this covers `Engine/Content` and plugin content) | sky, water, vegetation plugin, MetaHuman plugin content | **Not permitted**: only in object code and as an inseparable part of a Product | Yes |
| **Engine Code** | the engine's C++ | Not publicly; short snippets (up to 30 lines) for discussion only | Object code only |
| **Epic content from Fab / Launcher** (Epic Content License Agreement) | Game Animation Sample, Paragon, Megascans, downloaded MetaHumans | **Not permitted** except to employees, affiliates and contractors on the project | Yes, in object code as an inseparable part. Items marked UE-Only are tied to Unreal products |

Sources: the EULA PDF read in full in the log (`cdn2.unrealengine.com/unreal-engine-end-user-license-agreement-d2812e10c642.pdf`, created March 2022; "Licensed Technology" §1, Products §3, "Sharing Examples" §4b). Search results quote the same Examples clause from the current `unrealengine.com/eula/unreal`, there under §5. Epic Content License Agreement: `unrealengine.com/eula/content`, via search quotations.

### Confidence and caveats

- **The brief assumed template content must not be committed. The EULA text found does not support that as a legal prohibition**; it says the opposite for the Templates folder. Forum answers contradict each other, and several say not to share the mannequin.
- The live EULA page returned HTTP 403 to the reader, so the current wording was seen only through search quotations. The 5.9 EULA (effective 2026-12-10) changes things for 5.9 onward; 5.8 stays under the terms already accepted.
- Not legal advice. The owner can settle it by opening `unrealengine.com/eula/unreal` in a browser and reading "Examples".

### Recommended policy (safe under either reading)

1. **Commit no Epic binary**, templates included. This also protects the LFS quota (Mannequins meshes, rigs and textures alone are roughly 90 MB before animations).
2. Ignore `Content/Characters/Mannequins/`, `Content/Variant_Combat/`, `Content/Weapons/`, `Content/ArchVis/`, `Content/Building/`, `Content/Vehicles/`, `Content/MetaHumans/`. None of these is in `.gitignore` today (only `Content/Fab/` is).
3. Commit instead a small **copy script** that pulls these folders from the local engine install, with a file and hash list, and record provenance in `Docs/ART_PROVENANCE.md`.
4. **Fallback is mandatory:** a fresh clone or CI has no such assets. Load softly and keep the block body when a mesh is missing.
5. Do not paste Epic's template C++ in bulk even though Examples are shareable; write our own (§4).
6. Standard royalty terms: 5% only above USD 1 million lifetime gross per product.

## 3. Animations on SK_Mannequin

All clips are 30 fps under `/Game/Characters/Mannequins/Anims/`. RM = root motion enabled.

### 3.1 Combat clips

| Clip | Length s | RM | Notes |
|---|---|---|---|
| `Unarmed/Attack/MM_Attack_01` | 1.000 | yes | right hand strike; Epic's hit frame **0.467**, combo window 0.533 |
| `Unarmed/Attack/MM_Attack_02` | 1.000 | yes | left hand; hit **0.467**, combo 0.567 |
| `Unarmed/Attack/MM_Attack_03` | 1.667 | yes | right foot kick; hit **0.400** |
| `Unarmed/Attack/MM_ChargedAttack` | 1.833 | yes | wind-up 0-0.333, loop 0.333-0.800, strike from 0.800, hit **1.161** (right hand) |
| `Unarmed/Jump/MM_Dash` | 0.967 | yes | only evasive move present |
| `Rifle/HitReact/MM_HitReact_Front_Lgt_01/02/03/04` | 0.700 / 0.800 / 1.000 / 1.233 | no | **local-space additive**: layer over any pose |
| `Rifle/HitReact/MM_HitReact_Front_Med_01/02` | 0.767 / 0.800 | no | additive |
| `Rifle/HitReact/MM_HitReact_Front_Hvy_01` | 0.800 | no | additive |
| `Rifle/HitReact/MM_HitReact_Back_Med_01` | 0.867 | no | additive; no left or right reaction |
| `Death/MM_Death_Front_01/02/03` | 1.100 / 1.133 / 0.933 | no | |
| `Death/MM_Death_Back_01` | 1.100 | no | |
| `Death/MM_Death_Left_01`, `_Right_01` | 0.967 / 1.100 | no | |

### 3.2 Movement clips

| Set | Clips and lengths s |
|---|---|
| Idle | `Unarmed/MM_Idle` 7.567 |
| Unarmed walk (8 directions) | Fwd, Fwd_Left, Fwd_Right 1.500; Left, Right 1.533; Bwd, Bwd_Left, Bwd_Right 2.133 |
| Unarmed jog (8) | Fwd x3 1.767; Bwd x3 1.500; Left 1.533; Right 1.733 |
| Jump | `MM_Jump` 0.867, `MM_Fall_Loop` 3.000, `MM_Land` 0.867, `MM_WallJump` 0.467 |

Names are `MF_Unarmed_Walk_*` and `MF_Unarmed_Jog_*`, root motion on, with L/R sync markers. **There is no sprint, crouch, sit, climb, swim, talk or interact clip.**

### 3.3 Firearm clips

| Set | Clips and lengths s |
|---|---|
| Pistol | `MF_Pistol_Idle_ADS` 9.033, `MM_Pistol_Fire` 0.667 (mesh-space additive), `_DryFire` 0.800, `_Equip` 1.400, `_Reload` 2.000, `MM_Pistol_Fire_Montage` 0.667, `Aim/AO_Pistol` |
| Pistol walk | Fwd x3 1.433, Bwd x3 1.767, Left 1.800, Right 1.867 |
| Pistol jog | Fwd 1.067, diagonals 1.000, Bwd 1.033, its diagonals 0.967, Left 1.033, Right 1.000 |
| Pistol jump | Start 0.200, Fall_Loop 2.000, RecoveryAdditive 0.700 |
| Rifle | `MF_Rifle_Idle_ADS` 8.000, `MM_Rifle_Fire` 0.533 (mesh-space additive), `_DryFire` 0.800, `_Equip` 1.667, `_Reload` 2.200, `AIM/AO_Rifle` |
| Rifle walk | Fwd x3 1.533, Bwd 1.200, its diagonals 1.133, Left 1.233, Right 1.500 |
| Rifle jog | Fwd x3 1.533, Bwd x3 1.800, Left 0.467, Right 1.067 |
| Rifle jump | Start 0.233, Start_Loop 2.000, Apex 0.667, Fall_Loop 3.000, Fall_Land 0.400, RecoveryAdditive 0.933 |

### 3.4 Fitting them to this project

| Project value | Animation value | Action |
|---|---|---|
| `PWPlayer::WalkSpeed` 140, `RunSpeed` 400 (`PerfectWorldPlayerCharacter.h:33-34`) | walk authored at 300, jog at 600 | Do not feed 140 raw: it blends about half idle, half walk, and feet slide. Drive by distance (stride-matched play rate) or make our own blend space |
| Body 165 cm (`CapsuleHalfHeight` 82.5, `:31`) | mesh 180.5 cm | uniform mesh scale about 0.914; root motion distance scales with it |
| Capsule radius 34 | Epic uses 35 x 90 | fine |
| Mesh offset | Epic: Z -90, yaw -90 | ours: Z -82.5, yaw -90 |
| NPC height `PWNpc::StandingHeightCm` (`PerfectWorldNpcCharacter.h:64`) | one rig height | scale per person; children need their own proportions, not a scaled adult |

### 3.5 What a melee fight still lacks, and how to fill it

| Gap | First version, code only | Better version |
|---|---|---|
| **Block** | Hold a guard pose: two-bone IK (or a small Control Rig) puts both hands in front of the face, layered from `spine_03` up over locomotion. On impact, play `Front_Lgt` additive at low weight plus a short push back | Blender: 1-frame guard pose plus 0.3 s impact |
| **Parry** | Same guard with a fast 0.1 s blend-in and a forearm sweep curve; attacker plays `Front_Hvy_01` as stagger | Blender 0.4-0.6 s clip |
| **Dodge** | `MM_Dash`, direction set by turning first, played faster, cut early; or short capsule-swept displacement with `Jog_Left/Right/Bwd` | Retarget or author 4 directional steps |
| **Dodge roll** | Do not fake it. A procedural pelvis spin looks wrong in realistic art. Use the step dodge | Author in Blender or retarget |
| **Knockdown** | Play a matching `MM_Death_*` clip, stop at the ground pose without dying; or ragdoll via `PA_Mannequin` | Authored fall |
| **Get up** | Snapshot the ragdoll/ground pose and blend about 0.6 s to `MM_Idle`; a reversed `MM_Death_*` at reduced rate is a stopgap that reads as reversed | **Highest priority clip to author**: front and back |
| **Weapon swings** | Socket the weapon at `HandGrip_R` and reuse `MM_Attack_01` and `MM_ChargedAttack` with adjusted timing; adequate for a stick, poor for a sword | Quaternius sword clips (below) or Blender |
| **Side hit reactions** | Additive spine and head rotation by hit direction; physics blend of 0.3-0.5 above the pelvis | - |
| **Two-person grabs** | leave out | paired authoring |

**Routes for new clips.** (a) Blender: export `SK_Mannequin` as FBX once from the editor, animate, import onto the same skeleton; keep bone names, scale and rest pose. Our own clips may be committed, but an FBX that contains Epic's mesh should not be. (b) IK Retargeter from another rig; retarget results must be baked in the editor. (c) CC0 packs: **Quaternius Universal Animation Library** (45 free clips) and **Library 2** (about 42 free clips, including `SWORD_REGULAR_A` and its combo and recovery versions, `SWORD_DASH`, `IDLE_SHIELD`, `IDLE_SHIELD_BREAK`, `KNOCKBACK`, `MELEE_HOOK`, `SLIDE`, `LAYFACEUP`); CC0, so committable; Unreal files are GLB. Their pages name no block, roll or get-up. (d) Epic's **Game Animation Sample** (500+ clips, updated for 5.8): owner must fetch it from Fab; dodge/roll content was not confirmed; not committable. (e) **Mixamo**: broad melee coverage, free in games, raw files may not be redistributed, owner must sign in with Adobe.

## 4. How Epic's Combat variant works

Source: `Templates/TP_ThirdPerson/Source/TP_ThirdPerson/Variant_Combat/`.

| Piece | Where | Behaviour |
|---|---|---|
| Contracts | `Interfaces/CombatAttacker.h`, `CombatDamageable.h`, `CombatActivatable.h` | Attacker: `DoAttackTrace(FName Bone)`, `CheckCombo()`, `CheckChargedAttack()`. Damageable: `ApplyDamage(...)`, `HandleDeath()`, `ApplyHealing(...)`, `NotifyDanger(...)` |
| Notifies | `Animation/AnimNotify_DoAttackTrace`, `_CheckCombo`, `_CheckChargedAttack` | Each finds the owner's Attacker interface and calls the matching function. The strike bone is a property on the notify |
| Combo | `CombatCharacter.cpp:125-215`, `:312-340` | First press plays the montage. Presses during an attack only store a timestamp. At the `CheckCombo` notify, if the press is under **0.45 s** old, jump to the next of `Melee01/02/03`; otherwise the section plays out |
| Queued attack | `:245-265` | On montage end, a press under **1.0 s** old starts a new attack |
| Charged attack | `:145-180`, `:342-361` | Section `Charge` loops to itself. The notify checks whether the button is still held and jumps to `Charge` or `Attack` |
| Hit test | `:267-310` | **One instantaneous sphere sweep** from the bone, 75 cm forward, radius 75 (enemy 50), Pawn + WorldDynamic. Damage 1; knockback 250 (enemy 150), lift 300 (enemy 350) |
| Reaction | `:401-489` | Impulse, plus physics blend weight 0.5 with the pelvis kept kinematic; cleared in `Landed()`. It **does not use** the `HitReact` clips |
| Death | `:426-442` | Full ragdoll, camera out to 400, respawn at 3 s. It does not use the `Death` clips |
| Telegraph | `:363-399` | On attack start, sweep 300 cm and call `NotifyDanger` on pawns; enemies store place and time |
| Enemy | `AI/CombatEnemy.cpp:45-198` | HP 3. Combo count `RandRange(1, Num-1)`, so it never throws the full string; charge loops 2-5. Delegates tell the AI when an attack ends |
| AI | `AI/CombatAIController.cpp`, `CombatStateTreeUtility.*` | StateTree on possess. Conditions: grounded, in danger (recent and within a facing cone). Tasks: combo, charged, wait for landing, face actor, face location, set speed, get player info. EQS queries for flank, fallback and evade |

**Flaws not to copy.** The sweep can report one actor several times, with no already-hit set, so multi-component targets may take repeated damage. There is no block, stamina, poise, invulnerability, target limit or team check on the player side. HP lives on the actor. Damage timing depends on animation notifies, so a hidden or non-ticking mesh does not hit.

### Pattern for this project

1. **The portable core owns the fight**: move data (startup, active, recovery, reach, cost), stamina, poise, hit resolution, outcome. Today the core has no combat timings at all: the `TutorialDungeon` header is choice-based, and its state has no failure outcome. `Source/PerfectWorldCore/Public/TutorialDungeon.h:100-102` also forbids precision, duration, camera or frame count as scoring input, so real-time fight skill must stay out of tutorial conduct scoring.
2. **Seed the move table** with the measured hit times above (0.467 / 0.467 / 0.400 / 1.161 s) and clip lengths.
3. Presentation plays a slot animation built at run time from the raw sequence (`PlaySlotAnimationAsDynamicMontage`), which avoids shipping montage assets and foreign notify classes. The rules clock fires the active window; the animation only follows.
4. Sweep the strike bone between previous and current positions across the active window, with a per-swing hit set.
5. Keep the input buffer (0.45 s), the danger telegraph and the section-style combo: they are what makes Epic's version feel right.
6. Layer the additive hit reacts plus a short physics blend. Use death clips first, then ragdoll at the end.
7. Drive enemies from the core's decision step, not a StateTree binary, so fights stay testable and repeatable. No Epic `BP_*` or `ST_*` asset is needed.

## 5. MetaHuman

Plugin: `Engine/Plugins/MetaHuman/MetaHumanCharacter` (beta, off by default; main module editor-only). Python entry point: `unreal.MetaHumanCharacterEditorSubsystem`. The install had **no** `Content/Optional` folder, so Core Data was missing.

### 5.1 What needs what

| Step | Core Data | Epic sign-in | Evidence |
|---|---|---|---|
| Create a character asset, open for edit | no | no | `Content/Python/test_create_character.py` |
| Body shape and height constraints, sculpt face, conform to a mesh or DNA | no | no | `get/set_body_constraints`, `commit_body_state`, conform examples (inferred: no cloud call seen) |
| Skin tone and face texture synthesis | **yes** | no | model path `Optional/TextureSynthesis/TS-1.3-F_UE_res-1024_nchr-153`; without it "skin editing will be disabled" |
| Body skin textures, presets (`Optional/Presets/Ada`) | **yes** | no | `MetaHumanCharacterBodyTextureUtils.cpp:45-96` |
| Face auto-rig (`request_auto_rigging`) | no | **yes** (cloud) unless the exact result is in the local cache | `MetaHumanARServiceRequest.cpp:185-219` |
| High-resolution textures (`request_texture_sources`) | no known need | **yes** (cloud), same cache rule | `MetaHumanTextureServiceRequest.cpp:136-216` |
| Assembly (`build_meta_human`) | - | **blocked** until rigged **and** high-res textures present | `CanBuildMetaHuman`, `MetaHumanCharacterEditorSubsystem.cpp:2238-2275` |
| Export DCC, materials | - | same two gates / textures gate | `MetaHumanCharacterExportBlueprintLibrary.cpp:59,65,801` |
| **Export geometry** (head, body, combined mesh) | no | **no gate** | `ExportGeometry`, same file `:428-556` |
| Whole-rig import from a DNA file | no | no; it sets the rigged state | `ImportFromFaceDna`, subsystem `:6597` |

**So offline and headless** you can get a correctly shaped, skinned MetaHuman *body and head geometry* in **clay/topology materials**: a grey sculpture, not a person. `MetaHumanCoreTechLib/Content/ArchetypeDNA/` has `SKM_Face.dna`, `SKM_Body.dna` and `body_head_combined.dna`, so a rig can be marked present with the archetype face. The high-res texture flag was set only by the cloud completion code (`MetaHumanCharacterService.cpp:277,370`), so assembly stays blocked. Clothes and hair were not found as finished assets.

### 5.2 Fitting the mannequin animations

- MetaHuman body: `SKM_Body` 60,816 tris, 342 bones, 4 LODs; face 64,094 tris, **875 bones**, 8 LODs.
- Its skeleton is `metahuman_base_skel`, not `SK_Mannequin`, and neither lists the other as compatible. Bone names are largely shared, but this needs a real retarget: the plugin ships `IK_MH_IKRig` and `RTG_MH_IKRig`. **A mannequin-side IK Rig was not found in the template**, so we make one.
- Cost: one MetaHuman is far heavier than one mannequin. Use for the player and a few named people; use the OPTIMIZED pipeline, MEDIUM or LOW quality.

### 5.3 What the owner would do (Claude cannot do the sign-in)

1. Epic Games Launcher -> Library -> UE 5.8 -> menu beside Launch -> **Options** -> tick **MetaHuman Creator Core Data** -> Apply. Tick it during the re-download to save a second pass. Size was not found; allow several GB on D:.
2. Enable the **MetaHuman Creator** plugin in the project (editor only) and restart.
3. Open the project in the **visible editor**, create a *MetaHuman Character* asset, press **Create Full Rig**, and sign in when the Epic window opens. The login is stored and reused; with no stored login the code falls back to the browser portal.
4. Press **Download Texture Sources**, then assemble as **Optimized**.
5. Afterwards the steps can run unattended through Python with `blocking = True` and `report_progress = False` (see `Content/Python/examples/example_auto_rig.py`, `example_download_textures.py`, `example_assembly.py`; output to `/Game/MetaHumans`). Inferred: works in a commandlet with a stored login; not tested.

**Known risk.** Forum reports against 5.8.x: on 5.8.3 the sign-in overlay ignores clicks and fails with `EOS_InvalidAuth`, no fix given; on 5.8.0/5.8.1 full rig requests time out after 300 s. Treat MetaHuman as an upgrade, never as the critical path. A later 5.8 patch may behave differently (a 5.8.4 exists).

**Backup.** The D: drive is wiped, so assembled MetaHumans must be backed up outside git. They cannot go in the public repository.

**Licence.** With UE 5.6+ the plugin falls under the Unreal EULA; use in a shipped game is allowed, free below USD 1 million revenue. Using MetaHumans to build databases or train AI is restricted. Downloaded characters are UE-Only Content under the Epic Content License. The licence page itself needed a login and was not read directly.

## 6. Realistic people without MetaHuman

| Option | Licence | Commit to public repo | Realism | Fit |
|---|---|---|---|---|
| **MPFB2 / MakeHuman in Blender** | tool GPLv3; **bundled assets and exports CC0** (check each community asset separately) | **Yes** | Medium; good with our own skin and cloth materials | Scriptable; age, sex, build and skin tone vary, so it suits South Asian families, children and elders. Rig must be mapped or retargeted. **Best open route** |
| **Microsoft Rocketbox** | **MIT** (since 12/2020; repository archived) | Yes, with licence text | Dated, "relatively low-poly" | 115 rigged avatars, 417 animations, facial blendshapes, FBX. Good for background crowds. Ethnic range not confirmed |
| **Mannequin with better materials and clothes** | Examples | not by policy (§2) | Low: a robot | Development stand-in only |
| **Paragon, City Sample crowds, other Epic Fab items** | Epic Content License, UE-Only | No | High | Owner downloads from Fab; heroes do not look like Kolkata residents |
| **Mixamo characters** | free in games, no raw redistribution | No | Medium | Adobe sign-in by the owner |
| **Fab / other store purchases** | per listing | No | High | Owner buys; look for South Asian packs |

**Rocketbox and MPFB2 downloads need the owner's approval first**; neither has been fetched or tested here.

## 7. Suggested order

1. On re-install, tick **Templates and Feature Packs** and MetaHuman Core Data.
2. Copy script + `.gitignore` entries + soft loading with block fallback.
3. Mannequin player and NPCs with `ABP_Unarmed`, then speed matching (§3.4).
4. Core combat rules with the measured timings; combo, charged, dash, hit, death.
5. Guard and parry by IK; author get-up and knockdown in Blender.
6. Sky, light, water, trees, concrete.
7. MPFB2 trial for one adult; separately, one MetaHuman trial after the owner signs in. Compare and decide.

## 8. Open questions

- Owner: does realism supersede "not MetaHuman" (`GAME_PLAN.md:304`) and "blocks until M9" (`AGENTS.md`, `ASSET_PIPELINE.md`)?
- Owner: read the current "Examples" clause, if committing template assets is ever wanted.
- After re-install: confirm ACL and Control Rig plugin state, missing Lyra notify warnings, and that the skeleton matches the `skeleton.humanoid@1` plan in `ASSET_PIPELINE.md` §2.1. That plan needs `hand_r_grip`, `hand_r_pinch`, `back_bag` and others, which the shipped skeleton lacks.
- Project seams for the new body: block parts are `BodySpecs[]` at `Source/PerfectWorld/Private/PerfectWorldPlayerCharacter.cpp:38`, built at `:139-142`; the NPC cube body is found at `PerfectWorldNpcCharacter.cpp:51-52`. No source file references a mannequin yet.
- Android target ("eventually"): Nanite trees, 875-bone faces and Lumen do not carry over.
