#include "UI/PWStatusPaint.h"

/**
 * The 24 class marks, drawn for this game as plain lines after each class's own tool or work (CLASSES_AND_STATUS.md 2.3).
 * No sacred sign, no copied motif, no crest. A square of 100 by 100, y downwards.
 */
namespace PWStatusPaint
{
namespace
{
struct FStPen
{
    TArray<FStroke> Strokes;

    FStPen& Line(std::initializer_list<FVector2f> Points, const bool bAccent = false)
    {
        FStroke Stroke;
        Stroke.Points = Points;
        Stroke.bAccent = bAccent;
        Strokes.Add(MoveTemp(Stroke));
        return *this;
    }
    /** Degrees: 0 points right, 90 down. */
    FStPen& Arc(const float X, const float Y, const float RadiusX, const float RadiusY, const float From, const float To, const bool bAccent = false)
    {
        FStroke Stroke;
        const int32 Steps = FMath::Clamp(FMath::CeilToInt(FMath::Abs(To - From) / 9.0f), 3, 44);
        for (int32 Index = 0; Index <= Steps; ++Index)
        {
            const float Angle = FMath::DegreesToRadians(FMath::Lerp(From, To, static_cast<float>(Index) / static_cast<float>(Steps)));
            Stroke.Points.Add(FVector2f(X + RadiusX * FMath::Cos(Angle), Y + RadiusY * FMath::Sin(Angle)));
        }
        Stroke.bAccent = bAccent;
        Strokes.Add(MoveTemp(Stroke));
        return *this;
    }
    FStPen& Circle(const float X, const float Y, const float Radius, const bool bAccent = false) { return Arc(X, Y, Radius, Radius, 0.0f, 360.0f, bAccent); }
    /** A wave from (X0, Y) to (X1, Y). */
    FStPen& Wave(const float X0, const float X1, const float Y, const float Height, const float Turns, const bool bAccent = false)
    {
        FStroke Stroke;
        constexpr int32 Steps = 36;
        for (int32 Index = 0; Index <= Steps; ++Index)
        {
            const float T = static_cast<float>(Index) / static_cast<float>(Steps);
            Stroke.Points.Add(FVector2f(FMath::Lerp(X0, X1, T), Y - Height * FMath::Sin(T * Turns * 2.0f * PI)));
        }
        Stroke.bAccent = bAccent;
        Strokes.Add(MoveTemp(Stroke));
        return *this;
    }
};

TMap<FString, TArray<FStroke>> StMakeMarks()
{
    TMap<FString, TArray<FStroke>> Marks;
    const auto Add = [&Marks](const TCHAR* Id, FStPen& Pen) { Marks.Add(Id, MoveTemp(Pen.Strokes)); };
    {   // An arch, and the stone that holds it.
        FStPen P;
        P.Line({{22, 78}, {22, 52}}).Line({{78, 78}, {78, 52}}).Arc(50, 52, 28, 28, 180, 255).Arc(50, 52, 28, 28, 285, 360)
            .Line({{36, 78}, {36, 54}}).Line({{64, 78}, {64, 54}}).Arc(50, 54, 14, 14, 180, 360)
            .Line({{42, 22}, {58, 22}, {54, 39}, {46, 39}, {42, 22}}, true).Line({{14, 78}, {86, 78}});
        Add(TEXT("class.bastukar"), P);
    }
    {   // Hammer over a hot bar.
        FStPen P;
        P.Line({{30, 24}, {56, 24}, {56, 40}, {30, 40}, {30, 24}}).Line({{56, 32}, {84, 32}}).Line({{20, 62}, {80, 62}, {74, 72}, {26, 72}, {20, 62}})
            .Line({{38, 72}, {34, 84}}).Line({{62, 72}, {66, 84}}).Line({{36, 54}, {30, 47}}, true).Line({{43, 53}, {43, 45}}, true).Line({{50, 54}, {56, 47}}, true);
        Add(TEXT("class.ispatkar"), P);
    }
    {   // Warp threads and a shuttle passing through.
        FStPen P;
        for (int32 X = 26; X <= 74; X += 12)
        {
            P.Line({{static_cast<float>(X), 18}, {static_cast<float>(X), 42}}).Line({{static_cast<float>(X), 58}, {static_cast<float>(X), 82}});
        }
        P.Line({{20, 18}, {80, 18}}).Line({{20, 82}, {80, 82}}).Line({{16, 50}, {30, 43}, {70, 43}, {84, 50}, {70, 57}, {30, 57}, {16, 50}}, true).Line({{38, 50}, {62, 50}}, true);
        Add(TEXT("class.tanabana"), P);
    }
    {   // A gate lifted over moving water.
        FStPen P;
        P.Line({{24, 84}, {24, 20}, {76, 20}, {76, 84}}).Line({{32, 30}, {68, 30}, {68, 52}, {32, 52}, {32, 30}}).Line({{50, 30}, {50, 12}}).Line({{42, 12}, {58, 12}})
            .Wave(14, 86, 66, 4, 2.5f, true).Wave(14, 86, 77, 4, 2.5f, true);
        Add(TEXT("class.sluicewright"), P);
    }
    {   // Two pins and the leap between them.
        FStPen P;
        P.Line({{22, 84}, {22, 40}}).Circle(22, 32, 8).Line({{78, 84}, {78, 40}}).Circle(78, 32, 8).Line({{12, 84}, {32, 84}}).Line({{68, 84}, {88, 84}})
            .Line({{31, 30}, {44, 20}, {48, 38}, {58, 24}, {69, 32}}, true);
        Add(TEXT("class.taritkar"), P);
    }
    {   // A braced joint.
        FStPen P;
        P.Line({{32, 14}, {38, 46}}).Line({{52, 12}, {56, 44}}).Line({{38, 58}, {30, 88}}).Line({{56, 58}, {50, 88}}).Circle(47, 51, 9, true)
            .Line({{26, 26}, {60, 22}}, true).Line({{28, 36}, {62, 32}}, true).Line({{30, 68}, {62, 72}}, true).Line({{64, 20}, {70, 52}, {62, 78}});
        Add(TEXT("class.splintwright"), P);
    }
    {   // A wheel already moving.
        FStPen P;
        P.Circle(58, 50, 27).Circle(58, 50, 7, true);
        for (int32 Spoke = 0; Spoke < 5; ++Spoke)
        {
            const float A = FMath::DegreesToRadians(static_cast<float>(Spoke) * 72.0f - 90.0f);
            P.Line({{58 + 7 * FMath::Cos(A), 50 + 7 * FMath::Sin(A)}, {58 + 27 * FMath::Cos(A), 50 + 27 * FMath::Sin(A)}});
        }
        P.Line({{10, 36}, {28, 36}}, true).Line({{6, 50}, {24, 50}}, true).Line({{10, 64}, {28, 64}}, true).Line({{12, 80}, {88, 80}});
        Add(TEXT("class.gatikar"), P);
    }
    {   // One long staff, and the sweep it makes.
        FStPen P;
        P.Line({{20, 84}, {80, 16}}).Line({{24, 88}, {84, 20}}).Line({{20, 84}, {24, 88}}).Line({{80, 16}, {84, 20}}).Arc(50, 50, 36, 36, -40, 60, true).Arc(50, 50, 36, 36, 140, 240, true);
        Add(TEXT("class.lathi_hand"), P);
    }
    {   // A broad shield and what stands behind it.
        FStPen P;
        P.Line({{24, 20}, {76, 20}, {76, 52}, {64, 72}, {50, 84}, {36, 72}, {24, 52}, {24, 20}}).Line({{34, 30}, {66, 30}, {66, 50}, {57, 64}, {50, 71}, {43, 64}, {34, 50}, {34, 30}})
            .Circle(50, 40, 4.5f, true).Arc(50, 60, 9, 12, 180, 360, true);
        Add(TEXT("class.dhalbahak"), P);
    }
    {   // Two holds that lock.
        FStPen P;
        P.Arc(40, 50, 22, 22, 40, 330).Arc(60, 50, 22, 22, 220, 510).Arc(50, 50, 38, 38, 20, 70, true).Arc(50, 50, 38, 38, 200, 250, true);
        Add(TEXT("class.kushtigir"), P);
    }
    {   // A band of steel uncoiling from the hand.
        FStPen P;
        P.Line({{28.0f, 72.0f}, {37.3f, 77.7f}, {46.3f, 80.9f}, {54.8f, 81.9f}, {62.3f, 81.0f}, {68.7f, 78.6f}, {73.4f, 75.1f}, {76.3f, 70.8f}, {76.9f, 65.9f}, {74.9f, 61.0f}, {70.1f, 56.2f}, {62.0f, 52.0f}, {54.3f, 48.4f}, {48.7f, 44.3f}, {45.1f, 39.9f}, {43.5f, 35.4f}, {43.8f, 30.9f}, {46.2f, 26.7f}, {50.4f, 22.9f}, {56.5f, 19.8f}, {64.5f, 17.4f}, {74.4f, 16.1f}, {86.0f, 16.0f}})
            .Line({{31.7f, 66.0f}, {40.2f, 71.7f}, {47.8f, 74.7f}, {54.8f, 75.8f}, {61.0f, 75.4f}, {66.1f, 73.9f}, {69.8f, 71.6f}, {71.8f, 69.1f}, {72.5f, 66.5f}, {71.6f, 63.3f}, {67.9f, 59.3f}, {60.4f, 55.1f}, {52.7f, 51.2f}, {46.7f, 46.4f}, {42.9f, 41.2f}, {41.3f, 35.7f}, {42.0f, 30.3f}, {44.9f, 25.7f}, {49.7f, 21.8f}, {56.2f, 18.9f}, {64.4f, 16.8f}, {74.3f, 15.8f}, {86.0f, 16.0f}})
            .Line({{34, 62}, {22, 80}}, true).Line({{26, 69}, {12, 82}}).Line({{29, 74}, {16, 87}}).Line({{12, 82}, {16, 87}});
        Add(TEXT("class.ribbonblade"), P);
    }
    {   // A beat, heard inside a ring.
        FStPen P;
        P.Circle(50, 50, 34).Line({{8, 50}, {32, 50}, {39, 36}, {48, 68}, {56, 30}, {63, 50}, {92, 50}}, true);
        Add(TEXT("class.pulsekeeper"), P);
    }
    {   // A leaf resting in a vial.
        FStPen P;
        P.Line({{38, 14}, {62, 14}}).Line({{42, 14}, {42, 40}}).Line({{58, 14}, {58, 40}}).Arc(50, 62, 26, 24, -72, 252).Line({{27, 64}, {73, 64}})
            .Arc(42, 58, 20, 18, -55, 40, true).Arc(66, 68, 22, 22, 180, 262, true).Line({{47, 74}, {60, 50}}, true);
        Add(TEXT("class.bheshajbid"), P);
    }
    {   // A seedling out of a furrow.
        FStPen P;
        P.Line({{50, 74}, {50, 40}}, true).Arc(38, 40, 13, 10, 0, 360, true).Arc(63, 30, 14, 10, 0, 360, true).Line({{50, 44}, {54, 36}}, true)
            .Arc(50, 92, 40, 18, 200, 340).Arc(50, 100, 40, 18, 205, 335).Line({{30, 24}, {30, 16}}).Line({{42, 18}, {42, 10}}).Line({{78, 52}, {78, 44}});
        Add(TEXT("class.krishibid"), P);
    }
    {   // A drawn bow.
        FStPen P;
        P.Arc(30, 50, 34, 38, -84, 84).Line({{34, 12}, {22, 50}, {34, 88}}).Line({{22, 50}, {90, 50}}, true).Line({{82, 44}, {90, 50}, {82, 56}}, true).Line({{22, 50}, {16, 44}}, true).Line({{22, 50}, {16, 56}}, true);
        Add(TEXT("class.tirandaz"), P);
    }
    {   // A plan with one pin in it, and a plumb line.
        FStPen P;
        P.Line({{16, 34}, {38, 26}, {62, 34}, {84, 26}, {84, 76}, {62, 84}, {38, 76}, {16, 84}, {16, 34}}).Line({{38, 26}, {38, 76}}).Line({{62, 34}, {62, 84}})
            .Line({{50, 10}, {50, 48}}, true).Line({{45, 48}, {55, 48}, {50, 62}, {45, 48}}, true);
        Add(TEXT("class.nakshabid"), P);
    }
    {   // Roofs at three heights, and the way over them.
        FStPen P;
        P.Line({{10, 84}, {10, 62}, {32, 62}, {32, 84}}).Line({{38, 84}, {38, 50}, {60, 50}, {60, 84}}).Line({{66, 84}, {66, 36}, {90, 36}, {90, 84}})
            .Arc(34, 58, 14, 22, 190, 335, true).Arc(63, 44, 15, 24, 190, 335, true).Line({{70, 29}, {77, 34}, {80, 26}}, true);
        Add(TEXT("class.roofrunner"), P);
    }
    {   // Counting rods, each half as long: a sum that never quite ends.
        FStPen P;
        P.Line({{18, 82}, {18, 18}}).Line({{32, 82}, {32, 50}}).Line({{46, 82}, {46, 66}}).Line({{60, 82}, {60, 74}}).Line({{72, 82}, {72, 78}}).Line({{12, 88}, {90, 88}})
            .Line({{20, 16}, {34, 47}, {48, 63}, {62, 71}, {76, 75}, {90, 77}}, true);
        Add(TEXT("class.ganitbid"), P);
    }
    {   // A flask, and what is happening in it.
        FStPen P;
        P.Line({{40, 14}, {60, 14}}).Line({{44, 14}, {44, 40}, {22, 80}, {28, 86}, {72, 86}, {78, 80}, {56, 40}, {56, 14}}).Line({{33, 62}, {67, 62}}, true).Circle(44, 74, 4, true).Circle(57, 70, 3, true).Circle(52, 50, 2.5f, true);
        Add(TEXT("class.rasayanbid"), P);
    }
    {   // A cloud with the wind already under it.
        FStPen P;
        P.Arc(34, 44, 16, 15, 90, 250).Arc(50, 34, 20, 18, 195, 340).Arc(70, 44, 14, 15, -80, 90).Line({{34, 59}, {70, 59}})
            .Line({{38, 68}, {32, 84}}, true).Line({{52, 68}, {46, 84}}, true).Line({{66, 68}, {60, 84}}, true);
        Add(TEXT("class.meghbid"), P);
    }
    {   // Light bent to one place by a lens.
        FStPen P;
        P.Arc(66, 50, 32, 40, 140, 220).Arc(18, 50, 32, 40, -40, 40).Line({{8, 34}, {42, 34}}).Line({{8, 50}, {38, 50}}).Line({{8, 66}, {42, 66}})
            .Line({{46, 34}, {84, 50}, {46, 66}}, true).Line({{50, 50}, {84, 50}}, true).Circle(87, 50, 3, true);
        Add(TEXT("class.alokbid"), P);
    }
    {   // A frame drum seen from above, and its sound.
        FStPen P;
        P.Circle(42, 54, 26).Circle(42, 54, 20).Line({{42, 54}, {66, 20}}).Circle(69, 16, 5).Arc(42, 54, 38, 38, -32, 32, true).Arc(42, 54, 48, 48, -26, 26, true);
        Add(TEXT("class.taalkar"), P);
    }
    {   // A signal lamp.
        FStPen P;
        P.Line({{36, 30}, {64, 30}, {68, 74}, {32, 74}, {36, 30}}).Line({{42, 30}, {42, 22}, {58, 22}, {58, 30}}).Arc(50, 20, 10, 9, 180, 360).Line({{28, 80}, {72, 80}}).Circle(50, 52, 9, true)
            .Line({{76, 40}, {90, 34}}, true).Line({{78, 52}, {92, 52}}, true).Line({{76, 64}, {90, 70}}, true).Line({{24, 40}, {10, 34}}).Line({{22, 52}, {8, 52}}).Line({{24, 64}, {10, 70}});
        Add(TEXT("class.sanchalak"), P);
    }
    {   // Two sides and one table.
        FStPen P;
        P.Arc(50, 50, 34, 34, 115, 245).Arc(50, 50, 34, 34, -65, 65).Line({{28, 50}, {72, 50}}, true).Line({{36, 50}, {36, 64}}, true).Line({{64, 50}, {64, 64}}, true).Circle(16, 50, 0.1f)
            .Circle(50, 20, 5).Circle(50, 80, 5);
        Add(TEXT("class.madhyastha"), P);
    }
    {
        FStPen P;
        P.Arc(50, 50, 30, 30, -60, 240).Circle(50, 50, 3, true);
        Add(TEXT("open"), P);
    }
    return Marks;
}
} // namespace

const TArray<FStroke>& ClassMark(const FString& ClassId)
{
    static const TMap<FString, TArray<FStroke>> Marks = StMakeMarks();
    const TArray<FStroke>* Found = Marks.Find(ClassId);
    return Found != nullptr ? *Found : Marks.FindChecked(TEXT("open"));
}
} // namespace PWStatusPaint
