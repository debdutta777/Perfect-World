# Graphics targets for Kolkata

Owner request, 2026-12-29: "the graphics will be== displacement map, clear coat. amibient occulusion. hdri sky. roughness map.
planar reflection. particle system. volumetric fog. depth of field color grading for make the game more realistics the city kolkata".

Added the same day: "procedural instancing pbr materials planer reflections emissive lighting motion blur as well".

All fourteen are required (planar reflection was named twice). "Written" means the code exists but has never been compiled or run in Unreal 5.9.

| Effect | State on 2026-12-29 | Where it goes | Finished when |
|---|---|---|---|
| Displacement map | Missing. The height channel only drives puddles today | Nanite displacement on brick, broken plaster, cobbles, tram paving, bark and mud, near the camera only | Relief is visible at a grazing angle and in outline; no cracks at piece edges; walking collision unchanged |
| Clear coat | Missing | Car, taxi, bus and tram paint, lacquered wood, polished gate-tower metal | A sharp top highlight sits over a softer base colour under street lights |
| Ambient occlusion | Written (map per surface) | Every surface; Lumen adds the large-scale contact shading | Corners, eaves and shutters darken without black halos |
| HDRI sky | Missing. A live sky with sun, clouds and sky light is written | See the note below | Sky and lighting match the reference HDRI at the same sun height |
| Roughness map | Written (map per surface, plus wetness) | Every surface | Dry, worn and wet areas of one road read differently in one picture |
| Planar reflection | Missing | A few hero places only: flooded lane, temple tank, one riverside ghat | Mirror image is correct, one active at a time, inside the frame budget |
| Particle system | Missing | Niagara: rain, splashes, dust, tea-stall steam, incense, exhaust, leaves, river mist, gate-tower energy | Each has a distance cut-off and a measured cost |
| Volumetric fog | Written | Morning river mist, monsoon haze, winter smog, light shafts, glow around gate towers | Shafts visible at dawn; no flicker while walking |
| Depth of field | Missing | Conversations, photo mode, cutscenes, close inspection | Off during walking and fights; can be switched off in options |
| Colour grading | Written (basic) | One look each for dawn, noon, dusk, night, monsoon and winter | Six matching pictures; skin tones stay natural |
| Procedural instancing | Partly written: art pieces are drawn as instances, but the city generator is still the old block grid | Every repeated part of the city: windows, balconies, kerbs, poles, trees, stalls. Placed by seeded rules from real map data | The same seed gives the same city; no two neighbouring houses match; draw calls stay inside the budget |
| PBR materials | Written: base colour, normal, roughness, metallic, occlusion and height per surface | Everything. No flat-coloured surface in a finished area | A picture check in noon sun, shade and rain shows believable stone, metal, paint, cloth and wood |
| Emissive lighting | Written for simple lamps and glowing panels | Windows, shop signs, tube lights, lamps, vehicle lights, screens, gate-tower rift and warning lamps | Lights nearby surfaces through Lumen at night; important lamps also get a real light, because small emissive shapes alone are noisy |
| Motion blur | Deliberately set to 0 in `PerfectWorldSky.cpp:155`; no option yet | Light, per-object blur on vehicles, wheels, fast swings and quick camera turns | Off by a switch in options; low by default in first person; never smears text or the reading view |

## Two rules

1. **HDRI and time of day.** One HDRI is a fixed photo of a sky, so by itself it cannot move from morning to night. The live sky
   stays in charge while playing. CC0 HDRIs set the target for brightness and colour at each time of day, and light the menu,
   character screens and picture tests directly.
2. **Planar reflection is expensive.** It draws the scene a second time, and turning it on (`r.AllowGlobalClipPlane`) adds a cost to
   every frame even when no mirror is in view (Unreal 5.9, `BasePassRendering.cpp:122`). Puddles, glass, the river and wet roads
   use Lumen reflections. Before the switch is turned on for the project, the speed test must measure both with and without it.

## Test

The first Kolkata speed test includes all fourteen, each switchable, and records milliseconds and video memory for each on the
RTX 5060 at 1080p. An effect that does not fit the frame budget is made cheaper or limited to fewer places, and the owner is told.
