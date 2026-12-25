# Realistic 3D and combat: the plan

**Written 2026-12-25.** Owner's instruction that day: *"make this games fully with proper realistic 3d instead of blocks also plan
properly with functionlity fight scenes etc use multiple subagents as well go ahead"*. This replaces "voxel blocks for the whole of
development". The eight code surveys behind it are in `Docs/Realism/`. Lines marked **[default]** are choices made for the owner so work
could start; any of them can be changed.

## 1. What the player will notice

1. The lane, home, school, awakening hall and city stop being coloured boxes: real plaster, wood, iron, cloth, plants and vehicles, under
   real sun, sky, haze, lamplight and, later, rain.
2. People look like people: different ages, faces, builds and clothes, and they walk, sit, talk and work with real motion. The player's own
   chosen appearance is finally drawn.
3. There is fighting that is actually played: dodge, guard, parry, light and heavy strikes, stamina, enemies that show what they are about
   to do. It can be tried within minutes of starting, and the tower's combat route becomes a real fight.
4. Nobody has to fight. Every fight has a route past it with the same best result.

## 2. Rules that do not change

- Rules live in the portable core and are integers. Unreal shows them; it never decides them.
- Collision, doors, seats, routes and saves stay exactly as they are. **Replace the picture, never the collision.**
- Asset ids are permanent. A missing mesh falls back to the box it replaces, so art can land piece by piece and nothing is ever invisible.
- First person by default, third person at any time, one reach and hit rule for both.
- The tutorial dungeon has no combat. The virtual tower costs rank, never life. No kill experience, no gore, no fighting among bystanders.
- The player is 16: modest everyday clothes, neutral framing, adult supervision in sparring.
- No real brands, people or copied designs. Religion is never an enemy, prop or decoration.
- No Epic or third-party binaries in the public repository. It holds scripts and lists; the packaged game holds the cooked result.

## 3. How the look is built

| Layer | Source | Notes |
|---|---|---|
| Surfaces | `Tools/Art/surfaces*.json` plus 13 procedural sets and 44 Poly Haven scans (CC0) | Projected at real size on every remaining box, so walls and roads need no new geometry |
| Meshes | `Tools/Art/blender/kit_*.py`, seven families, plus 81 Poly Haven props (CC0) | Contract in `Tools/Art/KIT_RULES.md` |
| People | MakeHuman/MPFB bodies, clothes and hair (CC0) on the Unreal mannequin bone names | MetaHuman stays a possible later upgrade for a few main characters |
| Motion | Unreal template clips, cooked in the package only; Quaternius libraries (CC0) for block, roll, sit and stick work | |
| Light | Lumen, virtual shadow maps, Nanite, TSR, sky atmosphere, volumetric cloud, height fog | Target 1080p at 60 frames on an 8 GB card, with a tested lower setting that keeps play readable |
| Sound | Generated in code first: bells, chimes, impacts, steps, room tone | There is no audio today, and fight warnings must not depend on sight alone |

**Baking.** Scripts build FBX and textures, then an Unreal commandlet imports them to `/Game/PW/...`. Those files are ignored by git.
`Scripts/pipeline` gets a bake step, and finished bakes of our own and CC0 work can be stored as a release file so a wiped drive costs a
download and not a rebuild.

### 3.1 Code seams

| Seam | Change |
|---|---|
| `Config/Windows/WindowsEngine.ini` (new) | Lumen, distance fields, virtual shadows, Nanite, SM6, DX12. `DefaultEngine.ini` is never committed |
| `Config/DefaultGame.ini` | Always cook `/Game/PW` and `/Game/Characters` |
| `PerfectWorldArt.{h,cpp}` (new) | The only place that turns an id into an asset: `Surface(ELaneColour)`, `Piece(FName)`. Cached, null when absent. `-PWNoArt` forces boxes |
| `FLaneBlocks` | A piece scope tags the boxes an emitter makes. `Commit` draws the mesh and drops the tagged decoration when the mesh exists. Collision and the test logs do not change |
| `PerfectWorldSky.{h,cpp}` (new) | Sun, sky, cloud, fog and exposure in one place, driven by the clock it only reads |
| Player, person and crowd classes | A skeletal mesh with no collision; the boxes stay as the fallback |

**Facing.** After import a piece's front looks along +Y and +X is to the right of someone looking at it. For a frame with V going into the
wall: mesh Y = -V, mesh X = Y x Z. That is always a pure rotation, on both sides of the lane; never use a negative scale.

## 4. How fighting works

### 4.1 Where fights are

| Order | Place | Opponent | Why |
|---|---|---|---|
| F1 | Neighbourhood club ground, any day **[default]** | An adult coach, padded bamboo sticks, first to five touches | Playable in the first minutes. Stick play is an old Bengali sport. Supervised, no injury, changes nothing in the save |
| F2 | Tower floor 1, Sentinel Crosswind Ridge | One ridge sentinel, then a linked pair | The opponents already written in the game's text |
| F3 | Tower floor 1, Laterite Weir | Resonator pylons | A timing puzzle more than a duel |
| Later | Real Gates, adult characters only | Needs the owner's creature canon and an injury system first | |

For F2 and F3 the player steps into a real space. Three things can happen, and each one submits a choice that already exists, so saves,
scores and replays do not change: **win** submits the beat's combat choice; **lose** submits its mistake choice; **get past without fighting**
submits its evasion choice. Stepping out submits nothing. The current menu stays as a way to resolve the same beat without action.

### 4.2 `CombatRules`: the contract

Files: `Source/PerfectWorldCore/Public/CombatRules.h`, `Private/CombatRules.cpp`, `Private/CombatDefs.cpp`, `Tests/CombatRulesTests.cpp`.
Pure, integer only, no clock, no allocation after start, never throws. One tick is 20 ms. Positions are millimetres on a flat arena, angles
are tenths of a degree (0..3599) through a fixed integer sine table; arc tests use dot and cross products.

```cpp
struct CombatInput {            // one per tick, sampled by the presenter
    std::int32_t XMm, YMm;      // where the player's body really is
    std::int32_t FacingDeci;    // where the player aims
    bool Light, Heavy, Guard, Dodge;   // Guard is held; the others are presses this tick
    std::int32_t DodgeDeci;     // direction of a dodge
};
CombatFight  StartCombat(const EncounterDef&, const CombatEnvelope&, std::uint64_t seed);
void         StepCombat(CombatFight&, const CombatInput&, CombatEventList& outEvents);
CombatResult ResultOf(const CombatFight&);   // Running, Won, Lost, Passed; metrics; ticks; input digest
```

| Element | Rule | Starting numbers |
|---|---|---|
| Player | Resolve 100000, stamina 100000, regained 500 a tick after 40 idle ticks | Envelope may add stamina from the exam's frozen reserve only |
| Light 1-2-3 | Startup, active, recovery ticks 8/4/14, 9/4/16, 12/5/22; a press is remembered for 22 ticks | Damage 14000, 15000, 22000; stamina 9000 each; reach 1500 mm, 100 degree arc |
| Heavy | 22/5/28, cannot be cancelled into a chain | Damage 38000, stamina 24000, breaks guard |
| Dodge | 26 ticks, untouchable from 3 to 16; not while striking until recovery | Stamina 20000 |
| Guard | Front 140 degrees. Takes 20% of damage, the rest from stamina; empty stamina staggers for 45 ticks | |
| Parry | Guard pressed at most 8 ticks before contact (12 or 16 with assistance) | No damage, opponent's balance -20000 |
| Balance | At zero the opponent staggers for 60 ticks, takes half as much again, then it refills | |
| Weak point | Some moves open one for a set time. A strike that lands inside its arc scores a latch; enough latches win at once | Sentinel: open 60 ticks after a sweep, 2 latches |
| Opponent moves | `Shape` sweep (moving arc), thrust (line), burst (radius); tell ticks, active ticks, recovery, reach, damage, whether it can be guarded | No tell is shorter than 24 ticks (0.48 s) |
| Choice of move | Keyed draw from seed, step and range, so a reload meets the same fight | Never the same move three times running |
| Two opponents | They alternate: only one may be in tell or active | The linked barrier halves damage until either baton is parried |
| Touch bout | The coach's encounter counts clean touches, no resolve; first to five; a double touch counts for nobody | Coach has three moods: easy, fair, sharp |
| Passing | An encounter may have an exit line; crossing it unbroken gives `Passed` | |
| Assistance | Settings: longer tells (x1.25, x1.5), wider parry, reduced damage. Recorded, never scored | |

**Events** carry tick, who, what and where: `TellStarted, ActiveStarted, Hit, Guarded, GuardBroken, Parried, Dodged, WeakPointOpened,
WeakPointStruck, Staggered, BarrierDown, Touch, Standby, PlayerDown, Won, Lost, Passed`. The presenter plays animation, sound and effects
only from state and events.

**Tests must show:** the same input gives the same digest; every encounter is won by a careful bot and lost by an idle one; a player with no
preparation can win untouched; every opponent move can be dodged, and guarded or walked out of; two opponents never strike together;
passing works without a strike; results stay inside bounds; ten thousand random-input fights never leave legal state.

### 4.3 How it should feel

The opponent's body tells first, then a sound, then a light. Hits have weight: a 60 to 90 ms pause, a small recoil and dust, never blood. The
camera does not shake more than the setting allows. Locking on is optional. Controls **[default]**: left mouse light, hold for heavy,
right mouse guard, Left Ctrl dodge, Q lock on; on a pad RT, RT held, LT, B, right stick.

## 5. Order of work

| Wave | Contents | Done when |
|---|---|---|
| 0 | Restore the tools; record block-world pictures and frame times | Core tests, editor build and one packaged scenario pass again |
| 1 | Renderer, sky, surfaces everywhere, facade, street and home kits (**v0.10.0-alpha**) | Same views as the block pictures, all scenarios pass, frame time measured |
| 2 | First fight F1: rules, coach, controls, HUD, sound, settings (**v0.11.0-alpha**) | A person can start it from the pause menu or at the club, win and lose it, in both cameras |
| 3 | People: player, named cast, crowd (**v0.12.0-alpha**) | Named people can be told apart without name plates; crowd limits hold |
| 4 | School and awakening hall in real art | Their scenarios pass unchanged |
| 5 | Tower fights F2 and F3 with the way past | All three outcomes reach the existing examination result |
| 6 | Vehicles, shops, children's home, generated city blocks, ambient sound, rain, night | Per area: pictures, scenarios, frame time |
| 7 | Settings, performance levels, polish; the Phase 6 year | The complete loop, played by the owner |

Waves 2 and 3 overlap: the rules and the people are separate work, and F1 needs at least two finished bodies.

## 6. How it is checked

- **Meshes:** the maker opens every render; a different reviewer judges each piece good, fix or redo.
- **Rules:** portable tests with bots, before any animation exists.
- **Every wave:** core tests, editor build, package, packaged scenarios, and a fixed list of pictures (`look_book`) from the same camera
  positions as the block version. A scenario that passes proves function, not beauty: a person or a second model looks at the pictures.
- **Known blind spots:** nothing measured frame time or memory before. Wave 0 adds it, and no performance claim is made without it.

## 7. Who does what

Claude leads, integrates, writes the Unreal seams and the art pipeline. GPT-6.1 Sol writes the portable rules and tests. GPT-6 Astra
critiques designs. Gemini takes bounded edits. Agents never commit; the lead reviews, commits and publishes.

## 8. Not decided yet

Content rating; what creatures come out of real Gates; whether low-end PCs and Android remain targets; who reviews Bengali text and
cultural detail. None of these blocks waves 0 to 3.
