# Compass picture (WO-1)

Draws one north-up picture of Nabapara with the plan's lanes, stop lines and bus stops, vehicles and docked buses from the rules core, the sun at
five moments and four real places. It is a drawing from the code, not a game screenshot.

```
cmake -S Tools/CityFrame -B <short build folder> -DPython3_EXECUTABLE=<a Python with Pillow>
cmake --build <short build folder> --config Release --target picture
ctest --test-dir <short build folder> -C Release
```

The picture is `compass_north_up.png` in the build folder.

- `extract_sky.py` cuts the arithmetic half of `PerfectWorldSky.h` and `.cpp` out unchanged; `shim.h` stands in for the few Unreal maths
  calls it uses. `ctest` then checks the real sun code without the engine. This does not replace the Unreal test `PerfectWorld.Sky.SunPath`.
- `dump.cpp` writes the data; `draw.py` draws it with +X right and +Y down, nothing flipped.
- `reference_points.py` prints the stored points in `Tests/CityFrameTests.cpp` by a method that shares no formula with `CityFrame.cpp`.
