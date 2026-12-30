#pragma once

#include "CoreMinimal.h"
#include "ClassContent.h"
#include "Misc/Attribute.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SLeafWidget.h"

/**
 * The drawn parts of the status windows (Docs/CLASSES_AND_STATUS.md 6.3): a cloth-bound ledger page whose running stitch is
 * the level bar, one stitch for each family, a thin-line mark for each class, and a few quiet diagrams. Everything is lines
 * in PWStyle colours; the teal and violet of Gates never appear. Nothing here takes input or decides anything.
 */
namespace PWStatusPaint
{
/** One line of a class mark, in a square of 100 by 100. */
struct FStroke
{
    TArray<FVector2f> Points;
    /** The part of the mark that carries the thread colour. */
    bool bAccent = false;
};
/** The mark of a class. Every one of the 24 has its own; an unknown ID gives a plain open ring. */
const TArray<FStroke>& ClassMark(const FString& ClassId);
} // namespace PWStatusPaint

/** The page: soft shadow, a second leaf under it, a thin light line, and the stitched edge that is the level bar. */
class SPWStatusPage final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWStatusPage) : _Family(PerfectWorld::ClassFamily::Karigar), _Progress(0.0f), _Leaf(true), _Radius(14.0f), _Lit(true) {}
        SLATE_ATTRIBUTE(PerfectWorld::ClassFamily, Family)
        /** How much of the edge is sewn, 0..1. */
        SLATE_ATTRIBUTE(float, Progress)
        /** The second leaf and the shadow. */
        SLATE_ARGUMENT(bool, Leaf)
        SLATE_ARGUMENT(float, Radius)
        /** False leaves the pricked holes of the stitch out: a quiet card. */
        SLATE_ATTRIBUTE(bool, Lit)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    TAttribute<PerfectWorld::ClassFamily> Family;
    TAttribute<float> Progress;
    TAttribute<bool> Lit;
    bool bLeaf = true;
    float Radius = 14.0f;
    FSlateBrush Shadow[5];
    FSlateBrush Under;
    FSlateBrush Edge;
};

/** A class's mark inside a thin ring. Reveal draws the lines from nothing to whole. */
class SPWClassMark final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWClassMark) : _Size(96.0f), _Reveal(1.0f), _Ring(true) {}
        SLATE_ARGUMENT(FString, ClassId)
        SLATE_ARGUMENT(float, Size)
        SLATE_ATTRIBUTE(float, Reveal)
        SLATE_ARGUMENT(bool, Ring)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Size, Size); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    FString ClassId;
    TAttribute<float> Reveal;
    float Size = 96.0f;
    bool bRing = true;
};

/** The shape of the six dimensions: a thin six-sided figure, practice inside, the whole outside. */
class SPWStatusShape final : public SLeafWidget
{
public:
    struct FPoint
    {
        FText Name;
        float Practised = 0.0f;
        float Total = 0.0f;
    };
    SLATE_BEGIN_ARGS(SPWStatusShape) : _Size(280.0f), _Reveal(1.0f), _Marked(-1), _Labels(true) {}
        SLATE_ARGUMENT(TArray<FPoint>, Points)
        SLATE_ARGUMENT(float, Size)
        SLATE_ATTRIBUTE(float, Reveal)
        /** The dimension the reader stands on, or -1. */
        SLATE_ATTRIBUTE(int32, Marked)
        SLATE_ARGUMENT(bool, Labels)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override;
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    TArray<FPoint> Points;
    TAttribute<float> Reveal;
    TAttribute<int32> Marked;
    float Size = 280.0f;
    bool bLabels = true;
};

/** A length of thread: sewn as far as Value, pricked holes beyond it, a knot where it ends. */
class SPWStatusThread final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWStatusThread) : _Family(PerfectWorld::ClassFamily::Karigar), _Value(0.0f), _Height(16.0f) {}
        SLATE_ATTRIBUTE(PerfectWorld::ClassFamily, Family)
        SLATE_ATTRIBUTE(float, Value)
        SLATE_ARGUMENT(float, Height)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(40.0f, Height); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    TAttribute<PerfectWorld::ClassFamily> Family;
    TAttribute<float> Value;
    float Height = 16.0f;
};

/** The grade: a letter on a small cloth label with one tab for F up to seven for S. */
class SPWGradeLabel final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWGradeLabel) : _Grade(0), _Size(84.0f) {}
        SLATE_ARGUMENT(FText, Letter)
        SLATE_ARGUMENT(int32, Grade)
        SLATE_ARGUMENT(float, Size)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Size + 12.0f, Size); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    FText Letter;
    int32 Grade = 0;
    float Size = 84.0f;
};

/** How a skill moves in time: getting ready (dotted), acting (full line), settling (dashes). Told apart by pattern, not colour. */
class SPWSkillRhythm final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWSkillRhythm) : _Startup(1), _Active(1), _Recovery(1) {}
        SLATE_ARGUMENT(int32, Startup)
        SLATE_ARGUMENT(int32, Active)
        SLATE_ARGUMENT(int32, Recovery)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(120.0f, 52.0f); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    int32 Startup = 1;
    int32 Active = 1;
    int32 Recovery = 1;
};

/** Knots in a row or a column: Filled of them tied, the rest open rings. Used for ranks, fit and roads. */
class SPWKnots final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWKnots) : _Total(1), _Filled(0), _Size(12.0f), _Gap(8.0f), _Thread(true) {}
        SLATE_ARGUMENT(int32, Total)
        SLATE_ATTRIBUTE(int32, Filled)
        SLATE_ARGUMENT(float, Size)
        SLATE_ARGUMENT(float, Gap)
        /** A thin thread joins the tied ones. */
        SLATE_ARGUMENT(bool, Thread)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Total * Size + FMath::Max(0, Total - 1) * Gap, Size + 2.0f); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    int32 Total = 1;
    TAttribute<int32> Filled;
    float Size = 12.0f;
    float Gap = 8.0f;
    bool bThread = true;
};

/** A standing person in one thin line, with a mark at the place the reader looks at. */
class SPWStatusFigure final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWStatusFigure) : _Marked(NAME_None) {}
        /** "main", "second", "coat", "boots", "fit_one", "fit_two" or "kit". */
        SLATE_ATTRIBUTE(FName, Marked)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(220.0f, 420.0f); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
    TAttribute<FName> Marked;
};
