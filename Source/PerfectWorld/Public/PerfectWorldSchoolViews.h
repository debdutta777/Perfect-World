#pragma once

#include "CoreMinimal.h"

/**
 * What the school page shows (Docs/SCHOOLS.md). Plain C++ views filled by UPerfectWorldCharacterCreatorSubsystem from the
 * portable directory, admission rule and campus plan. Every number is the core's; the interface adds words and nothing else.
 */

/** What a school answers to the character as they stand now. Same order as PerfectWorld::SchoolDecision. */
enum class EPWSchoolState : uint8
{
    Closed,
    Open,
    Scholarship
};

/** Same order as PerfectWorld::SchoolMeasure. */
enum class EPWSchoolMeasure : uint8
{
    Marks,
    Physical,
    Technical,
    Creative,
    MonthlyCost,
    HouseholdLimit
};

/** One figure a way in looks at. */
struct FPWSchoolNeedView
{
    EPWSchoolMeasure Measure = EPWSchoolMeasure::Marks;
    int32 Have = 0;
    int32 Need = 0;
    bool bMet = false;
};

/** One way into a school. */
struct FPWSchoolRouteView
{
    FName Id;
    FText Name;
    FText Places;
    bool bAward = false;
    bool bOpen = false;
    /** The way the school offers now (the cheapest open one), or the nearest when none is open. */
    bool bOffered = false;
    int32 MonthlyRupees = 0;
    /** The highest Household Resources rank that may use it; 4 is everyone. */
    int32 MaxHouseholdRank = 4;
    bool bCostTooHigh = false;
    bool bHouseholdTooRich = false;
    TArray<FPWSchoolNeedView> Needs;
};

/** A part of a figure: how many points one trait gives. TraitId is empty for the points everyone starts with. */
struct FPWSchoolFigurePart
{
    FName TraitId;
    FText TraitName;
    int32 Rank = 0;
    int32 Points = 0;
};

struct FPWSchoolFigureView
{
    int32 Value = 0;
    TArray<FPWSchoolFigurePart> Parts;
};

struct FPWSchoolView
{
    /** The institution ID: "institution.lalkuthi_government". */
    FName Id;
    /** Its last part, which names the crest picture: "Look/crest_lalkuthi_government". */
    FName CrestPicture;
    FText Name;
    FText TypeName;
    FText Area;
    FText Character;
    bool bGovernment = false;
    TArray<FText> Strengths;
    TArray<FText> Drawbacks;

    EPWSchoolState State = EPWSchoolState::Closed;
    bool bSelected = false;
    /** What the household pays each month on the offered way in; the ordinary fee when closed. */
    int32 MonthlyRupees = 0;
    int32 OrdinaryFeeRupees = 0;
    int32 LeftEachMonthRupees = 0;
    bool bTight = false;
    TArray<FPWSchoolRouteView> Routes;
    /** What the nearest way in lacks; empty when the school is open. */
    TArray<FPWSchoolNeedView> Missing;

    int32 Pupils = 0;
    int32 ClassSize = 0;
    int32 TravelMinutes = 0;
    FText TravelBy;
    int32 LaboratoryWaitMinutes = 0;
    int32 LibraryWaitMinutes = 0;
    int32 SportsWaitMinutes = 0;
    int32 HomeworkMinutes = 0;
    int32 OutsideClassMinutes = 0;
    /** "low", "steady", "high" or "very_high". */
    FName Pressure;

    FText UniformText;
    FLinearColor UniformMain = FLinearColor::White;
    FLinearColor UniformSecond = FLinearColor::White;
    /** False while the Nabapara campus stands in for this one. The interface must say so. */
    bool bOwnCampus = false;
    /** The campus can be walked from the schools start file, but school days are not played there yet. */
    bool bCanVisit = false;
};

/** One place counted from the plan: "42 classrooms". */
struct FPWCampusFacility
{
    FText Name;
    /** True for a ground few schools have. */
    bool bSpecial = false;
};

/** Everything the school page needs at once. */
struct FPWSchoolChoiceView
{
    /** Empty when the school list could be read. */
    FText Problem;
    int32 HouseholdRank = 0;
    int32 MonthlyBudgetRupees = 0;
    FPWSchoolFigureView Marks;
    FPWSchoolFigureView Physical;
    FPWSchoolFigureView Technical;
    FPWSchoolFigureView Creative;
    /** In list order. */
    TArray<FPWSchoolView> Schools;

    const FPWSchoolView* Find(const FName Id) const
    {
        return Schools.FindByPredicate([Id](const FPWSchoolView& School) { return School.Id == Id; });
    }
    const FPWSchoolView* Selected() const
    {
        return Schools.FindByPredicate([](const FPWSchoolView& School) { return School.bSelected; });
    }
};
