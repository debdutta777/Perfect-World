#include "UI/PWAttributeRadarModel.h"

#include "CharacterCreation.h"
#include "CreationPresentation.h"
#include "UI/PWCreationModel.h"

namespace PWRadar
{
namespace
{
constexpr float PgDisplayExponent = 0.6f;
} // namespace

bool FSnapshot::SameValues(const FSnapshot& Other) const
{
    if (Remaining != Other.Remaining || Budget != Other.Budget || Axes.Num() != Other.Axes.Num()) return false;
    for (int32 Index = 0; Index < Axes.Num(); ++Index)
    {
        const FAxis& A = Axes[Index];
        const FAxis& B = Other.Axes[Index];
        if (A.Id != B.Id || A.Points != B.Points || A.Cap != B.Cap) return false;
    }
    return true;
}

TArray<float> FSnapshot::Fractions() const
{
    TArray<float> Result;
    for (const FAxis& Axis : Axes) Result.Add(Fraction(Axis.Points, Axis.Cap));
    return Result;
}

TArray<int32> FSnapshot::Points() const
{
    TArray<int32> Result;
    for (const FAxis& Axis : Axes) Result.Add(Axis.Points);
    return Result;
}

FText ShortLabel(FName GroupId, const FText& CoreName)
{
    static const TMap<FName, FText> Labels = {
        {FName(TEXT("appearance_presentation")), NSLOCTEXT("PerfectWorldAttributeRadar", "Appearance", "Appearance")},
        {FName(TEXT("family_resources_support")), NSLOCTEXT("PerfectWorldAttributeRadar", "Family", "Family")},
        {FName(TEXT("physical")), NSLOCTEXT("PerfectWorldAttributeRadar", "Physical", "Physical")},
        {FName(TEXT("cognition")), NSLOCTEXT("PerfectWorldAttributeRadar", "Cognition", "Cognition")},
        {FName(TEXT("talents")), NSLOCTEXT("PerfectWorldAttributeRadar", "Talents", "Talents")},
        {FName(TEXT("social")), NSLOCTEXT("PerfectWorldAttributeRadar", "Social", "Social")},
        {FName(TEXT("prior_experiences")), NSLOCTEXT("PerfectWorldAttributeRadar", "Experience", "Experience")}};
    const FText* Found = Labels.Find(GroupId);
    return Found != nullptr ? *Found : CoreName;
}

int32 AxisCap(int32 SumOfTraitMaxCosts, int32 Budget)
{
    return FMath::Max(0, FMath::Min(SumOfTraitMaxCosts, Budget));
}

FSnapshot BuildSnapshot(const TArray<FPWTraitGroupView>& Groups, const TArray<FPWTraitView>& Traits,
                        TFunctionRef<int32(FName)> TraitMaxCost, int32 Budget, int32 Remaining)
{
    FSnapshot Result;
    Result.Budget = Budget;
    Result.Remaining = Remaining;
    for (const FPWTraitGroupView& Group : Groups)
    {
        FAxis& Axis = Result.Axes.AddDefaulted_GetRef();
        Axis.Id = Group.Id;
        Axis.Label = ShortLabel(Group.Id, Group.DisplayName);
        Axis.FullName = Group.DisplayName;
        Axis.Points = Group.AllocatedPoints;
        int32 Sum = 0;
        for (const FPWTraitView& Trait : Traits)
            if (Trait.Group == Group.Id) Sum += TraitMaxCost(Trait.Id);
        Axis.Cap = AxisCap(Sum, Budget);
    }
    return Result;
}

FSnapshot ReadSnapshot(const FPWCreationModel& Model)
{
    // The cost table is the core's; every trait tops out at the same rank, so one lookup serves all of them.
    const int32 TopRankCost = FMath::Max(0, PerfectWorld::CumulativeCostAtRank(PerfectWorld::MaxRank));
    return BuildSnapshot(Model.TraitGroups, Model.Traits, [TopRankCost](FName) { return TopRankCost; },
                         Model.Summary.TotalBudget, Model.Summary.Remaining);
}

float Fraction(int32 Points, int32 Cap)
{
    return Cap > 0 ? FMath::Clamp(static_cast<float>(Points) / static_cast<float>(Cap), 0.0f, 1.0f) : 0.0f;
}

float DisplayRadius(float InFraction)
{
    return FMath::Pow(FMath::Clamp(InFraction, 0.0f, 1.0f), PgDisplayExponent);
}

float FillRadius(const float InFraction)
{
    return FMath::Lerp(HubRadius, RimRadius, DisplayRadius(InFraction));
}

FVector2f PaneAngles(const int32 Index, const int32 Count)
{
    const float Step = 180.0f / static_cast<float>(FMath::Max(1, Count));
    return FVector2f(180.0f - static_cast<float>(Index + 1) * Step, 180.0f - static_cast<float>(Index) * Step);
}

FVector2f WindowPoint(const float Radius, const float Degrees)
{
    const float Angle = FMath::DegreesToRadians(Degrees);
    return WindowHub + FVector2f(FMath::Cos(Angle), -FMath::Sin(Angle)) * Radius;
}

int32 PaneAt(const FVector2f At, const float Width, const int32 Count)
{
    if (Width <= 0.0f || Count <= 0) return INDEX_NONE;
    const FVector2f From = At * (WindowBox.X / Width) - WindowHub;
    const float Radius = From.Size();
    if (From.Y > 0.0f || Radius < HubRadius || Radius > RimRadius) return INDEX_NONE;
    const float Degrees = FMath::RadiansToDegrees(FMath::Atan2(-From.Y, From.X));
    return FMath::Clamp(FMath::FloorToInt32((180.0f - Degrees) * static_cast<float>(Count) / 180.0f), 0, Count - 1);
}

float WindowWidth(const float PageWidth, const bool bNarrow)
{
    // Wide: the full width of its 440 unit column. Narrow: beside the group chooser, at most a third of the page.
    return bNarrow ? FMath::Clamp(PageWidth * 0.34f, 220.0f, 330.0f) : 440.0f;
}

float EaseOut(float T)
{
    const float Clamped = FMath::Clamp(T, 0.0f, 1.0f);
    const float Inverse = 1.0f - Clamped;
    return 1.0f - Inverse * Inverse * Inverse;
}
} // namespace PWRadar
