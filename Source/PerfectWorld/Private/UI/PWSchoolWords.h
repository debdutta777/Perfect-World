#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldSchoolViews.h"

namespace PerfectWorld { struct CampusPlan; }

/** The plain words of the school page, review and notices. Words only: every number comes from the core through the views. */
namespace PWSchoolWords
{
FText ListMissing();
/** "₹2,500 a month", or "Free". */
FText Cost(int32 MonthlyRupees);
/** "You can join", "You can join on a scholarship" or "Not open to you". */
FText StateText(EPWSchoolState State);
/** The icon beside it, so colour is never the only sign. */
FName StateIcon(EPWSchoolState State);
FLinearColor StateColour(EPWSchoolState State);
/** "Marks place, ₹60 a month", or what it costs when it is closed. */
FText PlaceLine(const FPWSchoolView& School);
/** What the place costs this household and what is left, or everything that stands in the way, one sentence each. */
TArray<FText> Explain(const FPWSchoolView& School, int32 MonthlyBudgetRupees);
FText MeasureName(EPWSchoolMeasure Measure);
/** "Your Class X marks are 62. This way needs 80." */
FText NeedText(const FPWSchoolNeedView& Need);
/** Who a way is kept for, or empty when it is for everyone. */
FText KeptFor(const FPWSchoolRouteView& Route);
/** Set when the school that was chosen has closed: what happened, why, and what to do about it. */
FText NoLongerOpen(const FPWSchoolView& School);
FText SiteNote(const FPWSchoolView& School);
FText Minutes(int32 Minutes);
FText PressureText(FName Pressure);
/** How a figure was made: "50 for everyone, Academic Foundation 18, …". */
FText FigureParts(const FPWSchoolFigureView& Figure);
/** The places of a campus in plain words, the unusual ones first. */
TArray<FPWCampusFacility> Facilities(const PerfectWorld::CampusPlan& Plan);
/** "11.4 hectares, 13 buildings, 136 trees". */
FText CampusSize(const PerfectWorld::CampusPlan& Plan);
/** What a screen reader says for one school in the list. */
FText Narration(const FPWSchoolView& School);
} // namespace PWSchoolWords
