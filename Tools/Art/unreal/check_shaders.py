"""Checks the material HLSL without Unreal: compiles every Custom node with the Windows SDK's dxc as HLSL 2018 and 2021, then runs
the very same projection text as C++ (cl.exe) on walls at many angles. Usage: python check_shaders.py <work folder>"""
import glob
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pw_shaders as sh  # noqa: E402

# Unreal's Platform.ush offers select() for every version; HLSL 2021 has its own.
SHIM = """
#if __HLSL_VERSION < 2021
float2 select(bool2 c, float2 a, float2 b) { return float2(c.x ? a.x : b.x, c.y ? a.y : b.y); }
#endif
"""


def kind(size):
    return "float" if size == 1 else f"float{size}"


def hlsl():
    text, calls, at = SHIM, [], 0
    for title, (body, size, pins) in sh.NODES.items():
        text += f"{kind(size)} {title}Fn({', '.join(f'{kind(n)} {p}' for p, n in pins.items())})\n{{\n{body}\n}}\n"
        args = []
        for n in pins.values():
            args.append(f"In[{at}].{'xyzw'[:n]}")
            at += 1
        total = f"{title}Fn({', '.join(args)})"
        calls.append(f"Out += dot({total}, 1.0);" if size > 1 else f"Out += {total};")
    return (text + f"cbuffer Cb {{ float4 In[{at}]; }};\nfloat4 main() : SV_Target\n{{\nfloat Out = 0.0;\n" + "\n".join(calls)
            + "\nreturn Out;\n}\n")


CPP = r"""
#include <cmath>
#include <cstdio>
#include <algorithm>
struct float2 { float x, y; float2(float a, float b) : x(a), y(b) {} };
struct float3 { float x, y, z; float3(float a, float b, float c) : x(a), y(b), z(c) {} };
static float2 operator*(float2 a, float s) { return {a.x * s, a.y * s}; }
static float2 operator/(float2 a, float s) { return {a.x / s, a.y / s}; }
static float3 operator*(float3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static float3 operator+(float3 a, float3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static float3 operator-(float3 a, float3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static float3 normalize(float3 a) { return a * (1.0f / std::sqrt(dot(a, a))); }
static float2 lerp(float2 a, float2 b, float t) { return {a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t}; }
static float3 lerp(float3 a, float3 b, float t) { return a + (b - a) * t; }
using std::max; using std::sqrt; using std::sin; using std::cos; using std::round; using std::atan2;
static float max(float a, double b) { return a > float(b) ? a : float(b); }
#pragma warning(disable : 4244 4305 4838)
static float2 Project(float3 P, float3 N, float2 MeshUV, float UseMesh, float Tile) { @PROJECT@ }
static float3 World(float3 S, float3 N, float3 MeshN, float UseMesh) { @WORLD@ }
int bad = 0;
static void expect(bool ok, const char* what, double a, double b) { if (!ok) { ++bad; std::printf("BAD %s %.5f %.5f\n", what, a, b); } }
int main()
{
    const float Pi = 3.14159265f;
    double worst = 0, worstV = 0, cross = 0, worstN = 0;
    for (int deg = -180; deg <= 180; ++deg) for (int tilt = -60; tilt <= 75; tilt += 5)
    {
        float a = deg * Pi / 180, t = tilt * Pi / 180;
        float3 N(cos(a) * cos(t), sin(a) * cos(t), sin(t)), T(-sin(a), cos(a), 0), B(cos(a) * sin(t), sin(a) * sin(t), -cos(t));
        float3 P(3000, -2000, 700);
        float2 o = Project(P, N, {0, 0}, 0, 1), u = Project(P + T * 100, N, {0, 0}, 0, 1), v = Project(P + B * 100, N, {0, 0}, 0, 1);
        double su = std::hypot(u.x - o.x, u.y - o.y), sv = std::hypot(v.x - o.x, v.y - o.y);
        double area = (u.x - o.x) * (v.y - o.y) - (u.y - o.y) * (v.x - o.x);
        if (tilt == 0) { worst = std::max(worst, std::fabs(su - 1)); worstV = std::max(worstV, std::fabs(sv - 1)); }
        cross = std::max(cross, std::fabs(su - 1) + std::fabs(sv - 1));
        expect(area > 0.97, "area or mirrored", deg, area);
        if (tilt == 0) expect(std::fabs((v.y - o.y) - 1) < 1e-3 && std::fabs(v.x - o.x) < 1e-3, "V is not straight down", deg, v.y - o.y);
        float3 w = World({0, 0, 1}, N, {0, 0, 0}, 0); worstN = std::max(worstN, (double)std::sqrt(dot(w - N, w - N)));
        float3 x = World({0.6f, 0, 0.8f}, N, {0, 0, 0}, 0); expect(std::fabs(dot(x, T) - 0.6) < 0.06 && std::fabs(dot(x, N) - 0.8) < 1e-3, "normal X", deg, dot(x, T));
    }
    // The four box faces must look as they did before the change.
    const float3 P(1234, -567, 890);
    float2 xp = Project(P, {1, 0, 0}, {0, 0}, 0, 1), xm = Project(P, {-1, 0, 0}, {0, 0}, 0, 1), yp = Project(P, {0, 1, 0}, {0, 0}, 0, 1), ym = Project(P, {0, -1, 0}, {0, 0}, 0, 1);
    expect(std::fabs(xp.x + 5.67) < 1e-3 && std::fabs(xp.y + 8.9) < 1e-3, "+X face", xp.x, xp.y);
    expect(std::fabs(xm.x - 5.67) < 1e-3 && std::fabs(xm.y + 8.9) < 1e-3, "-X face", xm.x, xm.y);
    expect(std::fabs(yp.x + 12.34) < 1e-3 && std::fabs(yp.y + 8.9) < 1e-3, "+Y face", yp.x, yp.y);
    expect(std::fabs(ym.x - 12.34) < 1e-3 && std::fabs(ym.y + 8.9) < 1e-3, "-Y face", ym.x, ym.y);
    // Flat faces, up and down, and nearly flat ones, read world X and Y.
    for (float z : {1.0f, -1.0f}) for (float lean : {0.0f, 0.05f, 0.15f})
    {
        float2 f = Project(P, normalize(float3(lean, -lean * 0.5f, z)), {0, 0}, 0, 1);
        expect(std::fabs(f.x - 12.34) < 1e-3 && std::fabs(f.y + 5.67) < 1e-3, "flat", f.x, f.y);
    }
    // Both spellings of the direction -X give one texture.
    float2 a = Project(P, {-1, 1e-7f, 0}, {0, 0}, 0, 1), b = Project(P, {-1, -1e-7f, 0}, {0, 0}, 0, 1);
    expect(std::fabs(a.x - b.x) < 1e-3, "seam at -X", a.x, b.x);
    float2 m = Project(P, {1, 0, 0}, {3, 4}, 1, 2); expect(m.x == 1.5f && m.y == 2.5f, "mesh UV", m.x, m.y);  // V = 1 - (1 - 4) / 2
    std::printf("walls at 361 angles: worst U stretch %.4f %%, V %.4f %%; with slopes %.3f %%; plain normal error %.6f; %d bad\n",
                worst * 100, worstV * 100, cross * 100, worstN, bad);
    return bad ? 1 : 0;
}
"""


def main():
    work = sys.argv[1]
    os.makedirs(work, exist_ok=True)
    failed = False
    source = os.path.join(work, "nodes.hlsl")
    with open(source, "w", encoding="utf-8") as handle:
        handle.write(hlsl())
    found = sorted(glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\dxc.exe"))
    if not found:
        raise SystemExit("dxc.exe not found")
    for version in ("2018", "2021"):
        done = subprocess.run([found[-1], "-T", "ps_6_6", "-HV", version, "-E", "main", source, "-Fo", source + ".bin"], capture_output=True, text=True)
        failed |= done.returncode != 0
        print(f"HLSL {version}: {'compiles, ' + str(len(sh.NODES)) + ' nodes' if done.returncode == 0 else done.stderr[:1500]}")
    cpp = os.path.join(work, "frame.cpp")
    with open(cpp, "w", encoding="utf-8") as handle:
        handle.write(CPP.replace("@PROJECT@", sh.PROJECT).replace("@WORLD@", sh.TO_WORLD))
    vcvars = sorted(glob.glob(r"D:\VS\BuildTools\VC\Auxiliary\Build\vcvars64.bat") + glob.glob(r"C:\Program Files*\Microsoft Visual Studio\*\*\VC\Auxiliary\Build\vcvars64.bat"))
    if not vcvars:
        print("cl.exe not found: the projection was compiled but not run")
        return 1
    done = subprocess.run(f'"{vcvars[0]}" >nul && cl /nologo /EHsc /O1 /std:c++17 frame.cpp /Fe:frame.exe', shell=True, cwd=work, capture_output=True, text=True)
    if done.returncode:
        print(done.stdout[-2500:], done.stderr[-500:])
        return 1
    run = subprocess.run([os.path.join(work, "frame.exe")], capture_output=True, text=True)
    print(run.stdout.strip()[-2000:])
    return 1 if failed or run.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
