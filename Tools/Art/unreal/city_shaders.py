"""HLSL of the materials of the real city (-PWCity), and their check without Unreal.

These live apart from pw_shaders.py on purpose: the bake state of the art kit hashes that file, so a change there would rebuild every surface.
Vertex data is written by Source/PerfectWorld/Private/PerfectWorldCityGeometry.cpp.

Walls (FFacadeUv):
  UV0 metres from the wall's left end, metres above the ground floor    UV1 blank below this height, roof level (what is above is the parapet)
  UV2 seed 0..1, floor height                                           UV3 wall length, 2 * EFacade + (1 where shops may open)
  vertex colour: the wall's paint as sRGB bytes
Ground, roofs, bridges, water (FGroundUv):
  UV0 metres in the tile                                                UV1 metres right of the street's centre line, half its width (0: no street)
  UV2 metres along the street, ELaneMark                                UV3 metres above the water beside it (100: no water near); for water its depth
  vertex colour: paint as sRGB bytes, alpha (EGround * 16 + 8) / 255

One Custom node returns one value, so the nodes of one material repeat a common beginning; the shader compiler joins equal work again.
Usage without Unreal: python city_shaders.py <work folder>
"""
import math
import os
import sys

# Mean colours (linear) of the scanned texture sets: a texture divided by its mean carries only its pattern, and the paint gives the colour.
MEANS = {
    "scan_worn_mossy_plasterwall": (0.2513, 0.2296, 0.1917),
    "scan_brick_wall_006": (0.4434, 0.1973, 0.1020),
    "scan_asphalt_04": (0.2391, 0.2234, 0.2114),
    "scan_concrete_pavement_02": (0.2427, 0.2015, 0.1617),
    "scan_dirt_floor": (0.4737, 0.2635, 0.1288),
    "scan_dirty_concrete": (0.2614, 0.2417, 0.2024),
}


def v3(colour):
    return "float3({:.4f}, {:.4f}, {:.4f})".format(*colour)


# The noise texture is a height channel with mean 0.533 and deviation 0.05: this spreads it over 0..1.
def spread(name):
    return f"saturate(({name} - 0.533) * 4.5 + 0.5)"


# ------------------------------------------------------------------ walls

# Texture place on a wall: along it and down it, moved by the house's seed so that neighbours never show the same stain.
WALL_UV = "return float2(Along.x + House.x * 57.0, -Along.y + House.x * 23.0) / Metres;"

# Everything the four facade nodes share. A window is a real hole: the ray from the eye is followed to the pane behind the wall, so frames,
# reveals and balconies shift as one walks past. Edges are as wide as a pixel, and rows fade to their mean before they could shimmer.
FACADE = f"""
float3 T = float3(N.y, -N.x, 0.0);
float2 Step = max(float2(fwidth(Along.x), fwidth(Along.y)), 0.003);
float Px = max(Step.x, Step.y);
float Sharp = saturate(1.5 - Px * 7.0);
float Mid = saturate(1.6 - Px * 2.2);
float Kind = floor(Wall.y * 0.5 + 0.25);
float ShopFront = Wall.y - Kind * 2.0;
float Old = step(Kind, 0.5), Walkup = step(0.5, Kind) * step(Kind, 1.5), Flats = step(1.5, Kind) * step(Kind, 2.5), Bare = step(2.5, Kind) * step(Kind, 3.5);
float Works = step(3.5, Kind) * step(Kind, 4.5), Civic = step(4.5, Kind) * step(Kind, 5.5), Office = step(5.5, Kind);
// Rounded: an interpolated seed differs in its last bits from pixel to pixel, and the hashes below would turn that into noise.
float Seed = floor(House.x * 65536.0 + 0.5) / 65536.0, H = max(House.y, 2.0), L = max(floor(Wall.x * 100.0 + 0.5) * 0.01, 0.1);
float S1 = frac(Seed * 7.13), S2 = frac(Seed * 23.7), S3 = frac(Seed * 61.3), S4 = frac(Seed * 131.9);
float Storey = floor(Along.y / H);
float Fy = Along.y - Storey * H;
float Wide = Old * lerp(1.9, 2.4, S1) + (Walkup + Bare) * lerp(2.5, 3.2, S1) + Flats * lerp(2.8, 3.4, S1) + Works * 4.2 + Civic * lerp(2.8, 3.4, S1) + Office * 3.2;
float Bays = max(1.0, floor(L / Wide));
float Bw = L / Bays;
float Bay = floor(clamp(Along.x / Bw, 0.0, Bays - 0.001));
float Fx = Along.x - (Bay + 0.5) * Bw;
float R = frac(sin(dot(float3(Bay + 1.0, Storey + 3.0, Seed * 51.0), float3(12.9898, 78.233, 37.719))) * 4375.8545);
float R2 = frac(R * 17.31), R3 = frac(R * 91.7), R4 = frac(R * 311.9);
float Stack = frac(sin(dot(float2(Bay + 1.0, Seed * 51.0), float2(39.346, 11.135))) * 2463.4634);

// What this bay holds: a shop, a balcony, or a window (tall and with a rail in old houses).
float Shop = step(0.5, ShopFront) * step(Storey, 0.5) * step(2.2, Bw) * (1.0 - Works);
float Balcony = (1.0 - Shop) * step(0.5, Storey) * step(2.4, Bw) * step(Stack, Flats * 0.55 + Walkup * 0.30);
float Tall = (1.0 - Shop) * (1.0 - Balcony) * step(0.5, Storey) * Old * step(R4, 0.55);
float Sill = Works * (H - 1.5) + Civic * 0.85 + Office * 0.75 + (Old + Bare + Walkup + Flats) * 0.95;
float Head = min(Works * (H - 0.6) + Civic * 2.45 + Office * 2.65 + Old * 2.35 + (Bare + Walkup + Flats) * 2.10, H - 0.30);
float Half = min(Works * 1.1 + Civic * 0.65 + Office * Bw * 0.46 + Old * lerp(0.42, 0.55, S2) + (Bare + Walkup) * lerp(0.45, 0.70, S2) + Flats * lerp(0.60, 0.90, S2), Bw * 0.46);
float Rec = lerp(0.15, 0.10, Office);
Sill = lerp(Sill, 0.08, Tall);
Sill = lerp(Sill, 0.02, Balcony); Head = lerp(Head, H - 0.22, Balcony); Half = lerp(Half, Bw * 0.44, Balcony); Rec = lerp(Rec, 0.95, Balcony);
Sill = lerp(Sill, 0.10, Shop); Head = lerp(Head, min(2.45, H - 0.3), Shop); Half = lerp(Half, Bw * 0.44, Shop); Rec = lerp(Rec, 0.12, Shop);
float Exists = step(1.5, L) * step(Limits.x, Storey * H + Sill) * step(Storey * H + Head + 0.10, Limits.y) * step(0.0, Along.y);
Exists *= max(max(Shop, Balcony), step(0.10 + Bare * 0.25 + Works * 0.15, R));

float2 In = float2(Half - abs(Fx), min(Fy - Sill, Head - Fy));
float Hole = saturate(In.x / Step.x + 0.5) * saturate(In.y / Step.y + 0.5) * Exists;

// Into the hole: how far sideways and down the eye's ray goes for each metre behind the wall.
float Face = max(dot(V, N), 0.10);
float2 Slide = float2(-dot(V, T), -V.z) / Face * Mid;
float2 Wallward = float2(Half - Fx * (Slide.x >= 0.0 ? 1.0 : -1.0), Slide.y >= 0.0 ? Head - Fy : Fy - Sill);
float2 Reach = Wallward / max(abs(Slide), 0.0001);
float Side = step(min(Reach.x, Reach.y), Rec);
float SideWays = step(Reach.x, Reach.y);
float2 Q = float2(Fx, Fy) + Slide * Rec;
float3 SideN = lerp(float3(0.0, 0.0, Slide.y >= 0.0 ? -1.0 : 1.0), T * (Slide.x >= 0.0 ? -1.0 : 1.0), SideWays);

// Weather: slow patches, run-off from the parapet and below sills, damp from the ground, black growth where water stands.
float NA = {spread("Noise.x")}, NB = {spread("Noise.y")}, NS = {spread("Noise.z")};
float Age = saturate(Old * lerp(0.55, 1.0, S3) + Walkup * lerp(0.30, 0.85, S3) + Flats * lerp(0.05, 0.50, S3) + Bare * 0.6 + Works * 0.7 + Civic * lerp(0.15, 0.6, S3) + Office * 0.15);
float Down = max(Limits.y + 0.9 - Along.y, 0.0);
float RunOff = saturate((NS - 0.42) * 2.0) * saturate(1.2 - Down / lerp(2.2, 8.0, NA));
float BelowSill = Exists * (1.0 - Shop) * step(Fy, Sill) * saturate((Half + 0.05 - abs(Fx)) / 0.10) * saturate(1.0 - (Sill - Fy) / 0.85) * saturate((NS - 0.30) * 2.4);
float Damp = saturate(1.25 - Along.y / lerp(0.35, 1.5, NA)) * saturate(0.35 + NB);
float Dirt = saturate(max(max(RunOff, BelowSill * 0.8), Damp) * (0.35 + Age));
float Broken = saturate((NA * 0.65 + NB * 0.45 - lerp(1.15, 0.66, saturate(Age * 1.25 - 0.35))) * 14.0) * (1.0 - Office) * (1.0 - Bare) * step(0.35, Age);
Broken *= saturate(0.45 + Damp * 1.5 + RunOff);

float3 Wall0 = pow(saturate(Paint), 2.2);
float3 Stone = Old3 / {v3(MEANS["scan_worn_mossy_plasterwall"])};
float3 C = Wall0 * lerp(1.0, clamp(Stone, 0.25, 1.7), lerp(0.10, 0.50, Age)) * (0.90 + 0.20 * NA);
float Grey = dot(C, float3(0.3, 0.6, 0.1));
C = lerp(C, Grey.xxx * float3(1.03, 1.0, 0.93), 0.18 * Age * NB);
C = lerp(C, C * float3(0.34, 0.34, 0.30), Dirt * 0.70);
float3 Bricks = Brick3 * float3(0.80, 0.86, 0.92) * (0.75 + 0.4 * NA) * (1.0 - 0.45 * Dirt);
float Masonry = max(Broken, Bare);
C = lerp(C, Bricks, Masonry);
float3 Sm = lerp(OldN * float3(0.55 + Age, 0.55 + Age, 1.0), BrickN, Masonry);
float Rough = lerp(0.90 - 0.10 * Dirt, 0.86, Masonry), Occ = 1.0;
float2 Bend = float2(0.0, 0.0);

// Raised bands: floor lines and the cornice of old and civic houses, the grey beam ends of newer ones, the coping of the parapet.
float BandHalf = lerp(0.055, 0.11, max(Old, Civic));
float Line = step(0.5, Storey) * (1.0 - Works) * step(0.6, H - 2.0);
float FromLine = min(Fy, 4.0) - 0.02;
float Band = saturate((BandHalf - abs(FromLine)) / Step.y + 0.5) * Line;
float FromTop = Along.y - (Limits.y + 0.84);
float Coping = saturate((0.06 - abs(FromTop)) / Step.y + 0.5);
float FromRoof = Along.y - (Limits.y - 0.02);
float Cornice = saturate((0.14 - abs(FromRoof)) / Step.y + 0.5) * (1.0 - Works);
C = lerp(C, lerp(C * 1.10 + 0.02, float3(0.30, 0.29, 0.26) * (0.75 + 0.3 * NB), (1.0 - max(Old, Civic)) * 0.8), max(Band * 0.8, max(Coping, Cornice)));
Bend.y += Sharp * 0.9 * (Band * smoothstep(0.25, 1.0, FromLine / BandHalf) - Band * smoothstep(0.25, 1.0, -FromLine / BandHalf)
                       + Cornice * smoothstep(0.3, 1.0, FromRoof / 0.14) - Cornice * smoothstep(0.3, 1.0, -FromRoof / 0.14));
Occ *= 1.0 - 0.50 * Mid * saturate(1.0 - (-FromLine - BandHalf) / 0.22) * step(FromLine, -BandHalf) * Line;
float UnderEave = (-FromRoof - 0.14);
Occ *= 1.0 - 0.60 * Mid * saturate(1.0 - UnderEave / 0.45) * step(0.0, UnderEave) * (1.0 - Works);
float NextLine = H - Fy - BandHalf;
Occ *= 1.0 - 0.45 * Mid * saturate(1.0 - NextLine / 0.25) * step(0.0, NextLine) * (1.0 - Works);

// The parapet of old houses is pierced: rows of small upright openings between posts.
float Up = Along.y - Limits.y;
float Gap = saturate((0.045 - abs(frac(Along.x / 0.20) - 0.5) * 0.20) / Step.x + 0.5) * saturate((0.27 - abs(Up - 0.46)) / Step.y + 0.5) * Old * step(S4, 0.4) * step(0.12, frac(Along.x / 2.4));
C = lerp(C, C * 0.30, Gap * lerp(0.35, 1.0, Sharp));

// Pilasters and the corner strips of old and civic houses; a drain pipe down one end.
float Edge = min(Along.x, L - Along.x);
float Strip = saturate((0.17 - abs(Edge - 0.17)) / Step.x + 0.5) * step(3.0, L) * max(Old, Civic) * step(0.35, S1);
C = lerp(C, C * 1.12 + 0.015, Strip);
Occ *= 1.0 - 0.35 * Mid * Strip * step(0.31, Edge);
float PipeX = Along.x - (S4 > 0.5 ? L - 0.55 : 0.55);
float Pipe = saturate((0.055 - abs(PipeX)) / Step.x + 0.5) * step(4.0, L) * (1.0 - Office) * step(Along.y, Limits.y - 0.1) * (1.0 - Shop) * (1.0 - Hole) * (1.0 - Sharp); // near by a modelled pipe hangs here
C = lerp(C, lerp(float3(0.20, 0.19, 0.17), float3(0.13, 0.055, 0.03), step(0.55, S2)) * (0.7 + 0.5 * NB), Pipe);
Bend.x += Pipe * Sharp * clamp(PipeX / 0.055, -1.0, 1.0) * 1.4;
Rough = lerp(Rough, 0.62, Pipe);

// Sunshade over plain windows, moulded hood over old ones, with the shadow each keeps on the wall.
float ShadeHalf = Half + lerp(0.16, 0.10, Old);
float FromShade = Fy - (Head + 0.10);
float Shade = saturate((0.045 + 0.03 * Old - abs(FromShade)) / Step.y + 0.5) * saturate((ShadeHalf - abs(Fx)) / Step.x + 0.5) * Exists * (1.0 - Shop) * (1.0 - Balcony) * (1.0 - Office);
C = lerp(C, lerp(float3(0.29, 0.28, 0.25), Wall0 * 1.05, max(Old, Civic) * 0.8) * (0.75 + 0.35 * NB), Shade);
Bend.y += Shade * Sharp * clamp(FromShade / 0.05, -1.0, 1.0);
float SillLine = saturate((0.04 - abs(Fy - Sill + 0.03)) / Step.y + 0.5) * saturate((Half + 0.09 - abs(Fx)) / Step.x + 0.5) * Exists * (1.0 - Shop) * (1.0 - Balcony);
C = lerp(C, float3(0.33, 0.32, 0.29) * (0.7 + 0.4 * NB), SillLine);
Bend.y += SillLine * Sharp * 0.6;
float Trim = saturate((0.11 + In.x) / Step.x + 0.5) * saturate((0.11 + In.y) / Step.y + 0.5) * Exists * (1.0 - Hole) * max(Old, Civic) * (1.0 - Shop);
C = lerp(C, C * 1.10 + 0.02, Trim);
float UnderShade = Head + 0.06 - Fy;
Occ *= 1.0 - 0.45 * Mid * saturate(1.0 - UnderShade / 0.40) * step(0.0, UnderShade) * saturate((ShadeHalf - abs(Fx)) / 0.08) * Exists * (1.0 - Office);

// The board over a shop is painted, and has no lettering: names come from the sign kit.
float Board = Shop * Exists * saturate((0.24 - abs(Fy - Head - 0.32)) / Step.y + 0.5) * saturate((Bw * 0.47 - abs(Fx)) / Step.x + 0.5) * step(Head + 0.6, H + 0.02);
float3 BoardPaint = R3 < 0.25 ? float3(0.30, 0.045, 0.03) : R3 < 0.5 ? float3(0.03, 0.10, 0.22) : R3 < 0.7 ? float3(0.04, 0.15, 0.07) : R3 < 0.88 ? float3(0.45, 0.30, 0.05) : float3(0.42, 0.40, 0.35);
float Border = saturate((abs(Fy - Head - 0.32) - 0.19) / Step.y + 0.5);
C = lerp(C, lerp(BoardPaint, BoardPaint * 0.4 + 0.20, Border) * (0.80 + 0.25 * NA) * (1.0 - 0.4 * RunOff), Board);
Rough = lerp(Rough, 0.55, Board);

// Air conditioners: a pale box with a round grille under some windows of newer houses.
float2 Ac = float2(Fx - 0.18 * (R2 - 0.5), Fy - (Sill - 0.42));
float Cooler = Exists * (1.0 - Shop) * (1.0 - Balcony) * step(0.5, Storey) * step(R4, (Flats + Office + Walkup * 0.6) * 0.16) * saturate((0.40 - abs(Ac.x)) / Step.x + 0.5) * saturate((0.27 - abs(Ac.y)) / Step.y + 0.5);
float Fan = saturate((0.21 - length(Ac - float2(0.12, 0.0))) / Px + 0.5);
C = lerp(C, lerp(float3(0.46, 0.45, 0.41), float3(0.08, 0.08, 0.08), Fan * 0.8) * (0.7 + 0.3 * NS), Cooler);
Rough = lerp(Rough, 0.5, Cooler);

// Behind the wall. Leaves are louvred wood or a rolled shutter; glass is dark with a frame; a balcony has its own back wall and door.
float3 Wood = S2 < 0.55 ? float3(0.026, 0.068, 0.042) : S2 < 0.75 ? float3(0.095, 0.045, 0.022) : S2 < 0.9 ? float3(0.045, 0.088, 0.125) : float3(0.26, 0.24, 0.20);
Wood *= 0.65 + 0.6 * NB;
float Louvre = frac(Q.y * 16.0);
float Slatted = saturate(1.6 - Step.y * 26.0);
float LouvreShade = lerp(0.72, 0.42 + 0.60 * Louvre, Slatted);
float Leaves = step(abs(abs(Q.x) - Half * 0.5), Half * 0.5 - 0.045) * step(Sill + 0.05, Q.y) * step(Q.y, Head - 0.05);
float3 Shutter = Wood * lerp(1.15, LouvreShade, Leaves * Old);
float Shut = step(R2, Old * 0.55 + Bare * 0.45 + Walkup * 0.28 + Civic * 0.22 + Works * 0.35 + Flats * 0.10);
float Pane = step(abs(Q.x), Half - 0.05) * step(Sill + 0.05, Q.y) * step(Q.y, Head - 0.05);
float Frames = max(1.0, floor(Half * 2.0 / 0.62));
float Mullion = saturate((abs(frac((Q.x + Half) / (Half * 2.0) * Frames + 0.5) - 0.5) * Half * 2.0 / Frames - 0.022) / Step.x + 0.5);
float Transom = lerp(1.0, saturate((abs(Q.y - Head + 0.45) - 0.020) / Step.y + 0.5), step(1.0, Head - Sill));
float3 FramePaint = lerp(Wood, lerp(float3(0.30, 0.30, 0.29), float3(0.09, 0.09, 0.09), step(0.5, S3)), saturate(Flats + Office));
float GlassMask = Pane * Mullion * Transom;
float2 Deep = Q + Slide * 0.7;
float Curtain = step(0.45, R3) * saturate((abs(Deep.x) - Half * (0.15 + 0.6 * R4)) * 12.0);
float3 Cloth = R4 < 0.3 ? float3(0.20, 0.08, 0.06) : R4 < 0.6 ? float3(0.25, 0.21, 0.13) : float3(0.08, 0.13, 0.17);
float3 Room = lerp(float3(0.018, 0.017, 0.015) * (1.0 + saturate(Deep.y - 1.0)), Cloth * 0.35 * (0.7 + 0.3 * sin(Deep.x * 70.0) * Sharp), Curtain);
float3 Behind = lerp(FramePaint, lerp(Room, float3(0.025, 0.035, 0.040), Office * 0.8), GlassMask);
Behind = lerp(Behind, Shutter, Shut);
float Clear = GlassMask * (1.0 - Shut);
float BackRough = lerp(0.55, 0.08, Clear);

float Door = step(abs(Q.x - Half * 0.25), 0.62) * step(Q.y, 2.12);
float DoorLeaf = step(abs(Q.x - Half * 0.25), 0.54) * step(Q.y, 2.04);
float DoorOpen = step(0.5, R3);
float3 Porch = lerp(Wall0 * lerp(0.60, 0.24, saturate(Q.y / Head)) * (0.8 + 0.3 * NA), lerp(Wood, lerp(Wood * 0.8, float3(0.015, 0.016, 0.017), DoorOpen), DoorLeaf), Door);
Behind = lerp(Behind, Porch, Balcony);
Clear = lerp(Clear, DoorLeaf * DoorOpen, Balcony);
BackRough = lerp(BackRough, lerp(0.88, 0.12, Clear), Balcony);

float ShopOpen = step(0.36, Day) * step(Day, 0.895) * step(R2, 0.52);
float Slats = frac(Q.y * 11.0);
float3 Steel = R3 < 0.35 ? float3(0.16, 0.17, 0.17) : R3 < 0.6 ? float3(0.03, 0.085, 0.20) : R3 < 0.8 ? float3(0.045, 0.13, 0.075) : float3(0.20, 0.045, 0.03);
float Rolled = saturate(1.6 - Step.y * 20.0);
Steel *= lerp(0.80, 0.55 + 0.5 * Slats, Rolled) * (0.65 + 0.5 * NA) * (1.0 - 0.5 * saturate(0.5 - Q.y) * NB);
float2 Shelf = Q + Slide * 1.6;
float2 Rack = float2(Shelf.x / lerp(0.085, 0.17, R4), Shelf.y / lerp(0.30, 0.42, R3));
float Goods = frac(sin(dot(floor(Rack), float2(12.9898, 78.233)) + R * 40.0) * 43758.5453);
float Heap = frac(sin(dot(floor(Rack * float2(0.25, 1.0)), float2(39.35, 11.13)) + R * 9.0) * 24634.6345);
// Jars, tins and packets stand on the boards: rounded, narrower at the neck, a whole length of shelf of one kind. A counter stands before them.
float3 Hue = 0.5 + 0.5 * cos(6.2831 * (Heap * 0.75 + Goods * 0.06 + float3(0.0, 0.10, 0.24)));
float2 Jar = float2(frac(Rack.x) - 0.5, frac(Rack.y));
float JarTop = 0.42 + 0.40 * Heap;
float Body = step(abs(Jar.x), lerp(0.44, 0.44 - 0.30 * step(0.5, frac(Heap * 7.0)), smoothstep(0.72, 0.86, Jar.y / JarTop))) * step(Jar.y, JarTop) * step(0.16, Heap);
float3 Wares = lerp(float3(0.11, 0.095, 0.070), Hue * 0.17, 0.55) * lerp(0.75, 1.15, Goods) * (1.15 - 2.6 * Jar.x * Jar.x);
float Fine = saturate(1.6 - Step.x * 14.0);
float3 Rear = lerp(float3(0.050, 0.047, 0.040), float3(0.028, 0.042, 0.045), step(0.5, R2 * 1.9));
Wares = lerp(Rear, Wares, Body);
Wares = lerp(Wares, float3(0.13, 0.105, 0.075), step(0.93, Jar.y));
float3 Inside = lerp(float3(0.060, 0.053, 0.042), Wares, Mid * Fine) * saturate(0.30 + Shelf.y * 0.28);
float2 Desk = Q + Slide * 0.45;
float Counter = step(Desk.y, 0.94) * step(R4, 0.8);
float3 Desktop = (R3 < 0.5 ? float3(0.105, 0.062, 0.034) : float3(0.040, 0.085, 0.095)) * lerp(0.75, 1.0, step(0.03, abs(frac(Desk.x / 0.7) - 0.5) * 0.7 - 0.31 + 0.03));
Inside = lerp(Inside, lerp(Desktop * saturate(0.35 + Desk.y * 0.45), float3(0.20, 0.17, 0.13), step(0.885, Desk.y)), Counter);
Behind = lerp(Behind, lerp(Steel, Inside, ShopOpen), Shop);
Clear = lerp(Clear, ShopOpen, Shop);
BackRough = lerp(BackRough, lerp(0.48, 0.75, ShopOpen), Shop);

float3 Reveal = lerp(lerp(C, Wall0 * 0.8, 0.5), Wood, 0.0) * lerp(0.52, 0.34, Balcony);
float3 HoleC = lerp(Behind, Reveal, Side);
float HoleClear = Clear * (1.0 - Side);

// In front of the hole: window bars, a balcony's rail or its low wall.
float2 Fr = float2(Fx, Fy) + Slide * 0.02;
float Upright = saturate((0.009 - abs(frac(Fr.x / 0.115 + 0.5) - 0.5) * 0.115) / Step.x + 0.5);
float Cross = saturate((0.009 - abs(frac((Fr.y - Sill) / 0.42 + 0.5) - 0.5) * 0.42) / Step.y + 0.5);
float Thin = saturate(0.018 / 0.115 + 0.018 / 0.42);
float Grid = lerp(Thin, max(Upright, Cross), Sharp);
float Barred = (Walkup + Bare + Flats * step(0.4, S4) + Old * (1.0 - Tall) * step(0.4, S4)) * (1.0 - Shop) * (1.0 - Balcony);
float RailTop = lerp(0.95, 0.92, Tall);
float SolidRail = Balcony * step(0.55, S4) * step(Fy, RailTop);
float RailLine = saturate((0.028 - abs(Fr.y - RailTop)) / Step.y + 0.5);
float Rail = max(RailLine, step(Fr.y, RailTop) * Grid) * saturate(Tall + Balcony * (1.0 - step(0.55, S4)));
float3 Iron = S4 < 0.5 ? float3(0.022, 0.022, 0.022) : S4 < 0.75 ? float3(0.03, 0.08, 0.05) : float3(0.33, 0.32, 0.29);
float Front = max(Barred * Grid, Rail);
HoleC = lerp(HoleC, Iron, Front);
HoleC = lerp(HoleC, lerp(Wall0 * 0.95, float3(0.36, 0.33, 0.27), step(0.7, S1)) * clamp(Stone, 0.5, 1.4) * (1.0 - 0.5 * Dirt), SolidRail);
HoleClear *= (1.0 - Front) * (1.0 - SolidRail);
float HoleOcc = lerp(1.0, 0.72, max(Side, 1.0 - Side * 0.0)) * lerp(1.0, 0.70, Balcony * (1.0 - SolidRail));
HoleOcc = lerp(HoleOcc, 1.0, SolidRail);

C = lerp(C, HoleC, Hole);
Rough = lerp(Rough, lerp(lerp(BackRough, 0.90, Side), 0.55, max(Front, SolidRail)), Hole);
Occ = lerp(Occ, HoleOcc, Hole);
float Glass = Hole * HoleClear * (1.0 - Shop);
float Lit = Hole * HoleClear;
Rough = lerp(Rough, Rough * 0.70, saturate(Wet) * (1.0 - Glass));
C *= lerp(1.0, 0.72, saturate(Wet) * (1.0 - Glass));
"""

FACADE_COLOUR = FACADE + "return max(C, 0.0);"

# World normal: the scan's relief, raised bands and pipes, slats of shutters, the sides of a hole.
FACADE_NORMAL = FACADE + """
float Flat = Hole * (1.0 - SolidRail);
float2 Small = (Sm.xy + float2(Bend.x, -Bend.y)) * (1.0 - Flat) * lerp(0.3, 1.0, Mid);
float Slope = Hole * (1.0 - Side) * (1.0 - Front) * (Rolled * Shop * (1.0 - ShopOpen) * (Slats - 0.5) * 1.1 + Slatted * (1.0 - Shop) * (1.0 - Balcony) * Shut * Old * Leaves * (Louvre - 0.5) * 1.2);
Small.y -= Slope;
Small += Glass * (float2(R2, R3) - 0.5) * 0.035;
float3 W = normalize(T * Small.x + float3(0.0, 0.0, -1.0) * Small.y + N);
return normalize(lerp(W, SideN, Flat * Side * (1.0 - Front) * Mid));
"""

# x roughness, y ambient occlusion, z specular.
FACADE_SURFACE = FACADE + "return float3(clamp(Rough, 0.05, 1.0), saturate(Occ), lerp(0.42, 0.55, Glass));"

# Lamps after dark, in candela a square metre: a lit room is 2 to 9, an open shop 1 to 12: more would only be white in the eye of a night street. Day is 0 at midnight and 0.5 at noon.
FACADE_LIGHT = FACADE + """
float Dusk = smoothstep(0.235, 0.285, abs(Day - 0.5));
float Late = saturate((abs(Day - 0.5) - 0.43) / 0.05);
float Share = lerp(lerp(0.58, 0.16, Late), lerp(0.40, 0.03, Late), Office);
float3 Lamp = R4 < 0.45 ? float3(1.0, 0.60, 0.27) : R4 < 0.85 ? float3(0.80, 0.90, 1.0) : float3(1.0, 0.80, 0.52);
float Bright = lerp(2.0, 9.0, R3 * R3) * step(R, Share);
float Fall = saturate(0.45 + 0.35 * (Q.y - Sill));
float3 Rooms = Lamp * Bright * Fall * lerp(float3(1.0, 1.0, 1.0), Cloth * 2.2, Curtain) * (1.0 - Shop);
float3 Shops = lerp(float3(1.0, 0.90, 0.75), float3(0.85, 0.94, 1.0), step(0.5, R4)) * (0.8 + 220.0 * min(dot(Inside, float3(0.33, 0.34, 0.33)), 0.05)) * lerp(float3(1.0, 1.0, 1.0), Inside / max(dot(Inside, float3(0.33, 0.34, 0.33)), 0.004), 0.85) * Shop;
return (Rooms + Shops) * Lit * Dusk;
"""

# ------------------------------------------------------------------ ground, roofs, bridges

# Colour, pattern, wear, wetness for each EGround. Tex and TexN are neutral (the mean colour, a flat normal) in the version for far tiles.
GROUND = f"""
float Kind = floor(saturate(Kind01) * 255.0 / 16.0);
float Soil = step(Kind, 0.5), Grass = step(0.5, Kind) * step(Kind, 1.5), Main = step(1.5, Kind) * step(Kind, 2.5), Lane = step(2.5, Kind) * step(Kind, 3.5);
float Walk = step(3.5, Kind) * step(Kind, 4.5), Stone = step(4.5, Kind) * step(Kind, 5.5), Metal = step(5.5, Kind) * step(Kind, 6.5), Roof = step(6.5, Kind) * step(Kind, 7.5);
float Mud = step(7.5, Kind) * step(Kind, 8.5), Ballast = step(8.5, Kind) * step(Kind, 9.5), Kerb = step(9.5, Kind) * step(Kind, 10.5);
float Tar = max(Main, Lane);
float Px = max(max(fwidth(P.x), fwidth(P.y)), fwidth(P.z)) * 0.01;
float Near = saturate(1.4 - Px * 6.0), Mid = saturate(1.5 - Px * 0.7);
float NA = {spread("Noise.x")}, NB = {spread("Noise.y")}, NC = {spread("Noise.z")};
float3 Base = pow(saturate(Paint), 2.2);
float3 Pattern = clamp(Tex / max(Mean, 0.01), 0.2, 2.2);
float Wall = saturate(1.0 - abs(N.z) * 1.6);
float3 C = Base * lerp(float3(1.0, 1.0, 1.0), Pattern, 0.9 - 0.65 * Grass - 0.40 * max(Roof, Stone) - 0.40 * Metal) * (0.86 + 0.28 * NA);
float Rough = 0.93, Bump = 1.0;

// Bare earth: trodden pale ways, damp dark hollows, weeds where nobody walks, specks of brick and leaf.
float Weeds = saturate((NA * 0.6 + NC * 0.5 - 0.62) * 4.0) * Soil;
C = lerp(C, dot(C, float3(0.3, 0.6, 0.1)) * float3(1.06, 0.99, 0.90), Soil * 0.45);
C *= lerp(1.0, 0.66, Soil) * lerp(1.0, 0.78, saturate(Walk + Kerb));
C = lerp(C, C * float3(0.58, 0.55, 0.52), Soil * saturate((0.42 - NB) * 3.5));
float3 Green = lerp(float3(0.034, 0.044, 0.018), float3(0.056, 0.066, 0.028), NC) * (0.70 + 0.5 * NB);
C = lerp(C, Green, Weeds * 0.60);
// Between houses and streets people have laid cement and brick for generations: worn slabs with ragged edges, joints and dust, never a whole floor.
float Laid = saturate((NA * 0.75 + NB * 0.25 - 0.50) * 7.0) * Soil * step(0.9, abs(N.z)) * step(50.0, Water);
float2 Slab = frac(P.xy * 0.01 / float2(1.9, 2.3)) - 0.5;
float Seam = saturate((0.012 - (0.5 - max(abs(Slab.x), abs(Slab.y)))) / max(Px * 0.5, 0.004) + 0.5) * Near;
float3 Cement = float3(0.132, 0.125, 0.112) * (0.74 + 0.42 * NC) * lerp(1.0, 0.72, saturate(NB * 1.8 - 0.8)) * lerp(float3(1.0, 1.0, 1.0), Pattern, 0.22);
C = lerp(C, lerp(Cement, Cement * 0.45, Seam), Laid * 0.88);
Bump *= lerp(1.0, 0.45, Laid);
// Grass: tufts, yellow where dry, earth where worn through.
float Worn = saturate((0.40 - (NA * 0.5 + NB * 0.5)) * 7.0) * Grass;
float2 Tuft = P.xy * 0.11;
float Blade = frac(sin(dot(floor(Tuft), float2(127.1, 311.7))) * 43758.5453);
C = lerp(C, Base * lerp(0.50, 1.02, NC) * lerp(1.0, 0.70 + 0.6 * Blade, Near) * lerp(float3(1.0, 1.0, 1.0), float3(1.45, 1.10, 0.78), saturate(NB * 1.8 - 0.6)), Grass * 0.9);
C = lerp(C, float3(0.120, 0.092, 0.062) * Pattern, Worn * 0.85);
Rough = lerp(Rough, 0.97, Grass);

// Asphalt: greyer where wheels run, dust and leaf at the edges, dark mended places, oil down the middle of the lane.
float Side = abs(Street.x), HalfWide = Street.y, HasStreet = step(0.5, HalfWide) * Tar;
float FromEdge = HalfWide - Side;
float Wheel = saturate(1.0 - abs(abs(frac(Side / 3.2) * 3.2 - 1.6) - 0.75) / 0.40) * HasStreet;
C = lerp(C, C * 1.16 + 0.006, Wheel * 0.6);
float Gutter = saturate(1.0 - FromEdge / lerp(0.35, 1.6, NB)) * HasStreet;
C = lerp(C, float3(0.135, 0.108, 0.078) * (0.7 + 0.5 * NC), Gutter * 0.62);
float2 Cell = floor(float2(Street.x + 40.0, Length) / float2(2.3, 5.5));
float Pick = frac(sin(dot(Cell, float2(12.9898, 78.233))) * 43758.5453);
float2 InCell = frac(float2(Street.x + 40.0, Length) / float2(2.3, 5.5)) - 0.5;
float Mend = step(Pick, 0.13) * HasStreet * saturate((0.40 - max(abs(InCell.x), abs(InCell.y)) + (NC - 0.5) * 0.06) * 30.0);
C = lerp(C, float3(0.030, 0.030, 0.031) * (0.8 + 0.5 * NC), Mend * 0.75);
Rough = lerp(Rough, 0.86 - 0.14 * Wheel, Tar);
C = lerp(C, C * float3(1.12, 1.04, 0.92), Lane * NA * 0.7) * lerp(1.0, 0.72, Lane);

// Paint on main streets, worn off where wheels cross it.
float LineOn = step(0.5, Mark) * Main, Solid = step(1.5, Mark);
float Dash = lerp(step(frac(Length / 9.0), 0.36), 1.0, Solid);
float LineW = max(0.06, Px * 0.5);
float Stripe = saturate((0.06 - abs(Side - 0.10 * Solid)) / max(Px, 0.004) + 0.5) * Dash;
float Quarter = saturate((0.05 - abs(Side - HalfWide * 0.5)) / max(Px, 0.004) + 0.5) * step(frac(Length / 9.0), 0.36) * step(5.4, HalfWide);
float EdgeLine = saturate((0.05 - abs(FromEdge - 0.35)) / max(Px, 0.004) + 0.5) * step(4.0, HalfWide) * 0.7;
float Marking = max(max(Stripe, Quarter), EdgeLine) * LineOn * saturate((NC * 0.6 + NB * 0.6 - 0.30) * 2.6) * saturate(1.3 - Px * 5.0) * (1.0 - Mend);
C = lerp(C, float3(0.52, 0.51, 0.46), Marking * 0.80);
Rough = lerp(Rough, 0.62, Marking);

// Footpaths and kerbs: dirt in the joints and stains; kerbs beside streets once had black and white paint.
C = lerp(C, C * float3(0.62, 0.57, 0.50), Walk * saturate((0.50 - NB) * 2.4));
float Run = dot(P.xy, float2(-N.y, N.x)) * 0.01;
float Blocks = step(0.5, frac(Run / 0.9));
float KerbPaint = Kerb * Wall * saturate((NA - 0.42) * 5.0) * saturate(NC * 1.6 - 0.15);
C = lerp(C, lerp(float3(0.035, 0.035, 0.035), float3(0.50, 0.49, 0.45), Blocks), KerbPaint * 0.72 * Mid);

// Concrete, roofs: rain leaves black growth on the flat and streaks on the upright.
float Growth = saturate((NA * 0.7 + NB * 0.5 - 0.58) * 3.4);
C = lerp(C, C * float3(0.34, 0.35, 0.32), Growth * (Roof * 0.80 + Stone * 0.50));
C = lerp(C, float3(0.23, 0.085, 0.05) * (0.7 + 0.5 * NC), Metal * saturate(NB * 1.5 - 0.35));
Rough = lerp(Rough, 0.52, Metal);
C = lerp(C, C * lerp(0.45, 1.5, Blade), Ballast * Near * 0.8);

// The bank: dry silt above, a dark wet band and a pale tide line at the water, slime below it.
float Rise = Water + (NC - 0.5) * 0.10 + (NB - 0.5) * 0.10;
float NearWater = max(Mud, Soil + Grass) * step(Water, 50.0);
float Moist = saturate(1.0 - Rise / 0.55) * NearWater;
float Tide = saturate(1.0 - abs(Rise - 0.62) / 0.07) * NearWater * Mud;
C = lerp(C, C * float3(0.40, 0.38, 0.36), Moist);
C = lerp(C, float3(0.24, 0.21, 0.15), Tide * 0.45 * NC);
Rough = lerp(Rough, 0.34, Moist * 0.85);

// Rain: porous ground turns dark, puddles stand in the hollows of the flat.
float Rain = saturate(Wet);
float Puddle = saturate((Rain - 0.35) * 2.0) * saturate((0.50 - NA) * 6.0) * step(0.9, abs(N.z)) * (1.0 - Grass);
C *= lerp(1.0, 0.58, Rain * (1.0 - Metal));
Rough = lerp(lerp(Rough, Rough * 0.6, Rain), 0.05, Puddle);
Bump *= (1.0 - Puddle) * lerp(1.0, 0.7, Moist);
"""

GROUND_COLOUR = GROUND + "return max(C, 0.0);"
GROUND_ROUGH = GROUND + "return clamp(Rough, 0.05, 1.0);"

# The frame of pw_shaders.PROJECT, so relief and colour lie the same way.
def ground_normal(frame):
    return GROUND + frame + """
float3 TT = normalize(T - N * dot(N, T));
float3 BB = B - N * dot(N, B);
BB = normalize(BB - TT * dot(TT, BB));
float2 Relief = TexN.xy * Bump * lerp(0.25, 1.0, Mid);
Relief += Grass * Near * (float2(Blade, frac(Blade * 57.3)) - 0.5) * 0.9;
return normalize(TT * Relief.x + BB * Relief.y + N);
"""


# ------------------------------------------------------------------ water

# The Hooghly and the canal. Waves of many lengths drift with the stream; each fades out before it is smaller than a pixel and what is lost
# goes into the roughness, so far water stays a soft mirror of the sky instead of sparkling. Depth is 0 at the shore. The lines of the waves
# are bent by slow curves, never by the noise texture: its grain would tear them into spots. Gusts leave broad ruffled and smooth lanes.
WATER = f"""
float2 Q = P.xy * 0.01;
float Px = max(length(fwidth(Q)), 0.002);
float NA = {spread("Noise.x")}, NB = {spread("Noise.y")};
float2 Warp = Q + float2(sin(Q.y * 0.21 + Time * 0.10) + 0.45 * sin(Q.y * 0.83 + Q.x * 0.31), sin(Q.x * 0.17 - Time * 0.08) + 0.45 * sin(Q.x * 0.71 - Q.y * 0.43)) * 0.55;
float Shore = saturate(Depth / 0.9);
float Gust = 0.5 + 0.5 * sin(Q.x * 0.043 + 1.7 * sin(Q.y * 0.027 + Time * 0.02)) * sin(Q.y * 0.061 - 1.3 * sin(Q.x * 0.019));
float2 G = float2(0.0, 0.0);
float Lost = 0.0, Keep = 0.0;
"""
WAVES = ((-1.45, 11.0, 0.020, 0.9), (-1.05, 5.3, 0.030, 1.3), (-2.05, 3.1, 0.036, 1.7), (-0.75, 2.2, 0.038, 2.0), (-1.75, 1.55, 0.042, 2.3), (-0.35, 1.07, 0.044, 2.7),
         (-2.6, 0.73, 0.046, 3.1), (-1.25, 0.49, 0.048, 3.8), (0.4, 0.33, 0.044, 4.6), (-1.95, 0.21, 0.040, 5.6))
for angle, size, height, speed in WAVES:
    x, y, k = math.cos(angle), math.sin(angle), 6.28318 / size
    WATER += (f"Keep = saturate({size * 0.42:.3f} / Px - 1.0);\nG += float2({x:.4f}, {y:.4f}) * cos(dot(Warp, float2({x:.4f}, {y:.4f})) * {k:.4f} - Time * {speed}) * {height} * Keep;\n"
              f"Lost += {height ** 2 * 0.5:.6f} * (1.0 - Keep * Keep);\n")
WATER += """
float Calm = lerp(0.30, 1.0, Shore) * lerp(0.50, 1.20, Gust) * lerp(0.90, 1.10, NA);
G *= Calm;
Lost *= Calm * Calm;
"""

WATER_NORMAL = WATER + "return normalize(float3(-G, 1.0));"
# Silt-brown; paler and warmer over the shallows; a thin broken line of foam and scum where it touches the bank.
WATER_COLOUR = WATER + """
float3 C = lerp(float3(0.058, 0.047, 0.029), float3(0.080, 0.064, 0.039), saturate(Gust * 0.8 + NA * 0.2));
C = lerp(C, float3(0.120, 0.095, 0.062), (1.0 - Shore) * 0.7);
float Lap = 0.05 + 0.03 * sin(Time * 0.9 + NA * 9.0);
float Foam = saturate(1.0 - abs(Depth - Lap) / (0.045 + Px * 0.3)) * saturate(NB * 1.8 - 0.25) * saturate(1.5 - Px * 2.0);
return lerp(C, float3(0.40, 0.37, 0.30), Foam * 0.34);
"""
WATER_ROUGH = WATER + "return clamp(pow(0.00001 + Lost, 0.25) + 0.05 * (1.0 - Shore), 0.05, 0.36);"


# ------------------------------------------------------------------ leaves

# No two trees of a street are the same green: some are dusty, some freshly in leaf.
LEAF_TINT = "return Colour * lerp(float3(0.92, 0.80, 0.84), float3(1.02, 1.05, 0.88), frac(Own * 7.31)) * lerp(0.78, 1.08, Own);"


def build_nodes():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pw_shaders

    wall = dict(Along=2, Limits=2, House=2, Wall=2, Paint=3, N=3, V=3, Old3=3, OldN=3, Brick3=3, BrickN=3, Noise=3, Day=1, Wet=1)
    ground = dict(P=3, N=3, Paint=3, Kind01=1, Street=2, Length=1, Mark=1, Water=1, Tex=3, TexN=3, Mean=3, Noise=3, Wet=1)
    water = dict(P=3, Depth=1, Noise=2, Time=1)
    return {
        "WallUv": (WALL_UV, 2, dict(Along=2, House=2, Metres=2)),
        "FacadeColour": (FACADE_COLOUR, 3, wall),
        "FacadeNormal": (FACADE_NORMAL, 3, wall),
        "FacadeSurface": (FACADE_SURFACE, 3, wall),
        "FacadeLight": (FACADE_LIGHT, 3, wall),
        "Project": pw_shaders.NODES["Project"],
        "PlaneUv": ("return (P.xy + P.z * float2(0.83, 0.61)) * 0.01 / Metres;", 2, dict(P=3, Metres=1)),
        "PropColour": pw_shaders.NODES["PropColour"],
        "PropRoughness": pw_shaders.NODES["PropRoughness"],
        "LeafGlow": pw_shaders.NODES["LeafGlow"],
        "LeafTint": (LEAF_TINT, 3, dict(Colour=3, Own=1)),
        "Join3": ("return float3(A, B, C);", 3, dict(A=1, B=1, C=1)),
        "Join2": ("return float2(A, B);", 2, dict(A=1, B=1)),
        "GroundColour": (GROUND_COLOUR, 3, ground),
        "GroundNormal": (ground_normal(pw_shaders.FRAME), 3, ground),
        "GroundRough": (GROUND_ROUGH, 1, ground),
        "WaterNormal": (WATER_NORMAL, 3, water),
        "WaterColour": (WATER_COLOUR, 3, water),
        "WaterRough": (WATER_ROUGH, 1, water),
    }


# (title, body, result size, {input: size}), the same table shape as pw_shaders.NODES.
NODES = build_nodes()


def main():
    sys.dont_write_bytecode = True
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
