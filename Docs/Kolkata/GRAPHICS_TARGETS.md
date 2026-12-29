# Graphics targets for Kolkata

Owner request, 2026-12-29: "the graphics will be== displacement map, clear coat. amibient occulusion. hdri sky. roughness map.
planar reflection. particle system. volumetric fog. depth of field color grading for make the game more realistics the city kolkata".

All ten are required. "Written" means the code exists but has never been compiled or run in Unreal 5.9.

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

## Two rules

1. **HDRI and time of day.** One HDRI is a fixed photo of a sky, so by itself it cannot move from morning to night. The live sky
   stays in charge while playing. CC0 HDRIs set the target for brightness and colour at each time of day, and light the menu,
   character screens and picture tests directly.
2. **Planar reflection is expensive.** It draws the scene a second time, and turning it on (`r.AllowGlobalClipPlane`) adds a cost to
   every frame even when no mirror is in view (Unreal 5.9, `BasePassRendering.cpp:122`). Puddles, glass, the river and wet roads
   use Lumen reflections. Before the switch is turned on for the project, the speed test must measure both with and without it.

## Test

The first Kolkata speed test includes all ten, each switchable, and records milliseconds and video memory for each on the
RTX 5060 at 1080p. An effect that does not fit the frame budget is made cheaper or limited to fewer places, and the owner is told.
