"""HLSL of the three city materials (-PWCity), and their check without Unreal.

These live apart from pw_shaders.py on purpose: the bake state of the art kit hashes that file, so a change there would rebuild every surface.
Vertex data is written by Source/PerfectWorld/Private/PerfectWorldCityGeometry.cpp (FFacadeUv):
  UV0 metres from the wall's left end, metres above the ground floor    UV1 blank below this height, wall top
  UV2 seed 0..1, floor height                                           UV3 wall length, 1 where shops may open
  vertex colour: the wall's or ground's paint as sRGB bytes

Usage without Unreal: python city_shaders.py <work folder>
"""
import os
import sys

# One smooth value-noise sample of the plane, -1..1. No texture, so a missing art kit cannot break it.
NOISE = """
float2 I{n} = floor({p}), F{n} = frac({p}); F{n} = F{n} * F{n} * (3.0 - 2.0 * F{n});
float4 H{n} = frac(sin(float4(dot(I{n}, float2(127.1, 311.7)), dot(I{n} + float2(1.0, 0.0), float2(127.1, 311.7)),
                      dot(I{n} + float2(0.0, 1.0), float2(127.1, 311.7)), dot(I{n} + float2(1.0, 1.0), float2(127.1, 311.7)))) * 43758.5453);
float N{n} = lerp(lerp(H{n}.x, H{n}.y, F{n}.x), lerp(H{n}.z, H{n}.w, F{n}.x), F{n}.y) * 2.0 - 1.0;
"""


def noise(name, plane):
    return NOISE.format(n=name, p=plane)


# rgb: colour. a: open window glass. Edges are as wide as a pixel, and rows fade to their mean before they could shimmer.
FACADE = """
float Px = max(max(fwidth(Along.x), fwidth(Along.y)), 0.004);
float Sharp = saturate(1.6 - Px * 3.0);
float3 Wall0 = pow(saturate(Paint), 2.2);
float Seed = House.x, H = max(House.y, 2.0), L = max(Wall.x, 0.1);
float Storey = floor(Along.y / H);
float Fy = Along.y - Storey * H;
float Bays = max(1.0, floor(L / lerp(2.5, 3.8, frac(Seed * 7.13))));
float Bw = L / Bays;
float Bay = floor(clamp(Along.x / Bw, 0.0, Bays - 0.001));
float Fx = Along.x - (Bay + 0.5) * Bw;
float R = frac(sin(dot(float3(Bay + 1.0, Storey + 3.0, Seed * 511.0), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float R2 = frac(R * 17.31), R3 = frac(R * 91.7);
float Shop = step(0.5, Wall.y) * step(Storey, 0.5) * step(2.4, Bw);
float Sill = lerp(0.95, 0.06, Shop), Head = lerp(2.15, 2.55, Shop);
float Half = lerp(min(lerp(0.42, 0.66, frac(Seed * 3.7)), Bw * 0.36), Bw * 0.43, Shop);
float Exists = step(1.6, L) * step(Limits.x, Storey * H + Sill) * step(Storey * H + Head + 0.12, Limits.y) * step(0.0, Along.y) * max(step(0.10, R), Shop);
float Ex = Half - abs(Fx), Ey = min(Fy - Sill, Head - Fy);
float Hole = saturate(Ex / Px + 0.5) * saturate(Ey / Px + 0.5) * Exists;
float Inner = saturate((Ex - 0.07) / Px + 0.5) * saturate((Ey - 0.07) / Px + 0.5) * Exists;
float Mullion = 1.0 - saturate((0.025 - abs(Fx)) / Px + 0.5);

float2 Damp = float2(Along.x * 0.7 + Seed * 91.0, Along.y * 0.35);
@NOISE_A@
float2 Fine = float2(Along.x * 3.1 + Seed * 37.0, Along.y * 0.8);
@NOISE_B@
float3 C = Wall0 * (1.0 + 0.10 * NA + 0.05 * NB * Sharp);
float Foot = saturate(1.0 - Along.y / 1.1) * 0.45;
float Under = saturate(1.0 - (Limits.y - Along.y) / 1.6) * saturate(0.45 + NB) * 0.40;
C *= 1.0 - max(Foot, Under);
float Slab = saturate((0.09 - abs(Fy - 0.02)) / Px + 0.5) * step(0.5, Storey);
C = lerp(C, C * 0.72 + 0.05, Slab * 0.6);
float Shade = saturate((0.10 - abs(Fy - Head - 0.12)) / Px + 0.5) * saturate((Half + 0.16 - abs(Fx)) / Px + 0.5) * Exists * (1.0 - Shop);
C = lerp(C, float3(0.36, 0.35, 0.32), Shade);
float Cast = saturate(1.0 - (Head + 0.02 - Fy) / 0.30) * step(Fy, Head) * saturate((Half + 0.14 - abs(Fx)) / Px + 0.5) * Exists;
C *= 1.0 - 0.45 * Cast * (1.0 - Shop);

float3 Wood = lerp(lerp(float3(0.045, 0.14, 0.09), float3(0.13, 0.07, 0.035), step(0.5, frac(Seed * 23.0))), float3(0.09, 0.14, 0.18), step(0.8, frac(Seed * 23.0)));
float Louvre = 1.0 - 0.45 * Sharp * step(0.5, frac(Fy * 14.0));
float3 Steel = lerp(float3(0.20, 0.21, 0.21), lerp(float3(0.06, 0.13, 0.24), float3(0.16, 0.06, 0.04), step(0.6, R3)), step(0.45, R3)) * (1.0 - 0.35 * Sharp * step(0.5, frac(Fy * 9.0)));
float3 Glass = float3(0.020, 0.026, 0.030);
float Closed = step(R2, lerp(0.38, 0.55, Shop));
float3 Leaf = lerp(Wood * Louvre, Steel, Shop);
float Bars = Sharp * step(0.82, frac(Fy * 7.0)) * (1.0 - Shop);
float3 Pane = lerp(lerp(Glass, float3(0.05, 0.05, 0.05), Bars), Leaf, Closed);
C = lerp(C, Wood * 0.8 + 0.02, Hole);
C = lerp(C, Pane, Inner * lerp(1.0, Mullion, Sharp * (1.0 - Shop)));
return float4(C, Inner * (1.0 - Closed) * (1.0 - Bars));
""".replace("@NOISE_A@", noise("A", "Damp")).replace("@NOISE_B@", noise("B", "Fine"))

FACADE_ROUGH = "return lerp(0.88, 0.14, F.a);"

# Lamps behind some of the open windows after dark. TimeOfDay is 0 at midnight and 0.5 at noon.
FACADE_LIGHT = """
float Night = smoothstep(0.24, 0.30, abs(Day - 0.5));
float R = frac(sin(dot(float2(floor(Along.x / 3.0) + House.x * 311.0, floor(Along.y / max(House.y, 2.0))), float2(12.9898, 78.233))) * 43758.5453);
float3 Lamp = lerp(float3(1.0, 0.62, 0.28), float3(0.75, 0.88, 1.0), step(0.6, frac(R * 13.0)));
return Lamp * F.a * step(R, 0.45) * Night * 1.6;
"""

# Earth, grass, roofs: the painted colour with two sizes of patches, darker when wet.
GROUND = """
float2 Big = P.xy / 900.0;
@NOISE_A@
float2 Small = P.xy / 130.0;
@NOISE_B@
float Near = saturate(1.4 - max(fwidth(P.x), fwidth(P.y)) / 90.0);
float3 C = pow(saturate(Paint), 2.2) * (1.0 + 0.16 * NA + 0.13 * NB * Near);
C = lerp(C, C * float3(1.10, 1.0, 0.82), saturate(NA * 0.6));
return C * lerp(1.0, 0.62, saturate(Wet));
""".replace("@NOISE_A@", noise("A", "Big")).replace("@NOISE_B@", noise("B", "Small"))

GROUND_ROUGH = "return lerp(0.93, 0.55, saturate(Wet));"

# The Hooghly and the canal: brown-green silt, slow small waves that die out with distance so that far water does not sparkle.
WATER_NORMAL = """
float2 Q = P.xy / 100.0;
float Fade = saturate(1.0 - length(P - Cam) / 45000.0);
float2 G = float2(0.0, 0.0);
G += float2(0.8, 0.6) * cos(dot(Q, float2(0.8, 0.6)) * 1.1 + T * 0.9);
G += float2(-0.5, 0.866) * cos(dot(Q, float2(-0.5, 0.866)) * 2.3 + T * 1.4) * 0.8;
G += float2(0.96, -0.28) * cos(dot(Q, float2(0.96, -0.28)) * 4.7 + T * 2.1) * 0.6;
G += float2(0.31, 0.95) * cos(dot(Q, float2(0.31, 0.95)) * 9.1 - T * 2.9) * 0.4;
return normalize(float3(-G * 0.035 * Fade, 1.0));
"""

WATER_COLOUR = """
float2 Big = P.xy / 2600.0;
@NOISE_A@
return lerp(float3(0.060, 0.062, 0.036), float3(0.085, 0.076, 0.046), NA * 0.5 + 0.5);
""".replace("@NOISE_A@", noise("A", "Big"))

# (title, body, result size, {input: size}), the same table shape as pw_shaders.NODES.
NODES = {
    "Facade": (FACADE, 4, dict(Along=2, Limits=2, House=2, Wall=2, Paint=3)),
    "FacadeRough": (FACADE_ROUGH, 1, dict(F=4)),
    "FacadeLight": (FACADE_LIGHT, 3, dict(F=4, Along=2, House=2, Day=1)),
    "Ground": (GROUND, 3, dict(P=3, Paint=3, Wet=1)),
    "GroundRough": (GROUND_ROUGH, 1, dict(Wet=1)),
    "WaterNormal": (WATER_NORMAL, 3, dict(P=3, Cam=3, T=1)),
    "WaterColour": (WATER_COLOUR, 3, dict(P=3)),
}


def main():
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import glob
    import subprocess

    import check_shaders

    work = sys.argv[1]
    os.makedirs(work, exist_ok=True)
    check_shaders.sh = sys.modules[__name__]  # the same harness, this table
    source = os.path.join(work, "city_nodes.hlsl")
    with open(source, "w", encoding="utf-8") as handle:
        handle.write(check_shaders.hlsl())
    compilers = sorted(glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\dxc.exe"))
    if not compilers:
        raise SystemExit("dxc.exe not found")
    bad = False
    for version in ("2018", "2021"):
        done = subprocess.run([compilers[-1], "-T", "ps_6_6", "-HV", version, "-E", "main", source, "-Fo", source + ".bin"], capture_output=True, text=True)
        bad |= done.returncode != 0
        print(f"HLSL {version}: {'compiles, ' + str(len(NODES)) + ' nodes' if done.returncode == 0 else done.stderr[:2500]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
