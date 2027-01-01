#include "UI/SPWCampusPlan.h"

#include "CampusPlan.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "UI/PWStyle.h"

#define LOCTEXT_NAMESPACE "PWCampusPlan"

namespace
{
constexpr float CaMargin = 12.0f;
constexpr float CaMarkRadius = 11.0f;

FColor CaInk(const uint32 Rgb, const uint8 Alpha = 255) { return FColor((Rgb >> 16) & 255, (Rgb >> 8) & 255, Rgb & 255, Alpha); }
FColor CaShade(const FColor Colour, const float Amount)
{
    const auto Part = [Amount](const uint8 V) { return static_cast<uint8>(FMath::Clamp(FMath::RoundToInt(V * Amount), 0, 255)); };
    return FColor(Part(Colour.R), Part(Colour.G), Part(Colour.B), Colour.A);
}

FColor CaGround(const std::string& Use)
{
    if (Use == "running_track") return CaInk(0xA9563F);
    if (Use == "football_ground") return CaInk(0x2F8A5B);
    if (Use == "cricket_ground") return CaInk(0x2B7550);
    if (Use == "hockey_ground") return CaInk(0x2C7F74);
    if (Use == "archery_ground") return CaInk(0x3C7F4C);
    if (Use == "riding_ground") return CaInk(0x9C8156);
    if (Use == "courts") return CaInk(0x2F6E8C);
    if (Use == "hover_court") return CaInk(0x2B3C66);
    if (Use == "swimming_pool") return CaInk(0x7C8F8C);
    if (Use == "pond" || Use == "lake") return CaInk(0x1C7391);
    if (Use == "garden") return CaInk(0x266B4F);
    if (Use == "kitchen_garden") return CaInk(0x5B7440);
    if (Use == "lawn") return CaInk(0x1F5C48);
    if (Use == "assembly_ground") return CaInk(0x8A7C5C);
    if (Use == "pod_stop") return CaInk(0x55696B);
    return CaInk(0x6F6C57);
}

FColor CaTree(const std::string& Species)
{
    if (Species == "krishnachura") return CaInk(0xC4613E);
    if (Species == "jarul") return CaInk(0x9379B4);
    if (Species == "debdaru") return CaInk(0x1E5B44);
    if (Species == "palm") return CaInk(0x5C9A5B);
    if (Species == "neem") return CaInk(0x4A9159);
    if (Species == "banyan" || Species == "rain_tree") return CaInk(0x35804C);
    return CaInk(0x2F7549);
}

/** Each school's own roofs, by the kind of plan it has. */
FColor CaRoof(const std::string& Style)
{
    if (Style == "leaf_roof") return CaInk(0x93BE6C);
    if (Style == "garden_tower") return CaInk(0xCB7355);
    if (Style == "solar_street") return CaInk(0xDDAE4C);
    if (Style == "river_docks") return CaInk(0x7C9CB0);
    if (Style == "stadium_rim") return CaInk(0xD6764A);
    if (Style == "lantern_houses") return CaInk(0x6DB394);
    if (Style == "light_shells") return CaInk(0x8B7DCB);
    if (Style == "sun_petals") return CaInk(0xE2BE4B);
    if (Style == "particle_ring") return CaInk(0x8292A5);
    if (Style == "tree_houses") return CaInk(0xAF8957);
    if (Style == "lake_terraces") return CaInk(0x57ABB5);
    return CaInk(0xE9E1CC);
}

/** Collects smoothed shapes into one list of triangles, drawn in the order they were added. */
struct FCaBrush
{
    TArray<FVector2f>& Points;
    TArray<FColor>& Colours;
    TArray<SlateIndex>& Indices;
    /** One screen pixel in local units: the width of the soft rim. */
    float Pixel;

    SlateIndex Add(const FVector2f& Point, const FColor Colour)
    {
        Points.Add(Point);
        Colours.Add(Colour);
        return static_cast<SlateIndex>(Points.Num() - 1);
    }
    void Triangle(const SlateIndex A, const SlateIndex B, const SlateIndex C) { Indices.Append({A, B, C}); }

    /** A convex outline in either direction. */
    void Convex(const TArray<FVector2f>& Outline, const FColor Colour)
    {
        const int32 Count = Outline.Num();
        if (Count < 3) return;
        const SlateIndex First = static_cast<SlateIndex>(Points.Num());
        for (const FVector2f& Point : Outline) Add(Point, Colour);
        for (int32 Index = 1; Index + 1 < Count; ++Index) Triangle(First, First + Index, First + Index + 1);
        Rim(Outline, Colour);
    }
    /** One pixel that fades to nothing round an outline of any shape. */
    void Rim(const TArray<FVector2f>& Outline, const FColor Colour)
    {
        const int32 Count = Outline.Num();
        double Twice = 0.0;
        for (int32 Index = 0; Index < Count; ++Index) Twice += FVector2f::CrossProduct(Outline[Index], Outline[(Index + 1) % Count]);
        const float Side = Twice >= 0.0 ? 1.0f : -1.0f;
        const FColor Clear(Colour.R, Colour.G, Colour.B, 0);
        const SlateIndex First = static_cast<SlateIndex>(Points.Num());
        for (int32 Index = 0; Index < Count; ++Index)
        {
            const FVector2f In = (Outline[Index] - Outline[(Index + Count - 1) % Count]).GetSafeNormal(), Out = (Outline[(Index + 1) % Count] - Outline[Index]).GetSafeNormal();
            const FVector2f Normal = (FVector2f(In.Y, -In.X) + FVector2f(Out.Y, -Out.X)).GetSafeNormal() * Side;
            Add(Outline[Index], Colour);
            Add(Outline[Index] + Normal * Pixel, Clear);
        }
        for (int32 Index = 0; Index < Count; ++Index)
        {
            const SlateIndex A = First + Index * 2, B = First + ((Index + 1) % Count) * 2;
            Triangle(A, B, A + 1);
            Triangle(B, B + 1, A + 1);
        }
    }
    /** Any simple outline: ears are cut off until nothing is left. A site has a dozen corners, so the plain way is quick enough. */
    void Simple(const TArray<FVector2f>& Outline, const FColor Colour)
    {
        const SlateIndex First = static_cast<SlateIndex>(Points.Num());
        double Twice = 0.0;
        TArray<int32> Left;
        for (int32 Index = 0; Index < Outline.Num(); ++Index)
        {
            Add(Outline[Index], Colour);
            Left.Add(Index);
            Twice += FVector2f::CrossProduct(Outline[Index], Outline[(Index + 1) % Outline.Num()]);
        }
        const float Side = Twice >= 0.0 ? 1.0f : -1.0f;
        const auto Turn = [&Outline, Side](const int32 A, const int32 B, const int32 C) { return FVector2f::CrossProduct(Outline[B] - Outline[A], Outline[C] - Outline[A]) * Side; };
        while (Left.Num() >= 3)
        {
            int32 Ear = INDEX_NONE;
            for (int32 At = 0; At < Left.Num() && Ear == INDEX_NONE; ++At)
            {
                const int32 A = Left[(At + Left.Num() - 1) % Left.Num()], B = Left[At], C = Left[(At + 1) % Left.Num()];
                if (Turn(A, B, C) <= 0.0f) continue;
                const bool bEmpty = !Left.ContainsByPredicate([&](const int32 P)
                { return P != A && P != B && P != C && Turn(A, B, P) >= 0.0f && Turn(B, C, P) >= 0.0f && Turn(C, A, P) >= 0.0f; });
                if (bEmpty) Ear = At;
            }
            if (Ear == INDEX_NONE) Ear = 0; // corners on one line: any of them may go
            Triangle(First + Left[(Ear + Left.Num() - 1) % Left.Num()], First + Left[Ear], First + Left[(Ear + 1) % Left.Num()]);
            Left.RemoveAt(Ear);
        }
        Rim(Outline, Colour);
    }
    void Circle(const FVector2f& Centre, const float Radius, const FColor Colour)
    {
        TArray<FVector2f> Outline;
        const int32 Corners = FMath::Clamp(FMath::RoundToInt(Radius / Pixel * 1.6f), 7, 40);
        for (int32 Index = 0; Index < Corners; ++Index)
        {
            const float Angle = 2.0f * UE_PI * Index / Corners;
            Outline.Add(Centre + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Radius);
        }
        Convex(Outline, Colour);
    }
    void Line(const FVector2f& A, const FVector2f& B, float Width, const FColor Colour)
    {
        const FVector2f Along = (B - A).GetSafeNormal();
        const FVector2f Across = FVector2f(-Along.Y, Along.X) * FMath::Max(Width, Pixel) * 0.5f;
        if (!Along.IsNearlyZero()) Convex({A - Across, B - Across, B + Across, A + Across}, Colour);
    }
    void Lines(const TArray<FVector2f>& Corners, const float Width, const FColor Colour, const bool bClosed, const bool bRound)
    {
        for (int32 Index = 0; Index + (bClosed ? 0 : 1) < Corners.Num(); ++Index) Line(Corners[Index], Corners[(Index + 1) % Corners.Num()], Width, Colour);
        if (bRound && Width > Pixel * 2.0f) for (const FVector2f& Corner : Corners) Circle(Corner, Width * 0.5f, Colour);
    }
};

const PerfectWorld::CampusBuilding* CaBuildingWith(const PerfectWorld::CampusPlan& Plan, const std::string_view Use)
{
    for (const PerfectWorld::CampusBuilding& Building : Plan.Buildings)
        for (const PerfectWorld::CampusRooms& Rooms : Building.Rooms) if (Rooms.Use == Use && Rooms.Count > 0) return &Building;
    return nullptr;
}

FVector2D CaPoint(const PerfectWorld::CampusPoint& Point) { return FVector2D(Point.X, Point.Y); }
} // namespace

TArray<FPWCampusMark> PWCampus::Marks(const PerfectWorld::CampusPlan& Plan)
{
    TArray<FPWCampusMark> Found;
    const auto Building = [&Plan, &Found](const std::string_view Use, const FText& Name)
    {
        const PerfectWorld::CampusBuilding* Where = CaBuildingWith(Plan, Use);
        if (Where == nullptr) return;
        const PerfectWorld::CampusWing* Widest = nullptr;
        for (const PerfectWorld::CampusWing& Wing : Where->Wings)
            if (Widest == nullptr || static_cast<int64>(Wing.LengthCm) * Wing.DepthCm > static_cast<int64>(Widest->LengthCm) * Widest->DepthCm) Widest = &Wing;
        if (Widest != nullptr) Found.Add({CaPoint(Widest->Centre), Name});
    };
    const auto Ground = [&Plan, &Found](const std::string_view Use, const FText& Name)
    { if (const PerfectWorld::CampusGround* Where = Plan.FindGround(Use)) Found.Add({CaPoint(Where->Centre), Name}); };

    for (const PerfectWorld::CampusGate& Gate : Plan.Gates) if (Gate.Role == "main") Found.Add({CaPoint(Gate.Position), LOCTEXT("Gate", "Main gate")});
    if (const PerfectWorld::CampusDevice* Spire = Plan.FindDevice("heart_spire")) Found.Add({CaPoint(Spire->Position), LOCTEXT("Spire", "Heart spire")});
    Ground("pod_stop", LOCTEXT("Pods", "Pod stop"));
    Building("library", LOCTEXT("Library", "Living library"));
    Building("practice_hall", LOCTEXT("Practice", "Practice arena"));
    Building("glasshouse", LOCTEXT("Glasshouse", "Glasshouse"));
    Ground("running_track", LOCTEXT("Track", "Track and football"));
    Ground("cricket_ground", LOCTEXT("Cricket", "Cricket ground"));
    Ground("swimming_pool", LOCTEXT("Pool", "Swimming pool"));
    Ground("hover_court", LOCTEXT("Hover", "Hover court"));
    return Found;
}

void SPWCampusPlan::Construct(const FArguments& InArgs)
{
    Plan = InArgs._Plan;
    Height = InArgs._Height;
    if (Plan.IsValid())
    {
        Marks = PWCampus::Marks(*Plan);
        Roof = CaRoof(Plan->Style);
        FBox2D Bounds(ForceInit);
        for (const PerfectWorld::CampusPoint& Corner : Plan->Boundary) Bounds += CaPoint(Corner);
        if (Bounds.bIsValid) { Low = Bounds.Min; High = Bounds.Max; }
    }
#if WITH_ACCESSIBILITY
    SetAccessibleBehavior(EAccessibleBehavior::NotAccessible); // the page says the same in words beside it
#endif
}

FVector2D SPWCampusPlan::ComputeDesiredSize(float) const
{
    const float Tall = Height.Get(320.0f);
    return FVector2D((Tall - 2.0f * CaMargin) * (High.X - Low.X) / FMath::Max(1.0, High.Y - Low.Y) + 2.0f * CaMargin, Tall);
}

void SPWCampusPlan::Draw(const FVector2f& Size, const float Pixel) const
{
    using namespace PerfectWorld;
    Points.Reset();
    Colours.Reset();
    Indices.Reset();
    DrawnSize = Size;
    DrawnPixel = Pixel;
    FCaBrush Brush{Points, Colours, Indices, Pixel};
    const float K = static_cast<float>(FMath::Min((Size.X - 2.0 * CaMargin) / (High.X - Low.X), (Size.Y - 2.0 * CaMargin) / (High.Y - Low.Y)));
    const FVector2D Middle = (Low + High) * 0.5;
    const auto At = [&](const double X, const double Y) { return FVector2f(static_cast<float>(Size.X * 0.5 + (X - Middle.X) * K), static_cast<float>(Size.Y * 0.5 - (Y - Middle.Y) * K)); };
    const auto Place = [&At](const CampusPoint& Point) { return At(Point.X, Point.Y); };
    const auto Shape = [&Place](const std::vector<CampusPoint>& Corners)
    {
        TArray<FVector2f> Result;
        for (const CampusPoint& Corner : Corners) Result.Add(Place(Corner));
        return Result;
    };

    const TArray<FVector2f> Site = Shape(Plan->Boundary);
    Brush.Simple(Site, CaInk(0x174A40));
    const auto Grounds = [&](const TFunctionRef<bool(const CampusGround&)> Wanted)
    {
        for (const CampusGround& Ground : Plan->Grounds)
            if (Wanted(Ground)) Brush.Convex(Shape(Ground.Outline), CaGround(Ground.Use));
    };
    Grounds([](const CampusGround& G) { return G.Surface == CampusSurface::Soft && G.InsideId.empty(); });
    for (const CampusGround& Ground : Plan->Grounds)
        if (Ground.Surface == CampusSurface::Water && Ground.Use != "swimming_pool")
        {
            const TArray<FVector2f> Edge = Shape(Ground.Outline);
            Brush.Convex(Edge, CaGround(Ground.Use));
            Brush.Lines(Edge, Pixel * 1.5f, CaInk(0x63C3D8, 150), true, false);
        }
    Grounds([](const CampusGround& G) { return G.Surface == CampusSurface::Soft && !G.InsideId.empty(); }); // islands
    Grounds([](const CampusGround& G) { return G.Surface == CampusSurface::Paved && G.Use != "swimming_pool"; });
    for (const CampusPath& Path : Plan->Paths)
        Brush.Lines(Shape(Path.Points), Path.WidthCm * K, Path.Kind == "road" ? CaInk(0x74868A) : Path.Kind == "deck" ? CaInk(0xB5925C) : CaInk(0xA79C7C), false, true);

    const FColor White(255, 255, 255, 170);
    for (const CampusGround& Ground : Plan->Grounds)
    {
        if (Ground.Surface != CampusSurface::Field && Ground.Use != "swimming_pool") continue;
        const TArray<FVector2f> Edge = Shape(Ground.Outline);
        Brush.Convex(Edge, CaGround(Ground.Use));
        const double Angle = FMath::DegreesToRadians(static_cast<double>(Ground.TurnDegrees)), Co = FMath::Cos(Angle), Si = FMath::Sin(Angle);
        const auto In = [&](const double U, const double V) { return At(Ground.Centre.X + U * Co - V * Si, Ground.Centre.Y + U * Si + V * Co); };
        const auto Rect = [&In](const double U0, const double V0, const double U1, const double V1) { return TArray<FVector2f>{In(U0, V0), In(U1, V0), In(U1, V1), In(U0, V1)}; };
        const double W = Ground.WidthCm, D = Ground.DepthCm;
        const float Thin = FMath::Max(Pixel, 28.0f * K);
        if (Ground.Use == "running_track")
        {
            for (const double Inset : {300.0, 600.0})
            {
                TArray<FVector2f> Lane;
                const double R = D * 0.5 - Inset, Straight = (W - D) * 0.5;
                for (int32 Step = 0; Step < 24; ++Step)
                {
                    const double A = -UE_DOUBLE_HALF_PI + UE_DOUBLE_PI * (Step % 12) / 11.0 + (Step >= 12 ? UE_DOUBLE_PI : 0.0);
                    Lane.Add(In((Step >= 12 ? -Straight : Straight) + R * FMath::Cos(A), R * FMath::Sin(A)));
                }
                Brush.Lines(Lane, Thin * 0.8f, FColor(255, 255, 255, 90), true, false);
            }
        }
        else if (Ground.Use == "football_ground" || Ground.Use == "hockey_ground")
        {
            Brush.Lines(Rect(-W * 0.5, -D * 0.5, W * 0.5, D * 0.5), Thin, White, true, false);
            Brush.Line(In(0, -D * 0.5), In(0, D * 0.5), Thin, White);
            TArray<FVector2f> Ring;
            for (int32 Step = 0; Step < 24; ++Step) Ring.Add(In(915.0 * FMath::Cos(UE_DOUBLE_TWO_PI * Step / 24), 915.0 * FMath::Sin(UE_DOUBLE_TWO_PI * Step / 24)));
            Brush.Lines(Ring, Thin, White, true, false);
        }
        else if (Ground.Use == "cricket_ground")
        {
            Brush.Lines(Edge, Thin, FColor(255, 255, 255, 110), true, false);
            Brush.Convex(Rect(-160, -1100, 160, 1100), CaInk(0xC9B581));
        }
        else if (Ground.Use == "courts" || Ground.Use == "hover_court")
        {
            const bool bHover = Ground.Use == "hover_court";
            const int32 Count = bHover ? 1 : FMath::Max(1, FMath::RoundToInt(W / 1900.0));
            const double Half = bHover ? W * 0.5 - 250.0 : 750.0, Deep = bHover ? D * 0.5 - 250.0 : FMath::Min(D * 0.5 - 200.0, 1400.0);
            const FColor Ink = bHover ? CaInk(0x53D9CA) : White;
            for (int32 Court = 0; Court < Count; ++Court)
            {
                const double U = (Court + 0.5) * W / Count - W * 0.5;
                Brush.Lines(Rect(U - Half, -Deep, U + Half, Deep), Thin, Ink, true, false);
                Brush.Line(bHover ? In(U, -Deep) : In(U - Half, 0), bHover ? In(U, Deep) : In(U + Half, 0), Thin, Ink);
            }
        }
        else if (Ground.Use == "swimming_pool")
        {
            const double A = W * 0.5 - 300.0, B = D * 0.5 - 400.0;
            Brush.Convex(Rect(-A, -B, A, B), CaInk(0x4FD0E3));
            for (int32 Lane = 1; Lane < 6; ++Lane) Brush.Line(In(-A, -B + Lane * B / 3.0), In(A, -B + Lane * B / 3.0), Pixel, FColor(255, 255, 255, 110));
        }
    }

    const auto Tree = [&](const CampusTree& One)
    {
        const FVector2f Centre = Place(One.Position);
        const float R = FMath::Max(Pixel, One.CanopyRadiusCm * K);
        Brush.Circle(Centre + FVector2f(R * 0.22f, R * 0.3f), R, CaInk(0x031418, 70));
        const FColor Leaf = CaTree(One.Species);
        Brush.Circle(Centre, R, CaShade(Leaf, 0.82f));
        Brush.Circle(Centre - FVector2f(R * 0.18f, R * 0.2f), R * 0.66f, CaShade(Leaf, 1.12f));
    };
    for (const CampusTree& One : Plan->Trees) if (!One.IsLandmark) Tree(One);

    // Roofs: a soft shadow by height, the school's colour, a lit ridge. The practice arena is the same blue everywhere.
    for (const CampusBuilding& Building : Plan->Buildings)
        for (const CampusWing& Wing : Building.Wings)
        {
            const float Drop = FMath::Clamp(Building.HeightCm * 0.45f * K, Pixel, 9.0f);
            TArray<FVector2f> Shadow = Shape(Wing.Outline);
            for (FVector2f& Corner : Shadow) Corner += FVector2f(Drop * 0.8f, Drop);
            Brush.Convex(Shadow, CaInk(0x031418, 120));
        }
    for (const CampusBuilding& Building : Plan->Buildings)
        for (const CampusWing& Wing : Building.Wings)
        {
            FColor Tile = Building.Id == "practice_hall" ? CaInk(0x46568A) : Building.Id == "glasshouse" ? CaInk(0x7FC9B4) : Building.IsHall ? CaShade(Roof, 0.78f) : Roof;
            if (Wing.IsArcade) Tile = CaShade(Tile, 1.2f);
            const TArray<FVector2f> Edge = Shape(Wing.Outline);
            Brush.Convex(Edge, Tile);
            Brush.Lines(Edge, Pixel * 1.2f, CaShade(Tile, 0.55f), true, false);
            if (Edge.Num() == 4)
            {
                const double Angle = FMath::DegreesToRadians(static_cast<double>(Wing.TurnDegrees));
                const FVector2D Along = FVector2D(FMath::Cos(Angle), FMath::Sin(Angle)) * (Wing.LengthCm * 0.5 - FMath::Min(Wing.DepthCm * 0.5, Wing.LengthCm * 0.4));
                Brush.Line(At(Wing.Centre.X - Along.X, Wing.Centre.Y - Along.Y), At(Wing.Centre.X + Along.X, Wing.Centre.Y + Along.Y), FMath::Max(Pixel, 90.0f * K), CaShade(Tile, 1.32f));
            }
        }
    for (const CampusTree& One : Plan->Trees) if (One.IsLandmark) Tree(One);

    const FColor Teal = CaInk(0x53D9CA);
    for (const CampusDevice& Device : Plan->Devices)
    {
        if (Device.Kind == "canopy")
        {
            const TArray<FVector2f> Edge = Shape(Device.Outline);
            Brush.Convex(Edge, CaInk(0xFFE3A6, 46));
            Brush.Lines(Edge, Pixel * 1.5f, CaInk(0xFFE3A6, 190), true, false);
        }
        else if (Device.Kind == "rain_veil")
        {
            if (const CampusGround* Kept = Plan->FindGround(Device.GroundId == "running_track" ? "running_track" : "assembly_ground"))
                Brush.Lines(Shape(Kept->Outline), Pixel * 1.6f, CaInk(0x53D9CA, 210), true, false);
        }
        else if (Device.Kind == "floating_bridge")
        {
            Brush.Line(Place(Device.From), Place(Device.To), 420.0f * K, CaInk(0x0C3B42));
            Brush.Line(Place(Device.From), Place(Device.To), FMath::Max(Pixel * 1.5f, 200.0f * K), Teal);
        }
        else if (Device.Kind == "heart_spire")
        {
            const FVector2f Centre = Place(Device.Position);
            const float R = FMath::Max(Pixel * 3.0f, Device.RadiusCm * K);
            Brush.Circle(Centre, R * 3.4f, CaInk(0x53D9CA, 40));
            Brush.Circle(Centre, R * 2.1f, CaInk(0x53D9CA, 90));
            Brush.Circle(Centre, R, CaInk(0xD8FFF8));
        }
    }
    Brush.Lines(Site, Pixel * 2.0f, CaInk(0xE0B566), true, true);
    for (const CampusGate& Gate : Plan->Gates)
        Brush.Circle(Place(Gate.Position), Gate.Role == "main" ? 6.0f : 4.0f, Gate.Role == "side" ? CaInk(0xB9CBC6) : CaInk(0xFFE3A6));
    for (const FPWCampusMark& Mark : Marks)
    {
        const FVector2f Centre = At(Mark.At.X, Mark.At.Y);
        Brush.Circle(Centre, CaMarkRadius + 1.5f, CaInk(0xE0B566));
        Brush.Circle(Centre, CaMarkRadius, CaInk(0x04171B));
    }
}

int32 SPWCampusPlan::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, const int32 Layer,
                             const FWidgetStyle& WidgetStyle, bool) const
{
    const FVector2f Size(Geometry.GetLocalSize());
    if (!Plan.IsValid() || Size.X < 40.0f || Size.Y < 40.0f || !FSlateApplication::IsInitialized()) return Layer;
    const float Pixel = 1.0f / FMath::Max(0.1f, Geometry.Scale);
    if (!DrawnSize.Equals(Size, 0.5f) || !FMath::IsNearlyEqual(DrawnPixel, Pixel)) Draw(Size, Pixel);
    // The plain white brush has no picture behind it, so its handle is not "valid"; the renderer then draws plain colour.
    const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));

    const float Fade = WidgetStyle.GetColorAndOpacityTint().A;
    const FSlateRenderTransform& Transform = Geometry.GetAccumulatedRenderTransform();
    TArray<FSlateVertex> Vertices;
    Vertices.Reserve(Points.Num());
    for (int32 Index = 0; Index < Points.Num(); ++Index)
    {
        FColor Colour = Colours[Index];
        Colour.A = static_cast<uint8>(FMath::Clamp(FMath::RoundToInt(Colour.A * Fade), 0, 255));
        Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, Points[Index], FVector2f(0.5f, 0.5f), Colour));
    }
    FSlateDrawElement::MakeCustomVerts(Elements, Layer, White, Vertices, Indices, nullptr, 0, 0);

    const FSlateFontInfo Font = PWUI::FontPx(15.0f, PWUI::EFontWeight::Bold);
    const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
    const double K = FMath::Min((Size.X - 2.0 * CaMargin) / (High.X - Low.X), (Size.Y - 2.0 * CaMargin) / (High.Y - Low.Y));
    const FVector2D Middle = (Low + High) * 0.5;
    for (int32 Index = 0; Index < Marks.Num(); ++Index)
    {
        const FText Number = FText::AsNumber(Index + 1);
        const FVector2D Text(Measure->Measure(Number, Font));
        const FVector2D Centre(Size.X * 0.5 + (Marks[Index].At.X - Middle.X) * K, Size.Y * 0.5 - (Marks[Index].At.Y - Middle.Y) * K);
        FSlateDrawElement::MakeText(Elements, Layer + 1, Geometry.ToPaintGeometry(Text, FSlateLayoutTransform(Centre - Text * 0.5)), Number, Font, ESlateDrawEffect::None,
                                    PWUI::FStyle::Get().AccentBright.CopyWithNewOpacity(Fade));
    }
    return Layer + 1;
}

#undef LOCTEXT_NAMESPACE
