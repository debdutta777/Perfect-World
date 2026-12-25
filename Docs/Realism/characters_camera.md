# Characters, animation, camera, input, crowds, vehicles

Read from the live working tree of `C:\Users\Administrator\Documents\GitHub\Perfect-World` (branch `integrate/ui-phase1-lane-week`, uncommitted work included).
`GP/` = `Source/PerfectWorld/Private/`, `GH/` = `Source/PerfectWorld/Public/`, `CP/`,`CH/` = `Source/PerfectWorldCore/{Private,Public}/`. File prefix `PerfectWorld` is dropped where obvious (`GP/NpcLooks.cpp` = `GP/PerfectWorldNpcLooks.cpp`).
Nothing was built or run. Items marked **[engine, verify]** come from general UE knowledge, not from this repo; the engine is not installed.

## 0. Five facts that decide the design
1. **No skeletal code exists.** No `USkeletalMesh`, `GetMesh()`, `UAnimInstance`, physics asset or `/Game` character asset. All three character classes are `ACharacter`, so an empty `GetMesh()` is already there (comment at `GP/PlayerCharacter.cpp:99`). `Content/` contains only `UIResources/Fonts`.
2. **The player's appearance is stored but never shown.** Nothing in the game module reads `GetAppearance()` for drawing, and the creation flow has no appearance page or preview. The player body is a fixed 3-colour figure.
3. **Everything gameplay uses is the capsule**: reach, doors, traffic, seats, saves, crowd, spawn clearance. Swap visuals without touching capsules and most of the game does not notice.
4. **There is one pose stream**, `UPWNpcMovementComponent::OnPose(FPWNpcPose)`, for named NPCs and near crowd. It is the natural input to a C++ AnimInstance.
5. **Left mouse cannot be bound today** (`FKbBindingSet::Judge`), and only 5 gamepad buttons are free for 6 wanted combat actions.

## 1. How a figure is built

### 1.1 Player: `APerfectWorldPlayerCharacter`
`BodySpecs[]` `GP/PlayerCharacter.cpp:38-48`: 8 `UStaticMeshComponent` default subobjects with `/Engine/BasicShapes/Cube.Cube`, attached to the capsule. X fwd, Y right, Z above floor; cm.

| Component name | Centre | Size | Tint |
|---|---|---|---|
| BodyLegLeft / Right | 0, -/+9, 40 | 14x14x80 | trousers (54,58,70) |
| BodyTorso | 0,0,110 | 20x40x60 | shirt (70,104,150) |
| BodyArmLeft / Right | 0, -/+25, 108 | 10x10x56 | skin (198,146,104) |
| BodyHead | 0,0,152.5 | 20x20x25 | skin |
| BodyThighLeft / Right | 0, -/+9, 80 | 14x14x14 | trousers; hidden unless sitting (`FirstThighPart=6` :49) |

Total 165 cm. No face, no hair. **Not animated**: no walk, idle or jump motion. The only pose is sitting.

| Function | Line | Role |
|---|---|---|
| `BuildBody` | 137 (called in ctor :134) | creates parts; NoCollision; `SetOwnerNoSee(true)` |
| `PaintBody` | 159 | one MID per part, params `Color` and `BaseColor` |
| `SeatedBlockPart` | 55 | seated centre/size per part index |
| `ApplySeatPose(Blend)` | 302 | lerps parts standing to seated |
| `ApplyCameraMode` | 219 | activates a camera, `SetOwnerNoSee(bFirst)` on each part |

### 1.2 Named NPC: `APWNpcCharacter`
- `SpawnAt` `GP/NpcCharacter.cpp:63`: deferred spawn, capsule sized from height, `BaseEyeHeight = 0.94H - 0.5H`. `BeginPlay` :85 calls `BuildBody` :92, then binds `NpcMovement->OnPose` to `ApplyPose` :134.
- Parts are runtime components named `NpcBodyPart%d`, one MID each. Each has a group `EPWNpcPartGroup {Body, LegLeft, LegRight, ArmLeft, ArmRight}` (`GH/NpcCharacter.h:31`) and a pivot. There are no knees, elbows or neck.
- Block tables: `PWNpcLooks::BuildBlocks` `GP/NpcLooks.cpp:197`; 3 outfit bodies :36, :59, :80; 16 bespoke `ELook`s in `GP/NpcLooksCast.cpp:453-472` (Satyajit in `NpcLooksTailor.cpp`).
- Proportions as fractions of height H: legs 0.48, torso 0.36 centred at 0.66, sleeve 0.20 + forearm 0.14 hanging from the shoulder at 0.84, head 0.152, eyes at 0.925. Legs 14-17 wide at Y +/-9-10; arms at Y +/-26-28.
- `AppendFace` :183: 2 eyes, 2 brows, nose on +X. The outfit body (ParentHousehold) is 16 blocks; bespoke looks must exceed 15.
- Cast table `NlCast` `GP/NpcLooks.cpp:8-34`: 25 ids with heights 154 (Anindita) to 181 (Subrata). Unknown ids use outfit defaults 162 / 168 / 158 (:152).
- Identity data worth keeping for realistic outfits: `FSilhouette {Hair, Garment, Accessory, Build}` per look (`GP/NpcLooks.h:28-63`, table :100-128) plus the palette literals in `NpcLooksCast.cpp`.

### 1.3 Pose and animation
`FPWNpcPose` `GH/NpcMovementComponent.h:66`: `ArmPitch[2]`, `LegPitch[2]` (index 0 left), `BobCm`, `LeanPitch`, `SwayRoll`, `Sit` 0..1, `Lie` 0..1. Applied by `PWNpcLooks::PoseBlock` `GP/NpcLooks.cpp:207` (pure; also used by crowd ISM and tests).

| Gesture (`PWNpcGesture`) | Line | Numbers |
|---|---|---|
| `Walk(DistanceCm, SpeedFrac)` | 217 | one cycle per 140 cm; legs 28 deg, arms 20 deg, bob 1.2 |
| `Work(id, s, reduced)` | 196, table 157-175 | 17 `work.*` ids + `Generic` :176 |
| `Idle` | 209 | sway 1.1 deg over 5.5 s |
| `Yielding` / `Sitting` / `Sleeping` | 231 / 239 / 248 | right arm 75 / Sit=1 / Lie=1 |

`DesiredPose` `GP/NpcMovementPresent.cpp:426` picks the gesture; `UpdatePose` :453 publishes at 20 Hz within 15 m, 5 Hz beyond, nothing when far and unseen. **Published only if it changed** (`NearlyEquals` :482). A skeletal instance must interpolate this 20 Hz stream or take speed from velocity itself.

### 1.4 Crowd
- `PWCrowd::MakeLook` `GP/CrowdFigures.cpp:23`: ParentHousehold body, retinted. Height = (child 122, student 156, elder 157, other 162) + `AppearanceSeed % 13`. 3 skins, 3 shirts. Students get white shirt, blue trousers or skirt (`CrowdOutfit`), bag (+3 blocks); vendor +3, commuter +1.
- Near: `APWCrowdFigure : ACharacter` (ctor :143, `Spawn` :170, `ApplyPose` :218, `Present` :232), one component + MID per block.
- Far: `APWCrowdPresenter`, one `UInstancedStaticMeshComponent` **per colour** (`Batch` `GP/CrowdInstances.cpp:7`), no shadow; `DrawFar` :56 re-poses every cube every frame in `AdvanceFar` :96, then `MarkRenderStateDirty` per batch.
- LOD hand-over `MakeFar` :30, `Demote` :71 copies feet, facing and pose exactly.

### 1.5 Vehicles and doors
- `APWTrafficVehicle` `GP/TrafficVehicles.cpp`: root `UBoxComponent` `R72PBody`, kinematic, no tick. `Block` :46 adds NoCollision cubes, `Board` :68 text, `Build` :84 by kind (Bus, FictionalTram = 2 cars in 1 actor, SharedAuto, CycleRickshaw with a block rider, else taxi). Height 290 / 190 / 160. `SetNight` :168 drives lamp MIDs. `CanPlace` :184 and `CanTravel` :193 test **object type `ECC_Pawn`**.
- Presenter: cap 12 vehicles (`CH/NeighbourhoodTraffic.h:11`), radius 16000 cm, 100 ms steps. Pedestrian footprints come from capsules (`GP/TrafficPresenter.cpp:111`).
- `APWDoorActor` `GH/DoorActor.h:17-27`: leaf 90x210x4, 95 deg in 0.45 s, tip step 5 cm. `Leaf` is QueryOnly and blocks Pawn, Camera, Visibility (`GP/DoorActor.cpp:60-65`). `IsPoseBlocked` :244 also overlaps by **object type Pawn** (:260).

## 2. Capsule, camera, movement, collision

| Quantity | Value | Source |
|---|---|---|
| Player capsule | r 34, half 82.5 | `GH/PlayerCharacter.h:30-31` |
| Eye | 155 above floor (72.5 above centre), 8 cm forward | :32; `GP/PlayerCharacter.cpp:105` |
| Walk / run | 140 / 400 cm/s | :33-34, set in `Tick` `GP/PlayerCharacter.cpp:199` |
| Step / jump | 45 cm / 420 cm/s | :35-36 |
| Accel / brake / air control | 1600 / 1800 / 0.25 | `GP/PlayerCharacter.cpp:94-96` |
| Boom | default 300, 120-600, probe 12, no lag, `ECC_Camera` | :37-40; cpp :110-119 |
| Look pitch limit | +/-80 | `GP/PlayerCharacterInput.cpp:44` |
| Seated capsule | r 24, half 41, eye 70 above seat, glide 0.4 s, yaw +/-105, up 55, down 60 | `GH/PlayerCharacter.h:69-84` |
| Fall recovery | 3000 cm below home teleports back | cpp :72, :201 |
| NPC capsule | r 34, half = H/2 | `GH/NpcCharacter.h:51,70` |
| NPC walk / catch up / snap | 140 / 200 cm/s / 500 cm unseen only | `GH/NpcMovementComponent.h:109-112` |
| NPC accel / brake | 1400 / 1800 | `GP/NpcCharacter.cpp:47-48` |

- **Camera switching.** `ToggleCameraMode` :214 -> `SetCameraMode` :208 -> `ApplyCameraMode` :219. Both `UCameraComponent`s hang from the capsule (`FirstPersonCamera`, `BoomArm` -> `ThirdPersonCamera`). Contract: a toggle changes the view only, never position or facing. The mode is saved (`GP/CharacterCreatorSubsystemEntry.cpp:142`) and restored (`GP/BlockTestGameMode.cpp:198`).
- **Facing.** `bUseControllerRotationYaw = true` in both modes (:85), so back and side movement is strafing. Forward-only locomotion clips will slide; it needs directional blend data or a facing change in third person.
- **Shadow.** The class comment (`GH/PlayerCharacter.h:126`) says the hidden body still casts a shadow, but no code sets `bCastHiddenShadow`. Owner-no-see bodies need that flag **[engine, verify]**; set it explicitly.
- **Third-person boom** has no shoulder offset (`SocketOffset` unused) and no soft lock.
- `UPWInteractionComponent` uses `GetPawnViewLocation()` (capsule eye), so changing `BaseEyeHeight` shifts reach.

## 3. AppearanceRecord (`CH/Appearance.h:65`, `CP/Appearance.cpp`)
Schema version 1. No height, sex, clothing-colour or lower-garment field (gap already noted in `Docs/ASSET_PIPELINE.md:388`).

| Field | IDs (default in bold) | Applied visually |
|---|---|---|
| FaceShapeId | face_round, **face_oval**, face_square, face_heart | **nowhere** |
| HairStyleId | **hair_short_crop**, hair_wavy_bob, hair_long_braid, hair_curly_loose | nowhere |
| BuildId | build_slight, **build_average**, build_sturdy | nowhere |
| UniformVariantId | **uniform_school_navy**, uniform_casual | nowhere |
| SkinTone | RGB 0-255, 166,124,91 | nowhere |
| HairColor | 36,28,24 | nowhere |
| EyeColor | 74,52,38 | nowhere |

- Creator bridge `GP/CharacterCreatorSubsystem.cpp:43-73` (convert), :145-221 (getters, setters `SetFaceShape` ... `SetEyeColor`). `UPerfectWorldCharacterCreatorSubsystem` is a `UGameInstanceSubsystem`, so the pawn can read `GetAppearance()` at any time, including after a load.
- **Colour bug waiting.** `ToLinearColor` :24 divides by 255 without sRGB decoding. The block bodies use `FLinearColor::FromSRGBColor`. A material fed from `GetAppearance()` directly will look washed out; convert at the body.
- Creator UI: pages are Identity, Household, Stream, Traits, Review (`GP/UI/SPW*Page`). No UI file calls an appearance setter. **Preview capture: absent.** A save at `EPWResumePoint::Appearance` maps to the Household page (`GP/FrontEndHUD.cpp:233`).
- Saved in `CP/CreationSaveSerialization.cpp:85, 167-176`. Locked after life starts (`CP/CharacterCreation.cpp:360-378`), so a late appearance editor needs a rule change.
- Mapping intent for each option (hair volumes, build cross-sections, sRGB) is written in `Docs/ASSET_PIPELINE.md` section 2.2; the skeleton policy (SK_Mannequin, uniform scale, height 145-195, bone lengths never changed by build) is section 2.1.

## 4. Input
Built entirely in code, no input assets, no `Config/DefaultInput.ini`. Pipeline: `EKbAction` table (`GP/KeyBindings.cpp:25-39`) -> `FKbBindingStore` (saved to `Saved/PerfectWorld/KeyBindings.txt`) -> `KbPopulateWalkingContext` (`GP/KeyBindingsContext.cpp:57`) -> context `IMC_Walking`, priority 0. Actions are created in `BuildInputAssets` `GP/PlayerCharacterInput.cpp:64`, bound in `BindEnhancedInput` :137. A legacy fallback `BindLegacyInput` :345 mirrors every binding.

| Action (id) | UInputAction | Keyboard | Gamepad |
|---|---|---|---|
| move_forward/back/left/right | IA_Move | W S A D | left stick (fixed) |
| look | IA_Look, IA_LookStick | mouse | right stick (fixed) |
| run | IA_Run | Left Shift | L3 |
| jump | IA_Jump | Space | A |
| interact | IA_Interact | E | X |
| cycle_target | IA_CycleTarget | Tab | RB |
| toggle_camera | IA_ToggleCamera | V | Y |
| zoom_in / zoom_out | IA_ZoomWheel, IA_ZoomHeld | wheel up / down | D-pad up / LB |
| map | IA_ToggleMap | M | D-pad left |
| quests | IA_Quests | J | D-pad right |
| inventory | IA_Inventory | I | D-pad down |
| pause | (HUD) | Escape | Menu (locked) |

The class comment at `GH/PlayerCharacter.h:136` still says zoom out is D-pad down; it is LB.

**Free in the walking context.** Keyboard: Q R F G H T Y U O P K L Z X C B N, 0-9, Left Ctrl, Left Alt, Caps, F-keys. Mouse: right, middle, thumb 1, thumb 2, and left (unused in the world but refused, below). Gamepad: **LT, RT, B, R3, View only.** Panels reuse some keys (G and M in lessons, T in quests, L C R in the map), but they own input while open.

**Blockers and suggested defaults**

| Combat action | Keyboard/mouse | Gamepad | Issue |
|---|---|---|---|
| Light attack | Left mouse | RT | `Judge` returns NotAllowed for `LeftMouseButton` (`GP/KeyBindings.cpp:152`); `SPWKeyCapture.cpp` ignores it too. A table default is not judged, but a swap or reset back to it (`ResetSlot` :239) would fail. |
| Heavy attack | F or middle mouse | hold RT, or LB if zoom moves | 6 actions, 5 free buttons |
| Dodge | Left Ctrl | B | B closes panels in UI; harmless, UI has focus then |
| Block | Right mouse | LT | none |
| Lock-on | Q | R3 | reuse Tab / RB to change locked target |
| Ability | R | View | View closes the map while it is open |

- `FindHolder` :170 enforces one action per key per device over the whole table, so a combat overlay that reuses A or RB needs a context/scope field on `FKbActionInfo`. Smallest answer: move zoom-out off LB and give LB to heavy (changes the pinned defaults test), or treat heavy as a hold of light and exempt it from the "valid gamepad default" test.
- Append new `EKbAction` values before `Count` (as R88 did for Inventory); text ids are what is saved.
- Handlers must check `IsInputBlocked()` (:244) -> `UPWInteractionComponent::IsWorldInputBlocked` (`GP/InteractionComponent.cpp:126`): buy panel, school panel, conversation, HUD menu. It does **not** cover the reading panel; Quests and Inventory check that separately (:51, :161). Combat must do so as well.
- World input mode is `FInputModeGameOnly`, set after every panel closes, so mouse buttons reach Enhanced Input.
- The controls tab lists the table automatically (`GP/UI/SPWControlsSection.cpp:81`); labels in `GP/KeyBindingsStore.cpp:17`.

### Interaction and targeting (`GH/InteractionComponent.h:21-33`)
10 Hz; reach 200 cm from the capsule axis to `IPWInteractable::GetInteractionPoint()`; cone 50 deg half angle on the ground plane; near zone 100; hysteresis 30 cm / 15 deg / 0.2 score; sight trace on `ECC_Visibility`. People priority 20, doors 10. `CycleTarget` :331 pins. Lock-on needs its own component (longer range, hostile filter, camera assist); do not widen these numbers.

## 5. Schedules, counts and budgets
- **Who and where.** `UPWNpcPresenceSubsystem` (tickable world subsystem): `RegisterScheduledPerson` `GP/NpcPresenceSubsystem.cpp:144`; `Reconcile(now)` :234 resolves a core `NpcIntent` through `FNpLaneNpcBindings` (`GP/LaneNpcBindings.h:48`: anchors, routes, doorways per building provider); `Present` :299 spawns (:384), feeds `SetIntent`/route, or retires only when unseen. Kinds: Missing, Local, OffLane.
- Registered from the per-person `*Bindings.cpp` files, `KolkataLane.cpp:201,280,288` and `LaneLifeFarida.cpp:67`. The household adult is spawned directly (`KolkataLane.cpp:162`), tutorial classmates and teacher at `AwakeningFloorSession.cpp:35`.
- **Tick.** Mover every frame while walking, 20 Hz gesture, 10 Hz still; decisions 10 Hz. `WasRecentlyRendered(0.5f)` (`NpcMovementPresent.cpp:68`) gates poses and the only teleport.

| Limit | Value | Source |
|---|---|---|
| Ambient actors | 36 | `CH/AmbientCrowd.h:39` |
| Named + ambient actors | 48 total | `CP/AmbientCrowd.cpp:357` |
| Far figures / transient records | 80 | same header; `GP/CrowdPresenter.cpp:273` |
| Query | 2 Hz, radius 10000 cm | `CrowdPresenter.cpp:306`, :186 |
| Densest band | 55-75 people, 25-35 near school | `CP/AmbientCrowd.cpp:325` |
| Vehicles | 12 | above |
| Doc target | 40 full + 60 reduced within 25 m; anim 2.5 ms; NPC 20k tris, hero 45k | `Docs/ASSET_PIPELINE.md` section 4 |

Today one near person costs about 16-25 components and MIDs, so 48 people is roughly 800+ primitives. One skinned body each is a large draw-call saving but adds skinning and animation cost.

## 6. Putting SK_Mannequin on everyone

### 6.1 Shared pieces to add

| New piece | Content |
|---|---|
| `UPWHumanoidAnimInstance` (C++) | No AnimBP is needed. Custom `FAnimInstanceProxy` evaluating standalone nodes (blend space or sequence players, slot, layered blend, modify-bone) **[engine, verify]**. Inputs: velocity, facing, falling, `FPWNpcPose`, seat blend, reduced motion. A plain `PlayAnimation` single-node mode is the fallback, but it cannot blend an upper-body attack over a walk. |
| `PWHumanoid::Dress(...)` | one function for player, NPC, crowd: mesh, scale, materials, hair and accessory attachments. Falls back to the current cubes when the asset fails to load. |
| `Build.cs` | add `AnimGraphRuntime` (and `PhysicsCore` if ragdoll or hit bodies are used). Now only InputCore, Slate, SlateCore, EnhancedInput. |
| Cook | `Config/DefaultGame.ini` always-cooks only `/Engine/BasicShapes`. Add `/Game/Characters` and animation folders, else assets loaded by string path are missing in packages. |

Asset set to copy at bake (names to be confirmed when UE 5.8 is back): Manny and Quinn meshes, `SK_Mannequin`, physics asset, idle, directional walk and jog, jump, and the combat template's attack montages **[engine, verify]**. The template meshes do not supply saree, kurta, school uniform, hair or children. **A mannequin alone does not meet "realistic" for this cast**; plan clothing and hair meshes on the same skeleton.

### 6.2 Mesh placement
- `GetMesh()` relative Z = -capsule half height, yaw -90 (mannequin faces +Y) **[engine, verify]**; uniform scale = H / measured reference height (about 180). Player 165 cm, children from 122 cm: below 145 needs a child profile (doc section 2.1).
- **Set mesh collision to NoCollision.** The default character-mesh profile has object type Pawn **[engine, verify]**; doors (`DoorActor.cpp:260`), traffic (`TrafficVehicles.cpp:189,199`), seats and resume placement all query *any* Pawn-type object and would react to arms and feet. For combat hits use a dedicated channel or run shape queries in code.
- Keep capsules, `StandingHeightCm`, `BaseEyeHeight`, `GetInteractionPoint` unchanged.

### 6.3 Per class

| Class | Change |
|---|---|
| Player | Replace `BuildBody` :137, `PaintBody` :159; `ApplyCameraMode` :219 to toggle meshes; `ApplySeatPose` :302 to set the anim instance's seat blend and offset the mesh (capsule centre is 41 cm above the seat top while seated). Feed `AppearanceRecord`; re-dress after load. |
| NPC | Replace `BuildBody` :92 and the body of `ApplyPose` :134 with `Anim->SetPose(Pose)`. Keep `ApplyPose` public: `VendorCart.cpp:111` and acceptance steps call it. |
| Crowd near | same, in `APWCrowdFigure::BeginPlay` (:188) and `ApplyPose` :218. |
| Crowd far | `Batch`, `MakeFar`, `DrawFar`, `ReleaseFar` need another representation: skeletal at reduced update rate, instanced skinned mesh, or vertex-animated static instances. Choose after a measured test. `Demote` must keep feet, facing and phase. |
| Vehicles | Replace cubes in `Build`; keep `R72PBody` extents, two-car tram, `Lamps`/`SetNight`. |

**Pose mapping.** Walk: use speed, ignore `LegPitch`; authored stride must match 140 cm per cycle, or scale play rate, or feet slide. `Work`: 17 ids need clips; until then rotate `upperarm`/`lowerarm`/`spine` from ArmPitch and LeanPitch. `Sit`, `Lie`: clips plus the pelvis offset in `PoseBlock` (hip drop 0.2H). Reduced motion must keep holding still poses.

### 6.4 First person
Doc policy (`ASSET_PIPELINE.md` 1.6, 2.4): camera follows the capsule, never the head bone; full body hidden from owner but casting a shadow; separate arms (`char.fp.arms`, 70 deg FOV).
1. Keep `FirstPersonCamera` on the capsule.
2. Body: owner-no-see in first person plus hidden shadow.
3. Add a second skeletal component, only-owner-see, attached to the camera, no shadow, visible only in first person. Show it for combat and held items; use a head-hidden copy if no arms mesh exists.
4. Drive both from the same state so an attack has one timeline. Hit timing comes from code or data, not from which mesh is visible: `PoseTick` rules may stop the hidden body's notifies **[engine, verify]**.

### 6.5 Combat state today
**Absent**: no health, damage, stamina, dodge or enemy class. "Combat" exists only as `TowerMethod::Combat` and `P405CombatOnly` choices in the tower examination (`CH/TowerSession.h:26`; `CP/TowerSession.cpp:125,153`), chosen in a panel and scored. Real fights need a new rules component in the portable core with a result fed into that session. Constraint: non-combat routes must stay able to reach the same maximum (`CP/ExamContract.cpp:115,210`).

## 7. What pins the current numbers and parts

### Will fail when cubes go

| Test or step | Where | Pin |
|---|---|---|
| R52 / R64 resident heights | `GP/AcceptanceHomesR5.cpp:153-170`, `AcceptanceHomesR6.cpp:172-189` | sums `UStaticMeshComponent` bounds on the NPC; visible height within 1 cm of authored. No static meshes gives 0 and fails. |
| Tailor height | `AcceptanceTailor.cpp:234-252` | `BuildBlocks` extent 167 +/-0.05 (passes if the tables stay) |
| Scale round 4 | `AcceptanceScaleR4.cpp:69-134` | block envelope, eyes 0.925H, inside 34 cm capsule |
| `PerfectWorld.NpcLooks.*` (6 tests) | `NpcLooksTests.cpp:95-427` | more than 15 blocks, exact tints and sizes, `PoseBlock`, silhouettes differ in 2 or more attributes |
| `PerfectWorld.Crowd.CohortOutfits` | `CrowdTests.cpp:65-100` | tints, bag, basket sizes |
| `PerfectWorld.Crowd.PresenceCapsAndTimeJumps` | `CrowdTests.cpp:102-137` | caps 36 / 80, `CubeInstanceCount() > 0` |
| Traffic vehicle fixture | `TrafficTests.cpp:55-83` | 12 or more static mesh parts, each inside L x W, NoCollision |

If `NpcLooks` tables remain as fallback data, their tests stay green; only live-component checks (first and last rows) must be rewritten.

### Must keep passing unchanged

| Test or step | Pin |
|---|---|
| `AcceptanceScaleR4.cpp:194-240` | first-person eye 155 +/-2; third-person camera inside the room |
| `AcceptanceScaleR4.cpp:136-162`, `NpcRosterTests.cpp:149-180` | live capsule = authored height, r 34, feet on floor, interaction point 0.4-0.85H, priority 20 |
| `FurnitureTests.cpp:148-164, 242` | seated capsule, eye 115, standing eye 155.5 |
| `LaneStairTests.cpp:37-40, 238-393` | 34 / 165 / 155 / step 45 / probe 12 against stairs |
| `LaneLifePersistenceFlowTests.cpp:245-265` | restored capsule centre and camera mode |
| About 25 acceptance files | teleport to `PWPlayer::CapsuleHalfHeight + 2..5`; `SetCameraMode` screenshots in both cameras |
| `AcceptanceCrowdR7.cpp:64`, `AcceptanceTrafficR7.cpp:51` | 36 / 48 / 80 / 12 caps |
| `NpcMovementTests.cpp:130-396` | gesture tables, 28 deg leg swing, 140 cm stride, `GetPose()` values, snap rule |
| `KeyBindingsTests.cpp:109-150` | existing defaults; 20 + 6 mappings (new null actions are skipped, so counts hold) |
| `KeyBindingsTests.cpp:153-178` | every action has a unique id, label, valid keyboard **and** gamepad default |
| `KeyBindingsTests.cpp:321-328`, `KeyBindingsPanelTests.cpp:283` | left mouse refused for Jump (both devices) and Run: relax `Judge` for attack actions only |
| `KeyBindingsPanelTests.cpp:408` | controls list fits every window; 6 more rows to check |
| `Tests/CharacterCreationTests.cpp:248-311` | 4+4+3+2 option ids, appearance free, atomic, round trip. Adding an option changes line 257. |

Saves: schema 1 appearance record; player position is the **capsule centre** in integer cm, so changing 82.5 shifts every save. Saving is refused while seated (`CharacterCreatorSubsystemEntry.cpp:125`); add the same rule for an active fight.

## 8. Order of work
1. Body fallback seam (`Dress`) with cubes still drawing; no visual change, all tests green.
2. Skeletal mesh + C++ anim instance on one NPC; measure reference height and foot slide.
3. Player third person, then seat pose, then first-person arms.
4. AppearanceRecord on the player (sRGB conversion), then a creator appearance page with preview.
5. Cast outfits from `FSilhouette`; near crowd; then far crowd after a cost measurement.
6. Input actions, lock-on component, portable combat rules, montages.

## 9. Conflicts to settle
- `AGENTS.md` and `ASSET_PIPELINE.md:3-14` still mandate block visuals until M9, and section 1.7 bans ragdoll flop and gore. The task brief says the owner has reversed the block rule; the docs need the decision recorded, and the tone rules need an explicit yes or no.
- Unverified until UE 5.8 is reinstalled: template asset paths, mannequin height, first-person rendering, instanced skinned mesh maturity.
