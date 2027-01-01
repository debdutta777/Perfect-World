# The renewed city: art direction for North and Central Kolkata, 2042

2026-12-30, second version, after a critique by `gpt-6-astra` and a look at the reference photos. **Status: design. Nothing here has been built or run.** Scope: four places, 84 map tiles (columns 24-29, rows 16-29), 22 km², 55,576 mapped buildings [M]. Outside the four places the map stays plain but clean.

**Marks.** [M] measured today from `KolkataGeo/river_core` or project files. [D] documented, source in `landmarks.md`. [E] estimate made here: a starting value, to be corrected by looking. [P] proportion measured today from the look-only reference photos in `D:\PWWork\photos\commons` (perspective makes these good to about 15%). [N] new story proposal, open to the owner. Every material and light number not marked otherwise is [E].
**Units.** Colours are sRGB bytes, the same as `tint` in `surfaces*.json`. They are the finished average colour of the surface: the scan's own mean is divided out, so a colour here is never multiplied on top of the scan. Light is lumens (lm), lux, or candela a square metre (cd/m²; always luminance, never the RGB multiplier; section 11.1). Exposure is EV100. Bearings run clockwise from north. Game positions are centimetres, X east, Y south.

## 0. The picture in one paragraph

A warm city of lime, brick, iron and trees, twenty years after people decided to mend it instead of replacing it. The old front is always the star. The new city stands behind it, under it (metro, cables, pipes) or lightly on its roof. The street is swept, not empty: tea, books, flowers, washing, a carrom board, a tram that hums. Energy from the Gates is seen in small, precise places, as one thin line of teal inside glass. It never floods a wall.

**Three tests for every picture.** (1) With the towers and the teal removed, is it still plainly Kolkata? (2) Can you point to one kept, one new and one Gate-made thing within five seconds? (3) Is somebody living there?

## 1. Why the city is this beautiful [N]

1. **2024-2030, the shaking.** When the Gates opened, the ground trembled. Many concrete frames cracked. Thick lime-and-brick houses with timber floors moved and settled. People slept in the old courtyards. The city learnt that the old houses were worth something.
2. **The Old House Compact, 2028.** Every front older than sixty years stays. The family or tenant stays too, at the old rent. In return the owner may build one light room on the roof, or sell the unused height to a tower plot elsewhere. That is why towers are few and slim and lanes are still full of the same people.
3. **The Lime Guilds** (চুন-সুরকির দল). Masons, joiners, shutter makers and iron founders, many of them from the lanes they repaired, trained in each ward. They restored the houses. A small lime-white hand mark, 6 cm, by a door shows a finished house. It is a craft mark, not an award.
4. **The Gate share.** Climbers bring energy stones out of the Tower, and licensed crews bring stones and residue out of contained Gates. A fixed share of the price of both goes to the ward that lives beside the risk. It paid for drains first, then trees, then fronts. Beauty came with the bill for danger, and people argue about it at every tea stall.

**What Gate residue really made possible.** One material, three uses, all practical:

| Name | What it is | What changed in the street |
|---|---|---|
| **Still-glass** (স্থির কাচ, *sthir kanch*) | Residue fused into glass. It **stores** electric charge for weeks, and makes none. The charge comes from **energy stones** (`MONEY_AND_ESSENCE.md` section 2) | Trams, buses and lamps carry their own power. Wires came down. Lamps stay lit when the grid fails |
| **Slow lime** (ধীর চুন, *dhir chun*) | One part residue dust in two hundred parts lime | Damp no longer climbs. Lime paint keeps its colour through nine or ten monsoons |
| **Settling beads** | Pea-sized beads in a filter bed | Silt and filth sink. Tanks and ponds are clear to about 1.2 m; the river stays brown because it is a river |

**And the creatures.** Some Gate creatures leave a hard shell behind when a licensed crew clears a Gate. Cleaned and graded, **horn-plate** (শিং-পাত, *shing pat*) is light and does not burn. The city uses it where heat and wear are worst: tram brake shoes, lamp cowls, the ferry's fender, tool handles. It looks like dark buffalo horn, not bone or meat. At three places a whole cleaned shell stands in a glass case with a plain label: what it was, which Gate, which crew, what it became. Children press their noses to it. Every case is inert, still and lit like a museum piece. This is the monster side of these four places; there is no live creature, blood or fight in any of them.

**The honest limits.** A Gate is still a wound. The rift does not power the city; energy stones carried out by hand do. Nobody touches raw residue, and only awakened people, who all have the licence, touch a fresh stone. Fresh stones have milk-white lines, settled ones teal, never violet. Still-glass goes dull after some years and is collected like old batteries. No house of worship uses any of it for show, ever.

### 1.1 Still Kolkata, not a heritage park

The largest risk of this plan is a tidy painted row that could be anywhere. So:

- **Three generations in every street view:** a house before 1930, a flat block of the 1950s-80s, something after 2025. Restored does not mean only palaces. The ordinary flats are repaired too: terrazzo stairs, curved concrete sunshades, grilles painted by each family in its own colour.
- **Six everyday things in every street view**, from this list: collapsible iron gate; enclosed louvred balcony; a balcony somebody closed in badly in 1985; red oxide ledge; hand-lettered club board and carrom table; blue-and-white railing; tea stall with clay cups; books on the kerb; fruit in pyramids under a big umbrella; umbrella mender; trunk of a banyan with a round seat; clothes on a bamboo pole; newspaper pasted on a board; yellow taxi with a black line; a cat.
- **No matching sets.** No two neighbouring shops share a front, a lamp or an awning. One balcony in five breaks the street's colour rule. One wall in fifteen is simply overdue for paint.
- **Dense stays dense.** Shop goods may stand 0.8 m out into the marked bay, up to 2.4 m high. Clean means swept, dry and mended, not empty.

## 2. Rules that apply everywhere

### 2.1 Old, new, Gate-made: how much of each

Measured as share of picture area at a hero view, sky and road left out.

| Place | Old and kept | Trees, water, grass | New | Gate-made glow, day / night |
|---|---:|---:|---:|---|
| A Dharmatala | 50% | 15% | 35% or less | 0.2% / 1% |
| B Mahakaran, Lal Dighi | 55% | 25% | 20% or less | 0.1% / 0.6% |
| C Maidan (without the tower) | 10% | 75% | 15% or less | 0.1% / 0.6% |
| C Maidan (tower in view) | 10% | 65% | 25% or less | 1.5% / 3% |
| D North Kolkata | 75% | 10% | 15% or less | 0.1% / 0.4% |

**Test for the glow limit:** render a mask of the Gate-energy materials (custom stencil 40) and count its pixels, plus fog lit by them. Counting hues in the final picture is not used: bloom, saris and exposure would spoil it.

### 2.2 Teal and violet

- Gate teal `#2FD1C4`, linear (0.028, 0.638, 0.552). Gate violet `#8A4FE0`, linear (0.254, 0.078, 0.745).
- **Teal means tamed and working. Violet means untamed.** Violet is seen only inside a rift slit. If violet ever appears elsewhere it is an alarm, and shape, sound and a spoken warning say so first.
- No paint, cloth, sign, vehicle, window or wall in the 84 tiles is teal, turquoise or violet. This is stricter than `ENDLESS_TOWER.md` 2.2, which allows teal paint. The critique advised dropping the rule; it is kept here because the owner's order reserves both colours, and because a small device can only be noticed if nothing near it is teal. It covers these 84 tiles and placed objects, not people's clothes. Civic **cobalt** (40, 82, 150) with white is allowed and wanted: the city's railings, kerb posts and bus stops wear it today [P]. **Changes needed:** the tram's teal lower body becomes bottle green (28, 74, 56); the wall colours (130, 180, 180) and (164, 190, 188) in `PerfectWorldCityGeometry.cpp` become sage and washed indigo from section 3; no `wall_teal`, `vehicle_paint_teal`, `riverside_gloss_ferry_teal` or `shop_cloth_teal` here.
- **Decision needed:** `KOLKATA_CITY_PLAN.md` 6.2 says teal is used nowhere in the city but at Gates. This plan lets tamed teal live in the small devices of section 6, as the order for new energy in the city asks. The owner or integrator should record that change.
- The amber band of light on the skyline still belongs to the Tower. City obstacle lamps are red. No new roof carries an amber band.

### 2.3 New buildings beside old ones

| Rule | Value |
|---|---|
| Added storey on a kept house | One at most, 3.2 m high, timber or thin steel. Setback from the front parapet = 3.2 x D / (P - 1.65), where D is the distance from the opposite footpath to the front and P the parapet height; then it is hidden from that footpath. Example: D 20 m, P 8.4 m gives 9.5 m. If the plot is too shallow, there is a roof garden and no room |
| New infill in a gap | Same cornice height as the lower neighbour, within 0.4 m. Same bay width. Plain lime or brick, deep windows, no fake columns |
| Slim tower | Only on a plot where the map already has a building of 60 m or more. At least 120 m from landmarks A, B and the column. Plan 24 x 24 m or smaller above a podium that keeps the street's cornice height. One exception, chosen by the owner: the mall on Chittaranjan Avenue, `LIVING_CITY.md` 2.3 and 2.4 |
| Tower skin | Terracotta fins (168, 98, 72), pale lime concrete (196, 188, 170), clear low-iron glass. Sky gardens every 6 to 8 floors, solar glass on the south side. No mirror glass, no logo crown |
| Tower lights at night | Garden floors 6 cd/m² warm, 18 to 30% of rooms lit, one red obstacle lamp. No façade show |

**Four named towers.** Everything else tall keeps its mapped height and only gets a clean skin. The map pack is never edited: a separate overlay replaces the building by tile and hash.

| ID | Mapped building it replaces [M] | Position | Height | Shape |
|---|---|---|---:|---|
| `bldg.kolkata.renew.baithak` | t26_24 `68af1b6246bd`, 74 m, 50 x 38 m | 22.56939, 88.34905 | 104 m | Two thin slabs with a shaded gap |
| `bldg.kolkata.renew.jafri` | t26_24 `41aee12cca39`, 68 m, 64 x 25 m | 22.57101, 88.35165 | 88 m | Terracotta screen on a slim bar |
| `bldg.kolkata.renew.bagan` | t26_27 `3dcf416f5a9e`, 83 m, 55 x 32 m | 22.55324, 88.35010 | 132 m | Stepped garden tower; new edge of the Maidan |
| `bldg.kolkata.renew.batighar` | t26_28 `f3de0b834195`, 260 m, 30 x 23 m | 22.54832, 88.34974 | 240 m | Original replacement for the real tallest tower: a tapered lime-white blade with a dark vertical garden slot. Must not share outline, crown or window pattern with the real one |

### 2.4 Places of worship

Two stand in the first pictures: a church north-east of the tank (t26_23 `10c11f6580ac`) and a domed mosque at Dharmatala crossing (about 22.56549, 88.35213, t26_25 `aaf558419c31`, footprint to be checked). Exterior only and accurate, freshly limewashed by their own people. Warm light from their own doors and lamps, 3000 K, 5 cd/m² at most. No teal device, still-glass lamp, Gate sign, hoarding, scaffold or joke within 25 m. Swap energy lamps there for plain warm ones. Shrines on streets: a clean niche and flowers, no figure visible.

### 2.5 Homes with less money

Any low house or shared-tap lane inside the 84 tiles gets the same lime, trees, lamps and paving as a mansion street, and more colour. Repair looks like care: a new board among old ones, a patched quilt in the sun. The children's home follows the same rule wherever it is seen. No grime preset exists for "poor".

## 3. Colour

Ceilings for realism: no painted surface brighter than 224 or darker than 28 in any channel, except enamel signs and black iron. Every wall family has at most 60% of a street; no two neighbours share a wall colour and shutter colour.

| Palette | Walls (share) | Dressings, cornice | Shutters and doors | Metal | Ground |
|---|---|---|---|---|---|
| **A. Commercial avenue** (Dharmatala, Chowringhee) | cream lime (218, 204, 172) 35%; old brick (156, 80, 60) 25%; pale stucco (210, 202, 184) 20%; apricot (214, 166, 118) 20% | lime white (222, 214, 196) | bottle green (34, 72, 52); teak (112, 68, 40) | black-green (30, 42, 36) | grey sandstone (150, 142, 128) |
| **B. Office square** (Mahakaran) | secretariat red (150, 58, 48) 30%; lime white (220, 212, 194) 35%; stone grey (168, 160, 144) 20%; straw (208, 188, 142) 15% | cream (222, 208, 176) | deep green (30, 64, 48); dark teak (84, 52, 34) | black (34, 34, 33) | pale granite (164, 158, 148) |
| **C. Maidan** | tents and stands: canvas (206, 196, 170), cream boards | lime white | none | park green iron (38, 62, 46) | laterite path (150, 92, 62); grass, section 7 |
| **D1. Mansion street** (Shobhabazar) | lime white with a red oxide foot 0.6 m high (150, 62, 42) 25%; ochre (204, 156, 88) 20%; rose-red (182, 84, 66) 15%; cream (218, 200, 160) 15%; washed indigo (142, 158, 178) 10%; leaf sage (152, 168, 132) 15% | cream-white (222, 212, 190) | bottle green 60%; indigo (52, 74, 104) 20%; oxide brown (108, 52, 38) 20% | black-green | brick on edge (150, 84, 64) |
| **D2. Clay lanes** (Kumortuli) | clay (176, 146, 112) 30%; lime white 25%; brick 25%; sage and indigo 20% | same as wall | raw teak, bamboo (172, 140, 90) | dark iron | river-grey stone (138, 132, 122) |
| **D3. Riverside** (Bagbazar) | warehouse brick (148, 74, 56) 50%; cream 30%; ochre 20% | sandstone (188, 172, 142) | bottle green | painted grey (120, 126, 124) | worn sandstone (166, 152, 128) |
| **D4. Books street** (College Street) | cream 40%; brick 30%; rose 15%; straw 15% | lime white | bookstall green (40, 84, 58) | same green | grey sandstone |
| **Plain city outside the places** | cream 30%, straw 20%, lime white 15%, brick 15%, ochre 10%, sage 10% | wall colour +8% | green, brown | galvanised grey | asphalt |

Lime white walls, a red oxide foot and green shutters together are the strongest signature in the Shobhabazar photos [P]: use them on the mansion itself.

**Accents, 8% of a street at most:** marigold (226, 140, 36), taxi yellow (232, 184, 48), vermilion enamel (178, 48, 38), school navy (38, 59, 103), white cotton (218, 214, 204).

## 4. Restored heritage houses

**The word is restored, not new.** Edges are true again, but hand made. 70% of kept fronts are sound, 22% softly worn, 8% under repair behind neat bamboo and jute cloth. No peeling, exposed core brick, black algae or saplings in walls. Age shows in a hollowed step, wavy old glass, patched teak, a polished handle, paint gone chalky on the sunny side.

### 4.1 Materials every builder must use

New ids go in a new file `Tools/Art/surfaces_renew.json`. The set named is an existing base texture. "Relief" is real displacement, used within 12 m of the camera.

| Surface id | Base set | Colour | Roughness | Metallic | Clear coat / its roughness | Relief | Notes |
|---|---|---|---:|---:|---|---:|---|
| `renew_lime_*` (one for each wall colour in section 3) | `scan_yellow_plaster`, detail strength 0.35 | section 3 | 0.86-0.92 | 0 | none | 1.5 mm | Trowel waves 0.4-0.8 m wide. Streaks 0.08, GroundSplash 0.06, MacroVariation 0.07 |
| `renew_stucco_trim` | `scan_white_plaster_rough_01` | (222, 212, 190) | 0.80 | 0 | none | 1 mm | Mouldings keep 3-5 mm rounded edges. Streaks 0.12 under drips only |
| `renew_brick_front` | `scan_brick_wall_006` | (150, 66, 50) | 0.82 | 0 | none | 4 mm | Thin old brick 230 x 50 mm, lime joint (186, 172, 148) 6 mm |
| `renew_shutter_green` and other paints | `shutter_paint`, chips off | section 3 | 0.38 | 0 | 0.35 / 0.22 | none | Brush lines along the grain |
| `renew_teak_oiled` | teak | (112, 68, 40) | 0.42 | 0 | 0.25 / 0.18 | 0.5 mm | Shop fronts, tram, benches |
| `renew_iron_paint` | plain | (30, 42, 36) | 0.45 | 0 | 0.5 / 0.20 | none | Painted iron is not metallic. Edges polished by hands: metallic 1, roughness 0.30, (132, 128, 122) |
| `renew_oxide_floor` | plain with fine noise | (128, 40, 32), black border (34, 30, 28) | 0.34 dry, worn paths 0.42 | 0 | none by default; only the waxed floor of a rich hall or shop: 0.35 / 0.18 | none | Red oxide floors, ledge tops and steps. The most Kolkata surface there is: show it in every open doorway |
| `renew_terracotta` | cement render | (164, 88, 60) | 0.78 | 0 | none | 3 mm | Panels, finials, tower fins |
| `renew_marble_white` | marble | (216, 212, 204) | 0.24 | 0 | none | none | Thresholds, a few court floors |
| `renew_sandstone_flag` | `scan_concrete_pavement_02`, recoloured | (150, 142, 128) | 0.74 dry; wet value only from table 5.2 | 0 | none | 3 mm | Flags 600 x 400 mm, joints 5 mm |
| `renew_glass_old` | clear glass | (226, 232, 226) | 0.04 | 0 | - | none | Normal waves 0.02 over 0.3 m. Index of refraction 1.5, thickness 4 mm. Beyond 15 m an opaque glass card with a room picture behind it |
| `renew_fanlight_*` | glass | red (170, 34, 30), amber (226, 150, 40), leaf (54, 122, 62), cobalt (40, 66, 150) | 0.06 | 0 | - | none | Lit from inside at night, 12 cd/m² |
| `renew_brass_hand` | brass | (178, 138, 72) | 0.28 | 1 | none | none | Handles, name plates, tram controls |

| `renew_horn_plate` | teak detail, colour replaced | (46, 36, 30), lighter grain (92, 72, 52) | 0.42 | 0 | 0.5 / 0.14 | 0.5 mm | Horn-plate of section 1. Fine growth lines 2-4 mm apart |
| `renew_terrazzo` | plain with chips | (176, 168, 150), chips (96, 88, 78) and (150, 84, 64) 3-9 mm | 0.30 | 0 | none | none | Stairs and shop floors of the 1950s-80s flats |

**Displacement rule.** Full to 8 m, fading to nothing at 12 m. Only on meshes with welded, softly shaded edges; an edge mask 20 mm wide brings it to zero at corners, seams and UV borders, or the mesh will crack open. Everything else uses the normal map.

**Facade shader, inside the 84 tiles only.** Add one scalar `Renew` (0 or 1) to the city wall material. With `Renew` = 1: `Age` x 0.28; `Dirt` x 0.25; `Broken` = 0; `RunOff` stays only under sills and pipes at 0.3; the colour multiplier `lerp(1, 0.72, Wet)` stays. `Shut` for old houses falls from 0.55 to 0.35 by day.

### 4.2 Parts

| Part | Build it like this |
|---|---|
| **Storeys** | Ground 4.2-4.6 m, first floor 4.2, second 3.6. Raise mapped heights in the overlay if the raster says less than 3.3 m a floor |
| **Windows** | Opening 1.1 x 2.4 m, reveal 0.22 m. Two leaves of louvres, slats 45 mm at 18 mm pitch, tilted 35° by a centre rod. 40% open, 35% half open, 25% shut by day. Fanlight above, coloured in one house out of three |
| **Balcony** | Cast iron, 0.75 m deep, rail 1.0 m, brackets every 1.2 m, teak or red oxide floor, shadow gap 15 mm at the wall. At least four rail patterns; one pattern for each house |
| **Cornice** | Projects 0.45 m, height 0.55 m, dentils 90 mm, drip groove, lead or zinc flashing on top. Mitred corners. It must throw a real shadow |
| **Ledge (rowak)** | 0.45 m high, 0.6 m deep, red oxide top. Always used: an old man, a cat, a school bag, a chess game |
| **Door** | Paired teak, 1.5 x 2.6 m, brass ring, worn marble sill, open in one house out of five to a dark hall with a lit court beyond |
| **Services** | Rain pipes in cast iron, painted wall colour. AC units only on roofs or side lanes, in louvred boxes. Meter in a recessed cupboard. No dish aerials on a front |
| **Roof** | Potted plants on every third house, washing lines, one steel tank in a lime-washed box, solar tiles of terracotta tone (118, 64, 50), roughness 0.30, on pavilion roofs |

### 4.3 Night light on fronts

Warm, low and from hidden places. 2700 K = (255, 169, 87) in sRGB. A graded house gets: a strip on top of the first-floor cornice grazing upward, about 4 W and 350 lm for each metre, off after 23:00; one lantern at the door, 600 lm, 2200-2700 K; rooms at 3-12 cd/m² with curtains. **Set the light by lux on the wall, then read the luminance** (luminance = lux x reflectance / 3.14). Ordinary house 15-25 lux; mansion 40; landmark 50-65. At 60 lux the secretariat's red brick (reflectance 0.11) reads 2 cd/m² and its cream columns (0.64) read 12: that contrast is the beauty of it, do not even it out. Nothing above 14. Shadows must remain: light grazes, it does not fill. No coloured façade light, no moving light.

## 5. Streets

### 5.1 Section by street type (carriageway widths are from the map [M])

| Street | Map carriageway | Make it |
|---|---:|---|
| Chowringhee Road | 8.5 m each way | Asphalt; footpath 4.5 m under trees; planted median 1.2 m; cycle strip 2 m, laterite red (142, 82, 62) |
| Lenin Sarani, S N Banerjee Road | 7.2 m | One traffic lane, one tram pair on Lenin Sarani; footpath 3.5 m plus arcade |
| Secretariat front road | 7.2 m, gap to fronts 16 m | Trams, buses and walkers only; granite setts; no kerb, line of posts |
| Raja Nabakrishna Street | 4.0-7.0 m | Shared street, walking speed; brick on edge; drain slot at one side |
| Lane beside Banamali Sarkar Street | 3.2-5.0 m | Shared; stone slabs with a central run 0.4 m wide; clay carts |
| College Street | 5.0-6.4 m | Tram and bus, one lane. Full section needs 15 m between fronts (6.4 road, two paths of 2.5, two rows of stalls of 1.8). Where the map gives less, stalls on one side only (12.2 m), then shop fronts only |

**Never widen.** Every section above is a wish. The builder measures the gap between mapped outlines at each 10 m and drops items in this order: median, cycle strip, second row of trees, stalls. No footprint is cut.

**Clean ground rule.** In the four places there is no bare earth or lawn between houses. Any leftover land is a paved court, a tree pit or somebody's garden with an edge. Every building has a plinth 0.45-0.6 m high and a 0.3 m drain strip, so nothing floats on grass.

### 5.2 Ground values

| Surface | Colour | Roughness dry / damp / wet | Other |
|---|---|---|---|
| Asphalt, fine | (74, 73, 71) | 0.86 / 0.55 / 0.12 in hollows | Crown 2%. Patches at most 1 in 60 m. No oil stains |
| Granite setts 100 x 100 mm | (128, 122, 114), ±10 between stones | 0.70 / 0.45 / 0.14 | Joints 8 mm sand (150, 138, 116). Relief 8 mm |
| Sandstone flags | section 4.1 | 0.74 / 0.45 / 0.18 | One in 25 replaced and slightly paler |
| Brick on edge | (150, 84, 64) | 0.82 / 0.52 / 0.22 | Herringbone, relief 4 mm |
| Kerb | granite (140, 136, 128) | 0.68 / 0.4 / 0.18 | 150 mm high, 120 wide, corner radius 20 mm. **No black-and-white paint** except 10 m at crossings, edges crisp. Cobalt-and-white posts and low cast railings at main crossings in A and B |
| Tactile strip | (196, 160, 72) | 0.80 | 400 mm wide, truthfully laid to crossings and stops |
| Tram rail | (120, 118, 114), polished head (176, 174, 170) | head 0.22, side 0.6, metallic 1 | Gauge 1,435 mm [D]. Head 60 mm, groove 35 mm wide and 30 deep. Real geometry or displacement, never a painted line |
| Tram bed | setts on streets; **grass track** on the Maidan and at the terminus lawn | - | Grass (88, 108, 56), 40 mm high, 0.6 m each side of the rails |

**Wires.** Power and data are under the street. What stays overhead: nothing over a carriageway in A and B; two slim lines at most in a North Kolkata lane; the old tram poles stay as lamp posts. Trams use still-glass packs and drop a short collector on a charging rail at stops.

**Street furniture**, all black-green iron, teak and cast stone: post-top lamp 4.5 m, avenue lamp 8 m on restored tram poles, bench 1.8 m, bin with lid, bottle-filling tap, bicycle hoop, tree grille 1.5 x 1.5 m, metro entrance (5.2), bookstall, tea stall, kiosk.

**Metro entrance** [N design]: a low lime-concrete wall, 7 x 3.2 m, 2.6 m high canopy of teak ribs and clear glass on four iron columns whose feet copy an old balcony bracket. White circle sign with a black wave line, 0.6 m. Stairs lit 3000 K at 60 lux. Mapped entrances are used where they are [M]: six around Esplanade, three at Shobhabazar.

### 5.3 Signs

- Bengali first and larger (100%), English below (60%). Hindi or Urdu where the street would have it.
- Enamel street plates: cobalt (32, 58, 118), cream letters (222, 214, 196), 900 x 260 mm, roughness 0.20, clear coat 0.8 / 0.08.
- Shop boards: hand-painted, cut brass or teak letters, or one line of warm neon. Height 0.4-0.9 m, one blade sign each. Every shop differs: age, letter style, material. Old boards are kept beside new ones. One in six is modern: plain metal, a small screen under 80 cd/m², a paper poster in a frame. No printed vinyl, no light box brighter than 80 cd/m².
- Real, kept: এসপ্ল্যানেড *Esplanade*; ধর্মতলা *Dharmatala*; লালদিঘি *Lal Dighi*; ময়দান *Maidan*; শোভাবাজার *Shobhabazar*; কুমোরটুলি *Kumortuli*; বাগবাজার *Bagbazar*; কলেজ স্ট্রিট *College Street*; নিউ মার্কেট *New Market*.
- Invented, each still to pass the name filter and a Bengali reader:

| Bengali | English | Use |
|---|---|---|
| লালদিঘি সচিবালয় | Lal Dighi Secretariat | Landmark B |
| গম্বুজ ডাকঘর | The Domed Post House | Post office |
| দীপান্তর ভবন | Dipantar House | Domed corner store |
| পথরেল | Pathrail | Tram operator |
| পাতাল পথ | Patal Path | Metro |
| রোদ্দুর কেবিন | Roddur Cabin | Tea room |
| শালিক ঘড়িঘর | Shalik Clock House | Watch mender |
| টুনটুনি খাতা-কলম | Tuntuni Paper & Pens | Stationer |
| নোঙর নৌকাঘাট | Nongor Boat Stage | Ferry stage |

Text is typeset by the game (Hind Siliguri, plus display faces under the Open Font Licence). Never in Blender, which breaks joined Bengali letters.

## 6. Gate energy in the city

**One family look.** Still-glass is a cast glass rod or bead, 12-40 mm thick, in an iron or brass holder. By day it reads as dark bottle glass with a pale thread. At night the thread glows and the glass around it carries a little of the light. The city around it is warm; the teal is a detail you find.

`M_PW_StillGlass`: colour (22, 40, 40), roughness 0.08, clear coat 1.0 / 0.04, metallic 0. Threads 2-4 mm in small things; in the large devices below, 12-20 mm bands, because a 4 mm line is thinner than half a pixel at 10 m. Luminance of the thread: 1,500 cd/m² by day (seen in shade, gone in sun), 60 at dusk, 25 at night; the glass round it carries 15% of that. Breath: ±8% over 6 s, each device with its own phase. **Reduced motion: no breath, steady at the mean.** Never faster than 0.5 Hz.

| Where | Day | Night | Real light it casts |
|---|---|---|---|
| **Street lamp** | A 180 mm rod in the lamp neck | Lamp itself warm 2700 K; the rod shows one teal thread | Warm only, and **aimed down with a street light profile (IES)**; a bare point light of the same lumens gives less than a quarter of this. Avenue lamp 14,000 lm, every 28 m, 8 m high: average 18 lux over a 12 m wide strip if 45% of the light lands there. Post-top 2,400 lm, every 18 m: average 10 lux over 6 m. Lowest point at least 0.3 of the average. Measure in a test street |
| **Tram** | Glass strip 40 mm x 1.2 m behind the driver's window; bead at each door | Strip shows charge as bars, so shape speaks | None |
| **Charging stop** | Brass rail, 6 m, in the platform edge | A thread runs along it for 4 s while a tram charges, once | One soft light, 40 lm, 1.5 m radius |
| **Tank, ponds** | Nothing visible: clear water | Row of beads 0.6 m under the surface at the filter mouth only, 8 m long, 6 cd/m² | None |
| **River** | Buoys with a glass ring | Lights of the ferry stage; ring at 15 cd/m² | None |
| **Trees** | None glow. Clean soil water, so crowns are full | A bead in one tree grille out of twelve: the soil gauge | None |
| **Houses** | Slow lime looks like lime | One bead on the meter cupboard | None |
| **Gate tower, Maidan** | Rift seen in the slit, in shade | See below | Fog and ground near it |
| **Safety marks** | Cast-iron disc 0.4 m in the pavement every 60 m within 600 m of a Gate: a wave broken by a bar, with an arrow away from it | Thin white edge light, 5 cd/m²; **teal only when an alert is on** | None |

**One readable device in each place.** The table above is the background. These four are what the eye finds; each is 0.4-1.2 m, stands in shade by day, and says by its form what it does.

| Place | Device | Build |
|---|---|---|
| A | **Charging pillar** at the tram terminus | Iron and teak post 2.6 m high. Glass cylinder 0.30 m wide, 0.90 m tall, at eye height, seven stacked bands that fill from below as the pack charges. Horn-plate cowl. Beside it the first glass case: a cleaned shell 1.1 m long |
| B | **Filter house** at the south-west corner of the tank | Pavilion 3 x 3 m of lime and iron, open sides. Basin 1.2 m wide where water falls through a bed of beads: murky in, clear out. Light only under water. A child can see how it works |
| C | **Listening post** on the public side of the tower | Brass horn and glass column 0.35 x 1.0 m whose bands move with the low note of the rift. Second glass case with a shell of 2.0 m, crew names on the wall, a tea counter. Working yard behind the hedge: decontamination tent, covered residue crates, hoist, crew in work clothes |
| D | **Clay-water settling jar** in the lane; **ferry pack** at Bagbazar | Terracotta and glass jar 0.8 m wide, 1.0 m high, clay sinking in slow layers. Ferry pack: 0.5 x 0.9 m glass block in an iron cage at the stern, horn-plate fender. Third glass case, a shell of 0.7 m, in the ferry waiting room |

**The tower at the Maidan** (22.5565, 88.3480; rank C, contained, about 133 m [E]; nearest building 57 m, road 132 m, tram 207 m [M]). It is the one large energy sight.
- Shells: raw lime-concrete (142, 136, 124), roughness 0.85; collars red oxide steel (116, 56, 42), clear coat 0.3 / 0.25; crown of four rings; two warm crew windows on each lift.
- Rift core 6,000 cd/m² by day, 300 at blue hour, 45 at night. Veins branching over its shards 1,800 / 60 / 14. Violet only in the deepest 10% of the slit. One movement up the slit every 9 s, light change under 25%.
- **The street hangs in the slit** (city plan 6.1): eight pieces, 2-6 m each: brick wall strip, slab with balcony, stair flight, pipe run, shutter, window bay, blank sign, tram pole. They repeat at wrong angles between 20 and 95 m and drift under 0.3 m in 20 s; still in reduced motion. Ordinary dull materials, lit from behind by the rift. This is the strangest thing in the city and needs no extra glow.
- Local fog card in the slit: extinction 0.02 / m, scattering colour (0.45, 0.85, 0.80), radius 14 m. No beam into the sky, no ring, no halo wider than the tower.
- Cordon: hedge and low iron rail in place of barbed wire and concrete blocks on the public side, then a clear strip of mown grass, then the working fence. No soldiers, no weapons, no fighting. A reading bench and a listening post for visitors.
- **The fort is not shown.** Keep every camera on this side of the tree line. Closed ground stays trees and sky, with no wall, gate or label pointing at it.

## 7. Trees, grass, water

| Species | Where | Spacing | Season note |
|---|---|---|---|
| Rain tree, 14-18 m, crown 18-22 m | Maidan roads, Chowringhee | 14 m | Leaflets fold at dusk |
| Banyan | Tank corners, ghat, tram terminus: one at a time | single | Kept old trees with a round lime bench |
| Krishnachura | Red accent, one in eight | 12 m | Flowers April to June only. **No red crowns in the February pictures** |
| Radhachura, neem, chhatim (new) | A, D streets | 9-10 m | Chhatim scent in October |
| Debdaru, tall and narrow (new) | Secretariat road, College Street | 6 m | Evergreen, fits footpaths |
| Coconut | Riverside, courts | groups of 3 | - |

Leaves: colour (62, 88, 40), new leaves (108, 128, 56), roughness 0.55, translucency (96, 128, 40) at 0.45. The present leaves are too big and flat: at 3 m a rain tree must show leaflets 2-4 cm long. Trunks are clean to 3 m, with one lime-white band 1 m high (212, 206, 190) on street trees.

Grass on the Maidan: base (92, 108, 54), dry tips (150, 142, 84), worn paths (158, 126, 88). Height 30-60 mm, taller 150 mm round trees. Winter mix 35% dry. Real blades to 25 m, then colour only. Desire paths, cricket creases, a few goats, no tyre mud.

| Water | Colour deep / shallow | Clear to | Roughness | Waves | Reflection |
|---|---|---:|---:|---|---|
| **Lal Dighi**, 170 x 123 m, 20,203 m² [M] | (30, 50, 40) / (96, 112, 82) | 1.2 m | 0.03 calm, 0.08 breeze | 5 mm | The one planar reflection of place B; Lumen otherwise |
| Maidan ponds, 76 x 113 and 166 x 84 m [M] | (38, 56, 40) / (104, 112, 74) | 0.8 m | 0.04 | 8 mm | Planar only for view 9 |
| College tank, 104 x 101 m [M] | as Lal Dighi | 1.2 m | 0.04 | 5 mm | Lumen |
| **Hooghly** | (94, 84, 62) / (134, 116, 82) | 0.25 m | 0.06-0.16 | 60 mm, long swell, eddies at the steps | Lumen and screen reflections |

One planar reflection at a time. If the project switch costs too much everywhere (`GRAPHICS_TARGETS.md` rule 2), report the cost to the owner first; only then fall back to Lumen with roughness 0.03.

Tank edge: three sandstone steps, 0.15 x 0.40 m, a 1.1 m iron rail with 0.9 m gaps at two landing stages, lilies in two corners (6% of the surface), a few egrets. No fountain show.

## 8. Three models that must be right

The map outline wins for plan and place. The documented figure wins for total height. **Raster heights are too low for tall-storeyed buildings** (the column reads 31 m instead of 48), so where a photo disagrees, the photo wins. A builder makes a grey block model first, sets it beside the photos from the same angle, and gets the silhouette accepted before carving any detail.

### 8.1 Old secretariat, "Lal Dighi Secretariat" (t26_23 `580dd6c6a722`)

| Item | Value | From |
|---|---|---|
| Outline | South front 222.0 m on bearing 291°, facing 201°. West side 54.2 m, north 213.9 m, east 42.0 + 42.4 m. Four open courts | [M] |
| Front length in the reference | 150 m. **Unresolved conflict**: it may mean the older central block. Do not invent wings to explain it. Build the grey block at the mapped length and count bays from a straight photo | [D] |
| Centre | Projecting veranda about 39 m long with Ionic columns about 9.75 m tall; the history books give 128 ft and 32 ft. Pediment above | [D], cited by the critique, not checked at the source |
| Height to top of parapet | 20.5 m in the raster, probably low. With 9.75 m columns on a ground storey, allow 22-24 m | [M], [E] |
| Fronts seen in photos | Red-painted brick with cream arches, keystones and string courses; round-arched verandas with white cast-iron balustrades of scrollwork; leafy capitals on the upper storey; deep bracketed cornice; dark hipped roofs with dormers on the pavilions | [P] |
| Bay | 3.6 m wide, arch 2.4 m wide, reveal 0.45 m | [E] |
| Skyline | Balustrade between pavilions; figure groups 2.6 m tall | [E] |
| Colours | Brick paint (150, 58, 48), roughness 0.80; dressings (222, 208, 176); shutters (30, 64, 48); iron white (214, 210, 198) | [P] |

**No straight photo of this front is on the PC.** The `x_mahakaran_front` folder is empty. This is the most wanted picture of all.
**Figures on the parapet are changed on purpose:** original groups of a scholar, a mason, a weaver and a boatwoman, robes and tools only, seen from 25 m or more. Not the real statues. No emblem and no flag; the panel in the pediment is a plain sheaf and river pattern.
**New:** courts roofed with thin glass at cornice level, never seen from the square; tram and walkers in front. **Gate-made:** slow lime in the joints, nothing that glows on the front.

### 8.2 Domed post office, "The Domed Post House" (t25_23 `7ad93f04f9aa`)

| Item | Value | From |
|---|---|---|
| Outline | 94 x 84 m. Rounded corner at the **south-east**, about 16 m radius, turning through 100°. East side 52.8 m, north 60.1 m, south-west side 71 m | [M] |
| Top of the finial | 67 m, "over 220 ft" | [D] |
| Shape above the parapet, as parts of the dome's width W | Plain stepped ring 0.20 W; drum 0.45 W; dome 0.55 W; small cap and finial 0.24 W. **There is no tall lantern** | [P] |
| Stack that follows | W = 29 m. Parapet 25; ring to 31; drum to 44; dome to 60; cap and finial to 67. The raster's 16.5 m body is too low: people beside the columns show them about 16 m tall | [P] |
| Drum | Round-arched windows between paired pilasters, 20 bays; strong bracketed cornice wider than the dome by 8% | [P] |
| Colonnade | Tall Corinthian columns, plain shafts 1.4 m thick, six wide steps of dark stone; behind them windows nearly the full height with white louvres | [P] |
| Corners | A solid square pylon at each end of the curve, banded, with its own cornice, 3-4 m above the parapet | [P] |
| Clock | Round black-and-white dial of about 2.6 m in a white box hung out from the parapet, to the right of the dome's axis | [P] |
| Colour | Lime white (220, 212, 194); dome (212, 208, 196), roughness 0.70, 24 raised ribs | [P] |

**Kept:** the colonnade as a public walk, iron fence taken away. **New:** counters, a reading room, parcel lockers in teak. **Gate-made:** two lamp necks at the steps. At night graze the columns, as the city already does for its festivals; leave the dome at a third of their brightness.

### 8.3 The column (Shaheed Minar, t26_25 `f2117ccbfeb6`)

48 m high [D]. Base outline 10.2 x 13.1 m with an annexe [M]; the annexe goes. From the photos [P]:

| Part | Height |
|---|---|
| Two plain steps, 13 m square | 0 to 1.6 m |
| Base in the Egyptian manner: walls lean in about 6°, one round wreath panel 2 m wide on each face, small brackets, wide hollow cornice | 1.6 to 11 m |
| Fluted shaft, 4.6 m thick at the foot, 3.9 m at the top, 20 broad flutes, small slit windows | 11 to 37.5 m |
| Lower balcony on a flared ring, thin iron rail, 5 m wide | 37.5 m |
| Narrower stage with blind niches, 3.2 m thick | 37.5 to 42.8 m |
| Upper balcony, 3.9 m wide, then a short fluted stage | 42.8 to 45.8 m |
| Ribbed dome cap, **dark oxide red** (92, 40, 34), short finial | 45.8 to 48 m |

Lime white (220, 214, 198), roughness 0.82. Leave the wreath panel without words. Low lamps in the grass ring, 50 lux at the base fading upward. No energy device on it or within 25 m.

### 8.4 Second rank, at 30 m quality

| Building | Fixed by the map [M] | Seen in photos [P], sizes [E] |
|---|---|---|
| **Domed corner store**, Dipantar House, t26_25 `6bcdc6404e5e` | 118 x 53 m; west front 39.3 m on Chowringhee; **south front 91 m on S. N. Banerjee Road**, the long street front; the north edge, 110.7 m, has no street. The round clock corner is at the **south-west** (22.56351, 88.35140); a smaller bay stands at the north-west (22.56395, 88.35145). 18.5 m to parapet. *(Corrected 2027-01-01 from outline, street lines and photos; before, this row said north-west and north front.)* | Cream front. Round corner bay carrying an open belfry stage and a **gilded dome with clock dials and a ball**, top about 34 m. Two smaller gilded domes at the far ends of the fronts, top about 26 m. Pediments between, arcaded loggia on the top floor, reddish stone ground floor. Gilding (176, 134, 58), metallic 1, roughness 0.38: no mirror shine. New name, new crest |
| **Curved mansions**, t26_25 `dcea0ecc6c77` | 56 x 55 m, 22.56649, 88.34891. **The coordinate in `landmarks.md` row 16 (22.5655, 88.3505) points to the wrong building.** The outline here, 141 points, already holds the curved bays | White, with an ochre arcaded ground floor (196, 156, 84). Central round tower of six balconied floors under a ribbed dome, top about 36 m, two shorter turrets beside it; wings step down to 20 m and end in small domed bays. Raster 26 m is only an average |
| **New Market**, t27_26 `fda5d77f5db7` | 186 x 160 m; west side 186.3 m; 12 m to eaves | Red brick (146, 56, 46); stepped gables with small arched openings; brick piers topped by pale stone spikes about 3 m tall; wide low white arches with **green louvred hoods** (42, 104, 74). Clock tower not seen in any photo here: position and size are from memory, **confirm before modelling.** The map also has a loose 58 m² block, `1e5acad0cba7`, in front: check and hide |
| **Arcade fronts of Chowringhee** | outlines as mapped | Kit pieces with 4.2 m arcade bays |

## 9. The four places

### A. Dharmatala and Esplanade

| Old and kept | New | Gate-made |
|---|---|---|
| Domed corner store, curved mansions, arcades, New Market and its clock, the mosque, tram loop with its old shelter, wide sky | Terminus lawn with grass track, metro entrances, buses under solar canopies, planted median, roof cafés, one slim tower far behind | Tram packs and the charging rail; lamp necks; pavement discs that point away from the Maidan Gate |

The bus sheds west of the terminus become three timber-and-glass canopies, 42 x 9 m, 4.6 m high. The mapped rail through the lawn is tagged disused [M]: in 2042 it runs again.
**Life:** office crowd, book and fruit sellers in marked 1.8 m bays, shoe mender, students, a tram every three game minutes.

### B. Mahakaran, Lal Dighi and the post office

| Old and kept | New | Gate-made |
|---|---|---|
| Secretariat, post office, tank, church, cream banks around the square | Car-free north side, clear water with steps, metro entrance, debdaru row, glass courts out of sight, 53 m block south of the tank reclad in lime and planted | Settling beads at the filter mouth; charging rail; nothing on the landmark fronts |

`193170cb2503`, 90 x 46 m and 52.5 m high [M], stands behind anyone looking north and above anyone looking south. Give it 14 m deep planted terraces and a cream skin so it recedes. Trams circle the tank again on the mapped disused loop.
**Life:** clerks with tiffin, chess by the rail, a boat with two gardeners cutting lilies, pigeons, typists' stalls now doing forms for everyone.

### C. The Maidan

| Old and kept | New | Gate-made |
|---|---|---|
| Open grass, the column, tram line under trees, club tents, ponds, goats and horses | Laterite paths, clear ponds, garden skyline along Chowringhee, shade pavilions no higher than 4 m | The tower and its quiet yard; grass-track tram; discs |

The eastern skyline is a comb, not a wall: old cornices 18-26 m, then trees above, then three separate slim towers with at least 200 m of sky between them. The tower at the Gate stays darker and rougher than all of them.
**Life:** dawn runners, cricket, kite flyers, lovers on benches, a drawing class, crews drinking tea. No fighting, no soldiers.

### D. North Kolkata

| Place | Old and kept | New | Gate-made |
|---|---|---|---|
| **Shobhabazar**, Raja Nabakrishna Street | Mansion with pillared court, ledges, louvres, small shops in the plinth | Shared brick street, metro at 90 m, roof rooms, library in one wing | Slow lime; bead on meters |
| **Kumortuli** | Clay workshops, bamboo racks, straw frames, river clay in heaps | Stone lane, rain shades of cloth and bamboo, skylights, a hand lift to the river | Settling tank for clay water, one row of beads |
| **Bagbazar riverside** | Steps, brick warehouses, old rail line, ferry | Walk of 9 m under trees, electric ferry, reading room in a warehouse | Ferry pack; ring on the buoys |
| **College Street** (if time allows) | Green stalls, tank, colonnades (institutions renamed) | Shade sails, tram, wider path | Lamp necks |

The mansion uses plot t29_18 `6b545011c1dd`, 54.7 x 30.1 m [M]; the raster height of 3.0 m is wrong, use 13.4 m [E]. Front to the street 30.1 m, facing 202°: tall plain columns 8.2 m, gate arch 3.4 x 5.0 m, lime white walls, red oxide foot, green shutters, a band of small red-painted arches under the eaves. The court behind has wings of rose-red and a hall of five lobed arches [P]. Invented family. The court hall is seen from the gate, empty and clean, with no worship shown.
In Kumortuli show only unfinished work: straw bodies without heads, hands, horses, wheels, birds, lamp stands, pots. No finished deity and no face of one, no close-up. Artisans are named, skilled people, not background.

## 10. People and traffic

Budget for all views: 12 full, 40 simple, 150 far people; 40 moving and 150 parked vehicles; the game's own limit.

| | A | B | C | D |
|---|---:|---:|---:|---:|
| People in view, weekday 10:00 | 90 | 60 | 70 across the grass | 25 in a lane |
| At 07:00 / 13:00 / 18:30 / 22:30, share | 35 / 80 / 120 / 25% | 25 / 110 / 60 / 10% | 90 / 30 / 130 / 10% | 60 / 50 / 110 / 25% |
| Moving vehicles in view | 14 | 5 | 6 | 1-2 |

- **Everyone does something:** 25% stand or sit in twos and threes, 15% carry, 8% are over seventy, 8% are children with an adult, some use wheelchairs or canes. Clothes: cotton saris, kurtas, shirts, school navy, work jackets; a third in white or undyed cotton; accents from section 3; no uniform look, no revealing or comic dress.
- **Vehicles:** yellow taxi, clear coat 1.0 / 0.05, 30% of cars; quiet cream-and-red buses; trams; three-wheelers in cream and green; cargo cycles. Hand-pulled rickshaws are parked at a small museum stand only. Paint roughness under the coat 0.40. Light dust 5%, no dents.
- **Night drive lights:** head 12,000 cd each, 4000 K, low; tail 40 cd/m² red. Motion blur 0.25 on vehicles only; off when the option is off.
- **Particles, few and local:** tea steam (22 sprites, 8 m), dust in sun shafts (dawn, 60 in 10 m), leaf fall (6 in 20 m), river mist, rain and splashes, one incense thread at a doorway. Each ends at 40 m. None carries teal outside the tower slit.
- **Sound to match:** tram bell and hum, crows, koel, cups, a radio, ferry horn; the tower's low note only within 250 m.

## 11. Light looks

### 11.1 Fix the measuring first

1. **Emissive.** All cd/m² here are luminance. Teal's own luminance factor is 0.50 and violet's 0.16, so the RGB multiplier is the wanted value divided by that factor. 1,500 cd/m² of teal needs a multiplier of 3,000.
2. **Exposure.** Acceptance pictures use a fixed EV100: the middle of the range in the table **minus** the bias (a positive bias brightens). Noon: 13.8 + 0.5 = 14.3. Play uses the range with automatic exposure.
3. **Local exposure** stays as in today's sky code (highlights 0.75, shadows 0.80) for both.
4. **Calibration scene**, before any look is judged: a grey card (118, 118, 118), a white card (224, 220, 212), a red card (150, 58, 48) and a chrome ball at each camera. Noon sun as in the code, 105,000 lux before the air. The grey card must stay grey within 6 bytes between channels at noon; under other looks it may drift the way the light does.
5. **White temperature** uses White Balance mode, where a **higher number makes the picture warmer** (the opposite of a lamp's label).
6. **Fog.** The density numbers are starting settings. What must be true is the light that survives over 556 m (view 8 to the column): dawn 0.35-0.50, golden 0.55-0.65, noon 0.70-0.80, night 0.60-0.70, monsoon 0.35-0.45. With the engine's usual formula (from memory, half-value every 10 / density metres) the table gives 0.46, 0.63, 0.76, 0.68, 0.43. Measure and adjust. "Haze light" is the property Fog Inscattering Luminance.

### 11.2 The looks


Sun figures come from the project's own sun formula [M]. One look per picture; blend 40 game minutes between looks. Lumen, volumetric fog and the live sky stay on. Occlusion maps 1.0; no extra screen darkening beyond 0.4 intensity, 60 cm radius.

| Look | When | Exposure min-max EV100 | Bias | White temp | Saturation | Contrast | Fog density / height falloff | Volumetric distance, albedo | Haze light (R, G, B cd/m²) |
|---|---|---|---:|---:|---:|---:|---|---|---|
| **Dawn** | 2 Feb 06:50, sun 6.5° at 112° | 9.5-11.5 | +0.2 | 6300 | 0.98 | 1.00 | 0.020 / 0.35 | 120 m, 0.95 | 900, 760, 640 |
| **Morning** | 2 Feb 08:00-10:30, sun 21-46° | 12.0-13.5 | -0.2 | 6500 | 1.02 | 1.04 | 0.010 / 0.15 | 150 m, 0.92 | 2300, 2350, 2350 |
| **Noon** | 2 Feb 12:15, sun 50° at 189° | 13.3-14.3 | -0.5 | 6500 | 1.02 | 1.06 | 0.007 / 0.12 | 150 m, 0.90 | 3500, 3750, 3950 |
| **Golden** | 2 Feb 15:30-17:10, sun 23° to 2.4° | 11.0-12.5, then 9.5-11.0 | -0.1 | 6800 | 1.00 | 1.04 | 0.012 / 0.20 | 150 m, 0.93 | 1300, 1000, 760 |
| **Blue hour** | 2 Feb 17:45, sun -5.3° | 5.0-6.5 | 0 | 6500 | 1.00 | 1.02 | 0.014 / 0.20 | 150 m, 0.93 | 1.6, 1.9, 3.0 |
| **River sunset** | 2 Jun 18:05, sun 1.8° at 293° | 9.0-10.5 | 0 | 6900 | 1.00 | 1.02 | 0.014 / 0.25 | 150 m, 0.94 | 260, 190, 140 |
| **Night** | 19:15 | 3.3-4.8 | -0.2 | 6300 | 0.98 | 1.03 | 0.010 / 0.20 | 120 m, 0.90 | 0.16, 0.13, 0.10 |
| **Monsoon day** | July, overcast | 10.5-12.0 | 0 | 6700 | 0.96 | 0.98 | 0.022 / 0.10 | 100 m, 0.97 | 900, 960, 960 |
| **Monsoon evening** | 19 Jul 18:45, sun -5.5° | 4.3-5.8 | 0 | 6500 | 1.02 | 1.00 | 0.024 / 0.10 | 90 m, 0.97 | 1.2, 1.3, 1.6 |

**Lift, gamma, gain on top:**

| Look | Shadows (gain on shadows) | Highlights | Bloom / vignette |
|---|---|---|---|
| Dawn, golden | (0.97, 0.99, 1.04) | (1.03, 1.00, 0.95) | 0.35 / 0.15 |
| Morning, noon | (1.00, 1.00, 1.01) | (1.01, 1.00, 0.98) | 0.20 / 0.10 |
| Blue hour, night | (0.95, 0.99, 1.06) | (1.04, 1.00, 0.93) | 0.45 / 0.20 |
| Monsoon | (0.97, 1.00, 1.02) | (1.00, 1.00, 1.00) | 0.35 / 0.15 |

- **Checks in numbers**, at the fixed exposure of 11.1. Noon: sunlit cream wall reads 190-215 in the final picture, never 255; open shade 70-105. Night: road between lamps not under 14, lit road 45-80, landmark front 120-170, less than 0.5% pure white. Dusk and night pictures of one street must differ at a glance; today they do not.
- **Skin:** judge faces beside the grey card. At noon a mid-brown face (150, 104, 78) keeps its order red > green > blue with red 1.3 to 1.6 times green; it may warm at sunset and cool at blue hour, never turn green or violet.
- **Monsoon:** `Wetness` 0.85 on open ground, 0.25 under arcades; puddles on 12% of paving, 3-8 mm deep; rain 9 m/s, streak length 0.25 m; leaves darker by 20%, roughness 0.30. The sky is bright grey, not black: sky light x 1.0, sun off, clouds 0.95 cover. It is a beautiful day, not a gloomy one.
- **Sky:** 25-35% soft cloud in winter; no hard cartoon cumulus. A CC0 HDRI at the same sun height is only the reference (section 15).
- **Depth of field** only in conversation and photo mode, f/2.8, focus on eyes. **Film grain 0. Chromatic aberration 0.** Motion blur 0.25 on moving things, 0.15 on quick camera turns in third person, 0 on slow first-person looking; one switch turns it all off, and reduced motion does so by default.
- **Real lights at night:** 8 with shadows near the camera (four street lamps, door lantern, landmark graze, two shop fronts), 60 without shadows inside 80 m, the rest emissive. Shop interiors 12-25 cd/m²; the present white panels are far above that.

### 11.3 The owner's fourteen effects: where each must be seen

| # | Effect | Asset | Proof view | Switch, and what to measure |
|--:|---|---|---|---|
| 1 | Displacement map | setts, brick, flags, tree bark | 7, 10 | Nanite displacement on/off; relief seen at grazing sun, no cracks |
| 2 | Clear coat | taxi, tram, still-glass, oiled teak | 2, 4 | Sharp highlight over a softer one |
| 3 | Ambient occlusion | every surface map, Lumen | 3 | Dark under eaves, no black halo |
| 4 | HDRI sky | one CC0 sky for each sun height as the reference; live sky in the game | 5, 9 | **No file chosen yet; download needs the owner's yes.** Until then this row is open |
| 5 | Roughness map | all, dry to wet | 4 | One paving dry, damp and wet in a single picture |
| 6 | Planar reflection | **one capture stays: Lal Dighi**, 100 m from the camera, half size, buildings and sky only; pond for view 9 | 5, 9 | First measure the clip-plane switch for the whole project. If it costs over 1.0 ms everywhere, report to the owner; do not swap it silently |
| 7 | Particle system | steam, mist, rain, leaves, slit motes | 4, 8, 12 | Each under 0.2 ms |
| 8 | Volumetric fog | dawn mist, rain, tower slit | 8, 9 | No flicker while walking |
| 9 | Depth of field | portrait of a clay artisan at view 11 | 11 | Photo mode and talk only |
| 10 | Colour grading | nine looks above | all | Side by side sheet |
| 11 | Procedural instancing | fronts, setts, trees, stalls | 1, 10 | Instance count for each tile |
| 12 | PBR materials | section 4.1 | 3, 7 | Colour range 28-224 checked by script |
| 13 | Emissive lighting | rooms, shops, still-glass | 4, 6, 9 | 11.1 values; no white-out |
| 14 | Motion blur | tram, taxi wheels, quick turns | 2 | Option in settings |

## 12. What to remove from the present pictures

Seen in `results/city/v3` and `v4`, and `artlab/view/unreal/review`.

| # | Now | Instead |
|--:|---|---|
| 1 | Lawn and bare earth right up to house walls; houses float on it | Paved court, plinth, drain strip (5.1) |
| 2 | Tram rails are thin orange lines painted on the road | Grooved steel rails in setts (5.2) |
| 3 | Shop windows and lit rooms full of black and white specks; blazing white boxes at night | 12-25 cd/m² shop interiors, 3-12 rooms, no per-pixel noise. The newest shader in w-city rounds its seed: check that this cured it |
| 4 | Dusk and night almost identical, streets black | Section 11, lamps at the given spacing, a warm sky glow |
| 5 | Turquoise tower blocks; crude white box flats beside old houses | Section 3 colours, 2.3 skins |
| 6 | Grey vertical dirt on every upper floor; brown splash at every base | `Renew` = 1 |
| 7 | Striped, noisy kerbs | Plain granite |
| 8 | Same barred window everywhere, one door, closed shutters | Louvred pairs, reveals, the open/shut mix |
| 9 | Blank coloured boards over shops | Real signs or no board |
| 10 | Bare concrete poles and wire bundles | Lamp posts; at most two lines in a lane |
| 11 | No people, no stalls, one cart | Section 10 |
| 12 | Red-crowned trees in every season, huge flat leaves | Section 7 |
| 13 | Canal and river as flat brown sheets, stretched bank texture | Section 7, stone edges |
| 14 | Broken plaster on columns, rust, stains in the riverside and facade kits | `renew_*` surfaces on the same meshes; keep the shapes |
| 15 | Tower yard with barbed wire, concrete barriers, blank white boards | Section 6 |
| 16 | Hard blue sky with cut-out clouds | Haze and soft cloud |
| 17 | Player HUD and map in art pictures | Hide for hero shots; keep the map credit line |

## 13. Twelve hero views

All: height 1.65 m, horizontal view 65° unless given, 1920 x 1080, no HUD. Camera points were tested against the map today: on public ground, outside buildings and carriageways unless noted, target not blocked by a mapped building unless noted [M]. Trees were not tested. Yaw is Unreal's.

| # | Place and look | Tile | Camera lat, lon (game X, Y) | Look at (game X, Y) | Yaw, pitch | Old | New | Gate-made |
|--:|---|---|---|---|---|---|---|---|
| 1 | **A. Esplanade crossing**, golden, 2 Feb 16:45 | t26_25 | 22.56363, 88.35080 (-190970, 520820) | Store's clock corner, south-west (-184850, 522100), 62 m *(corrected 2027-01-01; the picture from here has not been tested again)* | 12, +8 | Domed store, arcade row | Planted median, metro entrance, buses | Lamp necks, disc in the paving, charging pillar far right if in frame |
| 2 | **A. Tram terminus and column**, golden, 2 Feb 17:10. Sun 2.4° stands almost behind the column | t26_25 | 22.56325, 88.35025 (-196628, 525028) | Column (-207119, 529345), 113 m | 158, +7 | Column, old shelter, banyan | Grass track, canopies | **Charging pillar** and the glass case beside it |
| 3 | **A. Curved mansions**, morning, 2 Feb 08:00 | t26_25 | 22.56600, 88.34905 (-208965, 494573) | (-210199, 490143), 46 m | -106, +13 | Balconies, bays, shutters | Tram lawn, garden, roof room | Bead on the tram door |
| 4 | **A. New Market in rain**, monsoon evening, 19 Jul 18:45. View 75° | t26_26 | 22.55945, 88.35200 (-178634, 567110) | (-172463, 564343), 68 m | -24, +6 | Brick gables, clock | Glass rain walk, wet setts | Lamp necks mirrored in puddles |
| 5 | **B. Secretariat across Lal Dighi**, golden, 2 Feb 15:30 | t26_23 | 22.57139, 88.34888 (-210705, 434885) | Front centre (-203606, 412739), 233 m | -72, +1 | The whole red front, church to the right | Clear water, debdaru row, tram | **Filter house** at the near corner, in shade |
| 6 | **B. Post office dome**, night, 19:15. View 75°. From 97 m the finial is at 34.0° and the frame ends at 38.4° | t26_23 | 22.57190, 88.34820 (-217698, 429236) | Corner (-222119, 420598), 97 m | -117, +15 | Dome, colonnade, clock | Car-free crossing, reading room lit | Two lamp necks |
| 7 | **B. Along the secretariat front**, morning, 2 Feb 10:30 | t26_23 | 22.57296, 88.35045 (-194557, 417501) | (-203606, 412739), 102 m | -152, +3 | Brick joints, columns, shutters | Setts, tram, tree row, benches | Charging rail |
| 8 | **C. Tram under trees**, dawn, 2 Feb 06:50. Column 556 m away, 7° left of centre | t25_26 | 22.55830, 88.34696 (-230473, 579838) | Track (-219054, 561568), 215 m | -58, 0 | Rain trees, track, column | Grass track, laterite path, runners | Tram strip in the mist |
| 9 | **C. Gate tower over the pond**, blue hour, 2 Feb 17:45 | t26_26 | 22.56040, 88.35040 (-195089, 556588) | Tower (-219780, 599773), 497 m; top at 14.8° | 120, +4 | Open grass, tents | Clear pond, reed edge, benches | The rift, its reflection, the working yard lit warm |
| 10 | **D. Shobhabazar mansion**, noon, 2 Feb 12:15. View 80° | t29_18 | 22.59655, 88.36684 (-25993, 156283) | Front (-23319, 155729), 27 m | -12, +6 | Mansion, ledge, plinth shops | Brick street, library door | Meter bead |
| 11 | **D. Clay makers' lane**, late golden, 2 Feb 16:15. The far lane bends behind a 6 m house | t28_17 | 22.60008, 88.35925 (-104034, 117188) | (-101052, 118075), 31 m | 17, +3 | Straw and clay work, bamboo | Stone lane, cloth shades | **Settling jar**, 0.8 m |
| 12 | **D. Bagbazar ferry stage**, sunset, 2 Jun 18:05. Sun 1.8° over the far bank | t29_16 | 22.60430, 88.36420 (-53135, 70460) | Stage (-55808, 68134), 35 m | -139, 0 | Steps, warehouse, boat | Electric ferry, river walk | **Ferry pack** in its cage, horn-plate fender |
| 13 | *Spare:* **College Street**, blue hour, 2 Feb 17:55 | t29_23 | 22.57500, 88.36318 (-63637, 394922) | (-58289, 383074), 130 m | -66, +1 | Stalls, colonnade | Tram, sails | Lamp necks |

**A view is accepted when** the three tests of section 0 pass, the glow share is inside 2.1, the named device is recognised by someone who has not read this file, the numbers in section 11 hold, nothing from section 12 is left in frame, and the picture still works with colour removed.

## 14. Build list

In order; finish a place before the next. New files unless marked "hook". Owners may split a row, never share a file.

| # | Item | File or asset | Depends on | Done when |
|--:|---|---|---|---|
| 0 | Overlay by tile and hash: palette, `Renew`, height, hidden outlines, replaced buildings, court paving | `Data/Content/city/renew.north_central.json`, `Source/PerfectWorldCore/{Public,Private}/CityRenew.*`, test | - | Test finds every hash used in this file; unknown hash fails |
| 1 | Calibration scene (11.1), surfaces of 4.1 and 5.2, `M_PW_StillGlass` | `Tools/Art/surfaces_renew.json`, `Tools/Art/unreal/renew_materials.py` | - | Sheet in noon, shade, wet |
| 2 | `Renew` scalar; tram, turquoise and kerb changes | hook in `city_shaders.py` and `PerfectWorldCityGeometry.cpp`, marked `RENEW` | w-city merge | Items 1-9 of section 12 gone |
| 3 | Nine looks | `Source/PerfectWorld/Private/PerfectWorldCityLook.*`, one hook line in the sky code | - | Numeric checks of section 11 |
| 4 | Street kit: rails in setts, grass track, flags, kerb, tree grille, lamps with IES profiles, blue-white railing, bench, metro entrance, tram canopy, charging pillar, glass case with shell, disc. **Repaint the existing `kit.transit` tram.** The simple **column** of 8.3 is built here too | `kit_renewstreet*.py`, `kit_renewenergy.py`, `kit_landmark_column.py` | 1 | Sheets; 3 cm size check |
| 5 | House kit repaint: north facade pieces with `renew_*`, plus arcade 4.2 m bay, open door hall, recessed shutters in three positions, roof pavilion, 1950s-80s flat repaired, closed-in balcony | `kit_renewhouse*.py` | 1 | 2 m close-up believable |
| 6 | **Place A:** corner store, curved mansions, New Market front | `kit_landmark_esplanade*.py` | 5 | Views 1-4 |
| 7 | **Place B:** secretariat grey block, then detail; post office grey block, then detail; tank edge, water, filter house | `kit_landmark_secretariat*.py`, `kit_landmark_posthouse*.py` | 5; a straight photo of the secretariat | Views 5-7 |
| 8 | **Place C:** rank C tower layout, listening post and yard, soft cordon, ponds, grass, garden tower | `kit_gatetower_c*` (agree with its owner), `kit_renewtower.py` | 4 | Views 8, 9 |
| 9 | **Place D:** mansion, clay workshop set with settling jar, ferry stage repaint, ferry pack | `kit_landmark_mansion.py`, `kit_claylane.py` | 5 | Views 10-12 |
| 10 | Trees: finer leaves, neem, debdaru, chhatim, radhachura; season switch | `kit_trees` owner | - | 3 m close-up |
| 11 | Signs: 60 boards, 12 plates, name filter, Bengali reader | `Data/Content/city/renew.signs.json` | 0 | No match with mapped names |
| 12 | Placed life: idle groups, stalls, taxis, trams on the loop | `PerfectWorldCityRenewLife.*` | 4 | Counts of section 10, in budget |
| 13 | Scenario `renew_views`: 13 cameras, HUD off, fixed exposure, stencil glow count, brightness numbers | `PerfectWorldCityRenewAcceptance.*` | 0, 3 | 13 pictures and a table |

**Smallest first proof:** items 0-4 and view 2. Item 4 holds everything it needs: rails, column, tram, pillar, lamp; trees come from the present kit. Stop and look before building more.

**Limits.** `GRAPHICS_TARGETS.md` names an RTX 5060; this PC has an RTX 4060 with 8 GB, so measure here and say so in every report. GPU 14 ms at 1080p, 67% internal. Landmarks at most 1.5 M Nanite triangles and 6 materials each; 24 new surfaces share the existing texture sets, so new textures stay under 150 MB; extra unshadowed lamps 60. If over: fewer lamps with volumetric effect, then shorter grass, then fewer people. Never the landmark silhouettes.

## 15. Open points

1. **Pictures still missing.** Secretariat, whole south front from across the water and its centre straight on (none here: 6 of 12 `mahakaran` files and 5 of 12 `lal_dighi` files do not open, and all `x_*` folders are empty; run the fetch again). New Market front with its clock tower. A plain Shobhabazar street front. From the owner first, in `D:\PWWork\photos\from_owner`. Photos are for looking only: no tracing, no pasting.
2. Mosque and church outlines need checking against the map before modelling.
3. No HDRI was downloaded. The live sky is tuned by the numbers in section 11.
4. The story in section 1, including horn-plate and the glass cases, and the names in 5.3 are proposals for the owner. Names are not cleared.
5. The tower at rank C is still to be laid out; 133 m is the plan's estimate.
6. Critique by `gpt-6-astra`, 2026-12-30. **Taken:** everyday Kolkata against the heritage-park look; landmark shapes from photos; luminance, lux and lamp arithmetic; larger devices and the creature side; fourteen-effect table; coating, wetness and glass; fog as measured transmission; setback and street sums; view 6; energy mask; the 6-8 pieces of pulled-up street in the Gate slit, which the first version had forgotten. **Not taken:** allowing teal paint (2.2).
