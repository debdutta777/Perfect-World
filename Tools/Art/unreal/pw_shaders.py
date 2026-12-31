"""The HLSL of the Perfect World materials, as text only, so that check_shaders.py can compile and run it without Unreal.

Every block is the body of one Custom node. Two rules keep them safe on Unreal 5.9: vector conditions use select(), because Lumen's
card capture and some Nanite shaders are compiled as HLSL 2021, where "vector ? a : b" is an error; and FRAME uses no swizzles,
so the same text also compiles as C++ in the test.
"""

# The texture frame of a face with world normal N. T is the direction of U, B the direction of V (image down).
#   wall or slope: T = cross(up, H) with H the horizontal heading of N, so T is unit length and lies in the wall at any angle;
#                  B points down the slope and is exactly (0, 0, -1) on an upright wall. UV = (dot(P, T), dot(P, B)) = (.., -P.z).
#   flat (N within about 11.5 degrees of up or down): there is no heading, so T and B are world X and Y.
# Heading and tilt are rounded to 1/64 and 1/32 of a turn. P is thousands of centimetres long, so a normal that varies over a bevel
# or a round column would otherwise slide the texture by metres. Rounding costs a stretch of 0.12 % (heading) and 0.5 % (tilt).
# Limit: on a round wall the texture jumps sideways at every step, 5.625 degrees apart. check_kit.py --seams lists where. Bent sheets use
# the mesh UV for that reason (BENT in pw_plan.py); any other round piece that shows it needs UseMeshUV in its surface row.
FRAME = """
float Level = sqrt(N.x * N.x + N.y * N.y);
float3 T = float3(1.0, 0.0, 0.0);
float3 B = float3(0.0, 1.0, 0.0);
if (Level >= 0.2)
{
    float HeadStep = 0.0981747704;
    float TiltStep = 0.1963495408;
    float Turn = round(atan2(N.y, N.x) / HeadStep);
    float Yaw = (Turn < -31.5 ? 32.0 : Turn) * HeadStep;
    float Tilt = round(atan2(N.z, Level) / TiltStep) * TiltStep;
    T = float3(-sin(Yaw), cos(Yaw), 0.0);
    B = float3(cos(Yaw) * sin(Tilt), sin(Yaw) * sin(Tilt), -cos(Tilt));
}
"""

# Unreal's importer turns V round (1 - V) while it is still in metres. The tile must be scaled from the bottom of the picture, as Blender
# does it, or every mesh shows another part of the texture than on its sheet: shifted by 1 - 1 / Tile of the picture.
PROJECT = FRAME + """
float2 UV = float2(dot(P, T), dot(P, B)) * 0.01 / max(Tile, 0.01);
float2 Own = float2(MeshUV.x / max(Tile, 0.01), 1.0 - (1.0 - MeshUV.y) / max(Tile, 0.01));
return lerp(UV, Own, UseMesh);
"""


def noise_uv(metres_u, metres_v):
    return FRAME + f"\nreturn float2(dot(P, T) / {metres_u * 100.0:.1f}, dot(P, B) / {metres_v * 100.0:.1f});\n"


def spread(name):  # the set weather_noise already has the wide spread; the old noise had to be stretched here
    return name


# How wet a point really is: the weather's wetness, but not inside the boxes that have a roof (centre and half size in cm, all turned alike).
SOAK = """
float Dry = 0.0;
float4 Rooms[4] = { DryA, DryB, DryC, DryD };
for (int I = 0; I < 4; ++I)
{
    float2 Away = P.xy - Rooms[I].xy;
    float2 Own = abs(float2(Away.x * DryTurn.x + Away.y * DryTurn.y, Away.y * DryTurn.x - Away.x * DryTurn.y));
    Dry = max(Dry, step(Own.x, Rooms[I].z) * step(Own.y, Rooms[I].w) * step(P.z, DryTurn.z));
}
return Wet * (1.0 - Dry);
"""

# Standing water after rain: x how much of the point is under water, yz the slope of the rings that falling drops make. Puddles lie where the
# slow noise and the stone itself are low, so they follow joints and hollows. Rings are drawn within 25 m of the eye only.
PUDDLE = f"""
float Level = saturate((abs(N.z) - 0.90) * 20.0) * step(0.0, N.z);
if (Wet * Level < 0.02) return float3(0.0, 0.0, 0.0);
float Slow = {spread("Noise0")} * 0.55 + {spread("Noise1")} * 0.45;
float Low = Slow * 0.88 + High * 0.12;
float Pool = Level * smoothstep(0.62, 0.40, Low) * saturate((Wet - 0.35) * 2.0);
float2 Rings = float2(0.0, 0.0);
float Near = saturate(1.0 - distance(P, Cam) / 2500.0) * Rain;
if (Near > 0.01)
{{
    for (int K = 0; K < 3; ++K)
    {{
        float2 Q = P.xy / (13.0 + 9.0 * K) + K * 0.37;
        float2 C = floor(Q), F = frac(Q) - 0.5;
        float3 H = frac(sin(float3(dot(C, float2(12.9898, 78.233)), dot(C, float2(39.346, 11.135)), dot(C, float2(73.156, 52.235)))) * 43758.5453);
        float Age = frac(T * (1.1 + 0.5 * H.x) + H.z);
        float2 D = F - (H.xy - 0.5) * 0.4;
        float R = length(D);
        float Wave = sin((R - Age * 0.42) * 55.0) * exp(-abs(R - Age * 0.42) * 24.0) * (1.0 - Age) * step(0.35, H.y);
        Rings += D / max(R, 0.02) * Wave;
    }}
}}
return float3(Pool, Rings * Near * (0.10 + 0.30 * Pool));
"""

# A film of water fills the small bumps; a puddle has none, only rings.
BEND = "float Calm = lerp(1.0, 0.45, Wet) * (1.0 - 0.96 * Pool.x); return float3(S.xy * Strength * Calm + Pool.yz, S.z);"

# Turns the sampled normal S (already scaled by NormalStrength) into world space. World-mapped faces use the frame above, squared up
# against the real normal, so that bevels keep their shading. Mesh-mapped faces use the mesh's own tangents (MeshN).
TO_WORLD = FRAME + """
float3 TT = normalize(T - N * dot(N, T));
float3 BB = B - N * dot(N, B);
BB = normalize(BB - TT * dot(TT, BB));
float3 W = TT * S.x + BB * S.y + N * S.z;
return normalize(lerp(W, MeshN, UseMesh));
"""

# Rain streaks fall from the top of a wall, dirt splashes up from the ground, and everything varies slowly over metres. The noise is the
# height channel of the set weather_noise: clouds of all sizes with a mean of 0.5 and a deviation of 0.21.
WEATHER = """
float Wall = 1.0 - saturate((abs(N.z) - 0.35) * 4.0);
float Slow = Noise0 * 0.6 + Noise1 * 0.4;
float Streak = saturate((StreakTex - 0.42) * 2.4) * Wall * Streaks;
float Up = saturate(1.0 - (P.z - GroundZ) / 75.0);
float Splash = Wall * Splashes * saturate(Up * 1.5 - 0.5 + (Slow - 0.5) * 1.4);
// Rain and soot lie on the tops of cornices and sills, never on a floor one walks on.
float Top = saturate((N.z - 0.40) * 4.0) * saturate((P.z - GroundZ - 520.0) / 80.0) * saturate(Streaks * 4.0) * (0.45 + 0.75 * Slow);
Splash = max(Splash, Top);
float Macro = 1.0 + (Slow - 0.5) * 2.0 * MacroAmount;
return float4(Macro, Streak, Splash, Wall);
"""

# BC alpha is the share of paint in a texel. In a small mip a texel beside a chip is part paint and part rust; Own, the mean colour of what
# lies under the paint, tells the two apart, so that the tint reaches all of the paint and nothing else. Without this step the pale
# paint of the texture shows untinted round every chip. Whole is 1 for a texture whose mask is empty: all of it takes the
# tint, and only its light and dark are kept, because dividing a brown photo by its mean brown turns every small shift of hue into vivid
# green and pink (the steel plates of the bridge looked mossy). Rust is rust in low places (LowWear): x how much, y stain round it, z its tone.
COLOUR = """
float Share = max(BC.a, Whole);
float3 Seen = lerp(BC.rgb, dot(BC.rgb, float3(0.2126, 0.7152, 0.0722)) * float3(1.0, 1.0, 1.0), Whole);
float3 Paint = clamp(Seen - Own * (1.0 - Share), 0.0, Share * 1.2);
float3 C = lerp(BC.rgb, Paint * Tint * TintNorm + (Seen - Paint), TintAmount);
C *= W.x;
C = lerp(C, C * float3(0.55, 0.42, 0.34), Rust.y * 0.8);
C = lerp(C, lerp(float3(0.022, 0.013, 0.009), float3(0.155, 0.060, 0.022), Rust.z), Rust.x);
C = lerp(C, C * float3(0.42, 0.40, 0.36), W.y * 0.75);
C = lerp(C, C * float3(0.50, 0.46, 0.38), W.z * 0.80);
float Porous = saturate(Rough * 1.25 - 0.2);
return C * lerp(1.0, lerp(0.92, 0.58, Porous), Wet);
"""

# Detail 0 gives one even roughness: the look without a roughness map. Slow is the same slow noise that varies the colour: feet and wheels polish
# some patches and leave others dull.
ROUGH = """
float R = saturate(ORMH.g + Bias + W.y * 0.06 + W.z * 0.05);
float Flat = 1.0 - W.w;
float Slow = clamp((W.x - 1.0) / max(2.0 * MacroAmount, 0.02), -0.5, 0.5);
R = saturate(R + Flat * Slow * 0.34 + (0.5 - ORMH.a) * 0.10);
R = lerp(saturate(R + Rust.y * 0.12), 0.88, Rust.x);
float Film = lerp(R, max(R * lerp(0.38, 0.72, W.w), 0.10), Wet);
float Even = lerp(0.70, 0.38, Wet * Flat);
return lerp(Even, lerp(Film, 0.035, Pool.x), Detail);
"""

# Real relief: only joints and hollows go down (1 is the drawn face), so a wall never leaves its collision and pieces that touch still touch.
DEEP = "return lerp(1.0, pow(saturate(High * Gain), 1.6), Amount * On);"
HIDE = "return lerp(1.0, Occlusion, On);"

# Rust where water stands: along the bottom of a painted sheet. Height is centimetres above the pivot, which is the ground or the foot of
# the piece. At Base an Amount of 0.55 eats an eighth of the sheet and 0.9 over a third; it thins out over Span and ends in single spots.
# Two noises mixed vary less than one (deviation 0.11), so the mix is spread out again: without that hardly a spot appeared. The noise lies in the
# mesh's own UV, in metres, so it does not swim over anything that moves.
LOW_WEAR = """
float Low = saturate(1.0 - (Height - Base) / max(Span, 1.0));
float N = (NoiseA * 0.55 + NoiseB * 0.45 - 0.5) * 1.9 + 0.5;
float Gate = 1.02 - 0.50 * Amount * Low * sqrt(Low);
float Eaten = smoothstep(Gate, Gate + 0.05, N);
return float3(Eaten, smoothstep(Gate - 0.16, Gate, N) * (1.0 - Eaten), NoiseB) * step(0.001, Amount * Low);
"""

NO_WEAR = "return float3(0.0, 0.0, 0.0) * Zero;"

# Two doors of one kind must not carry the same marks in the same places. The pivot of a piece picks another part of its texture (x, y, in
# metres) and a slightly lighter or darker coat (z). Pivots are rounded to 10 cm, off the grid lines on which pieces usually stand. Only
# for things that stay where they are: on a moving thing the texture would crawl.
OBJECT_SHIFT = """
float3 Cell = floor(Pivot * 0.1 + float3(0.37, 0.41, 0.43));
float3 Hash = frac(sin(float3(dot(Cell, float3(12.9898, 78.233, 37.719)), dot(Cell, float3(39.346, 11.135, 83.155)), dot(Cell, float3(73.156, 52.235, 9.151)))) * 43758.5453);
return float3(Hash.xy * 7.3, (Hash.z - 0.5) * 0.30) * Vary;
"""

# Real glass for things one looks through. Thin-translucent shading does the reflection and the tint; what is left is dust: an even, hardly
# visible film. It is lit like any surface, so in full sun 3 % of a pale colour is already as bright as the dark inside of a bus; more
# than that, or blotches, or more towards the edge of vision, makes the pane look smeared with mud.
DUST = "return saturate(Amount * (0.7 + 0.6 * NoiseA));"

PICK_TINT = "return (dot(I, float3(1.0, 1.0, 1.0)) > 0.001 ? I : T) * (1.0 + Shift.z);"

# Old panes are rolled or drawn: never quite flat, so the sky in them bends a little from pane to pane. Slope of about half a degree.
OLD_PANE = """
float3 Slope = float3(sin(P.y * 0.071 + P.z * 0.043) + 0.6 * sin(P.z * 0.127 + P.x * 0.031), sin(P.x * 0.067 - P.z * 0.052) + 0.6 * sin(P.z * 0.113 - P.y * 0.029), 0.8 * sin((P.x + P.y) * 0.083));
return normalize(N + (Slope - N * dot(Slope, N)) * Amount);
"""

# Looks through the pane into an imagined room: intersects the view ray with a box behind the glass, then shades its
# walls, floor and ceiling. Costs a few instructions, needs no geometry, and gives every window depth and parallax.
ROOM = """
float3 V = normalize(P - Cam);
float2 Head = N.xy / max(length(N.xy), 0.001);
float3 U = float3(-Head.y, Head.x, 0.0);
float2 Q = float2(dot(P, U), P.z) / float2(320.0, 300.0);
float2 Cell = floor(Q), F = frac(Q);
float3 D = float3(dot(V, U) / 320.0, V.z / 300.0, max(-dot(V, N), 0.02) / 380.0);
float2 Edge = select(D.xy > 0.0, float2(1.0, 1.0), float2(0.0, 0.0));
float2 Slope = select(abs(D.xy) < 1e-5, float2(1e-5, 1e-5), D.xy);
float3 Far = float3((Edge - F) / Slope, 1.0 / D.z);
float T = min(min(Far.x, Far.y), Far.z);
float3 Hit = float3(F + D.xy * T, D.z * T);
float R = frac(sin(dot(Cell + floor(dot(P, abs(N)) / 900.0), float2(12.9898, 78.233))) * 43758.5453);
float3 Wall = lerp(float3(0.42, 0.36, 0.26), float3(0.24, 0.33, 0.31), R);
float3 Ends = D.y > 0.0 ? float3(0.62, 0.62, 0.62) : float3(0.20, 0.08, 0.06);
float3 C = Far.z <= min(Far.x, Far.y) ? Wall : (Far.x < Far.y ? Wall * 0.8 : Ends);
float Cupboard = step(0.52 + 0.2 * R, Hit.x) * step(Hit.x, 0.80 + 0.12 * R) * step(Hit.y, 0.62) * step(0.93, Hit.z);
C = lerp(C, float3(0.09, 0.05, 0.03), Cupboard);
float Curtain = smoothstep(0.30 + 0.14 * R, 0.24 + 0.14 * R, abs(F.x - (R > 0.5 ? 0.10 : 0.90)));
float Fold = 0.72 + 0.28 * sin(Q.x * 190.0 + sin(Q.y * 5.0) * 1.4);
float3 Cloth = lerp(float3(0.42, 0.13, 0.09), float3(0.50, 0.42, 0.22), frac(R * 7.0)) * Fold;
float Fall = saturate(1.15 - 0.75 * Hit.z);
return float4(lerp(C * Fall, Cloth, Curtain * step(0.35, frac(R * 3.0))), frac(R * 17.0));
"""

# Room.a is the luck of one room: after dark four of ten are lit, always the same ones, each a little warmer or colder.
GLOW = """
float On = step(0.60, Room.a) * NightLit * Night;
float3 Tone = lerp(Lamp, float3(1.0, 0.70, 0.40), frac(Room.a * 7.0) * 0.6);
return Room.rgb * Pane * (Lamp * Lit + Tone * On * (0.55 + 0.9 * frac(Room.a * 5.0)));
"""

# The room by day. It is part of the base colour, so it is as bright as a share Day of whatever light falls on the window: it follows sun,
# cloud and evening by itself. As a glow it would need the daylight in candela: the 0.1 it once had is a hundred thousand times too little.
DAY_ROOM = "return Room.rgb * Pane * Day + float3(0.012, 0.014, 0.015);"

# Lamps that burn only at night (NightOnly 1) are a plain pale thing by day. Switched off, a lamp is milky glass and not a yellow sweet.
BURN = "return Tint * Strength * lerp(1.0, Night, NightOnly);"
UNLIT = "return lerp(lerp(Tint, float3(1.0, 1.0, 1.0), 0.75) * 0.62, DayTint, NightOnly * (1.0 - Night));"

# A prop's texture set is unwrapped for that prop, so it is read straight through UV0 with no tiling, no world projection and
# no streaks or splash. It still gets wet with everything else. BC alpha is opacity here, not a tint mask.
PROP_COLOUR = """
float3 C = BC.rgb * Tint;
float Porous = saturate(Rough * 1.25 - 0.2) * (1.0 - Metal);
return C * lerp(1.0, lerp(0.95, 0.62, Porous), Wet);
"""

PROP_ROUGH = "float R = saturate(Rough + Bias); return lerp(R, max(R * 0.55, 0.08), Wet);"

# Leaves lose a little brightness to the light they pass on; the glow keeps the leaf's own colour, shifted towards yellow.
LEAF_GLOW = "return saturate(BC.rgb * float3(1.25, 1.35, 0.55) * Amount);"

# Leaves that are faces (kit_mahakaran_trees.py). U holds the number of the leaf before the point and the place across the leaf after it.
LEAF_TONE = """
float R = frac(sin(floor(UV.x) * 12.9898 + 4.1) * 43758.5453);
float Across = abs(frac(UV.x) - 0.5) * 2.0;
float Slow = 0.5 + 0.5 * sin(P.x * 0.011 + sin(P.y * 0.013) * 1.7 + P.z * 0.009);
float3 C = lerp(Old, Young, saturate(R * R * 0.75 + Slow * 0.22));
C *= 0.86 + 0.24 * frac(R * 7.31);
C *= 1.0 + 0.30 * (1.0 - smoothstep(0.0, 0.16, Across)) - 0.10 * Across;
return C;
"""
LEAF_LIGHT = "return saturate(C * float3(1.55, 1.60, 0.70) * Amount);"
# Wind: the crown leans slowly, leaves tremble. Everything is in centimetres and starts from the place of the point, so neighbours move together.
WIND = """
float A = dot(P.xy, float2(0.0021, 0.0017));
float S = sin(T * 0.9 + A) + 0.5 * sin(T * 2.1 + A * 2.7 + P.z * 0.004);
float F = sin(T * 5.7 + P.x * 0.050 + P.y * 0.043 + P.z * 0.060) * (0.35 + 0.35 * sin(T * 0.6 + A * 1.9));
return float3(0.82, 0.48, 0.0) * S * Sway * 0.5 + N * F * Sway * 0.45;
"""

# Every node as (title, body, result size, {input: size}): what the masters wire up, and what the test compiles.
NODES = {
    "Project": (PROJECT, 2, dict(P=3, N=3, MeshUV=2, UseMesh=1, Tile=1)),
    "Noise11": (noise_uv(11.0, 11.0), 2, dict(P=3, N=3)),
    "Noise4": (noise_uv(3.7, 3.7), 2, dict(P=3, N=3)),
    "NoiseStreak": (noise_uv(1.6, 17.0), 2, dict(P=3, N=3)),
    "Soak": (SOAK, 1, dict(P=3, Wet=1, DryA=4, DryB=4, DryC=4, DryD=4, DryTurn=4)),
    "Puddle": (PUDDLE, 3, dict(P=3, N=3, Cam=3, T=1, Noise0=1, Noise1=1, High=1, Wet=1, Rain=1)),
    "Deep": (DEEP, 1, dict(High=1, Gain=1, Amount=1, On=1)),
    "Hide": (HIDE, 1, dict(Occlusion=1, On=1)),
    "Bend": (BEND, 3, dict(S=3, Strength=1, Wet=1, Pool=3)),
    "WorldNormal": (TO_WORLD, 3, dict(S=3, N=3, MeshN=3, UseMesh=1)),
    "Weather": (WEATHER, 4, dict(P=3, N=3, Noise0=1, Noise1=1, StreakTex=1, Streaks=1, Splashes=1, MacroAmount=1, GroundZ=1)),
    "ObjectShift": (OBJECT_SHIFT, 3, dict(Pivot=3, Vary=1)),
    "ShiftUV": ("return UV + Shift.xy;", 2, dict(UV=2, Shift=3)),
    "LowWear": (LOW_WEAR, 3, dict(Height=1, NoiseA=1, NoiseB=1, Amount=1, Base=1, Span=1)),
    "NoWear": (NO_WEAR, 3, dict(Zero=1)),
    "Dust": (DUST, 1, dict(NoiseA=1, Amount=1)),
    "OldPane": (OLD_PANE, 3, dict(P=3, N=3, Amount=1)),
    "Colour": (COLOUR, 3, dict(BC=4, Tint=3, TintNorm=3, Own=3, TintAmount=1, Whole=1, W=4, Wet=1, Rough=1, Rust=3)),
    "Roughness": (ROUGH, 1, dict(ORMH=4, W=4, Wet=1, Bias=1, Rust=3, Pool=3, Detail=1, MacroAmount=1)),
    "RustedCoat": ("return Coat * (1.0 - saturate(Rust.x + Rust.y * 0.6));", 1, dict(Coat=1, Rust=3)),
    "InstanceTint": (PICK_TINT, 3, dict(I=3, T=3, Shift=3)),
    "Room": (ROOM, 4, dict(P=3, N=3, Cam=3)),
    "Glow": (GLOW, 3, dict(Room=4, Pane=3, Lamp=3, Lit=1, NightLit=1, Night=1)),
    "DayRoom": (DAY_ROOM, 3, dict(Room=4, Pane=3, Day=1)),
    "Burn": (BURN, 3, dict(Tint=3, Strength=1, NightOnly=1, Night=1)),
    "Unlit": (UNLIT, 3, dict(Tint=3, DayTint=3, NightOnly=1, Night=1)),
    "Bias": ("return (1.0 - On) * 13.0;", 1, dict(On=1)),
    "WetLeaf": ("return lerp(R, R * 0.5, Wet);", 1, dict(R=1, Wet=1)),
    "PropColour": (PROP_COLOUR, 3, dict(BC=4, Tint=3, Rough=1, Metal=1, Wet=1)),
    "PropRoughness": (PROP_ROUGH, 1, dict(Rough=1, Bias=1, Wet=1)),
    "LeafTone": (LEAF_TONE, 3, dict(UV=2, P=3, Old=3, Young=3)),
    "LeafLight": (LEAF_LIGHT, 3, dict(C=3, Amount=1)),
    "Wind": (WIND, 3, dict(P=3, N=3, T=1, Sway=1)),
    "LeafGlow": (LEAF_GLOW, 3, dict(BC=4, Amount=1)),
}
