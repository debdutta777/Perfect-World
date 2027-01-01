#include "UI/PWSchoolWords.h"

#include "CampusPlan.h"
#include "UI/PWStyle.h"

#define LOCTEXT_NAMESPACE "PWSchoolWords"

namespace PWSchoolWords
{
FText ListMissing() { return LOCTEXT("ListMissing", "The list of schools cannot be read, so every student goes to Nabapara Vidyalaya. Check the game's files."); }

FText Cost(const int32 MonthlyRupees)
{
    return MonthlyRupees == 0 ? LOCTEXT("Free", "Free") : FText::Format(LOCTEXT("CostFmt", "\u20B9{0} a month"), FText::AsNumber(MonthlyRupees));
}

FText StateText(const EPWSchoolState State)
{
    switch (State)
    {
    case EPWSchoolState::Open: return LOCTEXT("StateOpen", "You can join");
    case EPWSchoolState::Scholarship: return LOCTEXT("StateAward", "Scholarship for you");
    default: return LOCTEXT("StateClosed", "Not open to you");
    }
}

FName StateIcon(const EPWSchoolState State)
{
    return State == EPWSchoolState::Open ? FName(TEXT("tick")) : State == EPWSchoolState::Scholarship ? FName(TEXT("award")) : FName(TEXT("closed"));
}

FLinearColor StateColour(const EPWSchoolState State)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    return State == EPWSchoolState::Open ? Style.Good : State == EPWSchoolState::Scholarship ? Style.AccentBright : Style.Danger;
}

FText PlaceLine(const FPWSchoolView& School)
{
    if (School.State != EPWSchoolState::Closed)
        for (const FPWSchoolRouteView& Route : School.Routes)
            if (Route.bOffered) return FText::Format(LOCTEXT("PlaceFmt", "{0} \u00B7 {1}"), Route.Name, School.MonthlyRupees == 0 ? LOCTEXT("NoFee", "No fee") : Cost(School.MonthlyRupees));
    return FText::Format(LOCTEXT("OrdinaryFmt", "Ordinary fee: {0}"), Cost(School.OrdinaryFeeRupees));
}

FText MeasureName(const EPWSchoolMeasure Measure)
{
    switch (Measure)
    {
    case EPWSchoolMeasure::Marks: return LOCTEXT("Marks", "Class X marks");
    case EPWSchoolMeasure::Physical: return LOCTEXT("Physical", "Sports trial");
    case EPWSchoolMeasure::Technical: return LOCTEXT("Technical", "Technical trial");
    case EPWSchoolMeasure::Creative: return LOCTEXT("Creative", "Arts trial");
    default: return LOCTEXT("Money", "Money for school");
    }
}

FText NeedText(const FPWSchoolNeedView& Need)
{
    switch (Need.Measure)
    {
    case EPWSchoolMeasure::MonthlyCost:
        return Need.Have == 0
            ? FText::Format(LOCTEXT("NeedMoneyNone", "It costs {0}, and there is no money at home for school fees."), Cost(Need.Need))
            : FText::Format(LOCTEXT("NeedMoney", "It costs {0}. Your household can set aside \u20B9{1}."), Cost(Need.Need), FText::AsNumber(Need.Have));
    case EPWSchoolMeasure::HouseholdLimit:
        return LOCTEXT("NeedHousehold", "This place is kept for households with less money than yours.");
    case EPWSchoolMeasure::Marks:
        return FText::Format(LOCTEXT("NeedMarks", "Your Class X marks are {0}. This place needs {1}."), FText::AsNumber(Need.Have), FText::AsNumber(Need.Need));
    default:
        return FText::Format(LOCTEXT("NeedTrial", "{0}: you reach {1}. This place needs {2}."), MeasureName(Need.Measure), FText::AsNumber(Need.Have), FText::AsNumber(Need.Need));
    }
}

TArray<FText> Explain(const FPWSchoolView& School, const int32 MonthlyBudgetRupees)
{
    TArray<FText> Lines;
    if (School.State == EPWSchoolState::Closed)
    {
        for (const FPWSchoolNeedView& Gap : School.Missing) Lines.Add(NeedText(Gap));
        return Lines;
    }
    if (School.MonthlyRupees == 0)
    {
        Lines.Add(LOCTEXT("CostsNothing", "It costs your household nothing."));
        return Lines;
    }
    Lines.Add(FText::Format(LOCTEXT("LeavesFmt", "Your household can set aside \u20B9{0} a month for school. \u20B9{1} would be left."),
                            FText::AsNumber(MonthlyBudgetRupees), FText::AsNumber(School.LeftEachMonthRupees)));
    if (School.bTight) Lines.Add(LOCTEXT("Tight", "That is most of the family's money for school."));
    return Lines;
}

FText KeptFor(const FPWSchoolRouteView& Route)
{
    if (Route.MaxHouseholdRank >= 4) return FText::GetEmpty();
    if (Route.MaxHouseholdRank == 3) return LOCTEXT("KeptThree", "Not for the wealthiest households");
    if (Route.MaxHouseholdRank == 2) return LOCTEXT("KeptTwo", "For households of ordinary means or less");
    return LOCTEXT("KeptOne", "For children's homes and households with little money");
}

FText NoLongerOpen(const FPWSchoolView& School)
{
    TArray<FText> Why;
    for (const FPWSchoolNeedView& Gap : School.Missing) Why.Add(NeedText(Gap));
    return FText::Format(LOCTEXT("ClosedFmt", "{0} is no longer open to you. {1} Choose another school, or change your traits."), School.Name,
                         FText::Join(FText::FromString(TEXT(" ")), Why));
}

FText SiteNote(const FPWSchoolView& School)
{
    if (School.bCanVisit)
        return FText::Format(LOCTEXT("VisitFmt", "You can visit the campus of {0} with the schools start file. Your school days are not played there yet: for now they take place at the Nabapara campus."), School.Name);
    return FText::Format(LOCTEXT("SiteFmt", "The campus of {0} is not built in the game yet. For now your school days take place at the Nabapara campus."), School.Name);
}

FText Minutes(const int32 Minutes)
{
    const int32 Hours = Minutes / 60, Rest = Minutes % 60;
    if (Hours == 0) return FText::Format(LOCTEXT("MinutesFmt", "{0} min"), FText::AsNumber(Rest));
    if (Rest == 0) return FText::Format(LOCTEXT("HoursFmt", "{0} h"), FText::AsNumber(Hours));
    return FText::Format(LOCTEXT("HoursMinutesFmt", "{0} h {1} min"), FText::AsNumber(Hours), FText::AsNumber(Rest));
}

FText PressureText(const FName Pressure)
{
    if (Pressure == TEXT("low")) return LOCTEXT("PressureLow", "Calm");
    if (Pressure == TEXT("steady")) return LOCTEXT("PressureSteady", "Steady");
    if (Pressure == TEXT("high")) return LOCTEXT("PressureHigh", "High");
    return LOCTEXT("PressureVeryHigh", "Very high");
}

FText FigureParts(const FPWSchoolFigureView& Figure)
{
    TArray<FText> Parts;
    for (const FPWSchoolFigurePart& Part : Figure.Parts)
        Parts.Add(Part.TraitId.IsNone() ? FText::Format(LOCTEXT("PartBase", "{0} for everyone"), FText::AsNumber(Part.Points))
                                        : FText::Format(LOCTEXT("PartFmt", "{0} from {1} (rank {2})"), FText::AsNumber(Part.Points), Part.TraitName, FText::AsNumber(Part.Rank)));
    return FText::Join(LOCTEXT("PartJoin", "\n"), Parts);
}

namespace
{
/** A word for a room or ground; a plural only where the number says something. */
FText SwCounted(const std::string_view Use, const int32 Count)
{
    if (Use == "classroom") return FText::Format(LOCTEXT("RoomClass", "{0} classrooms"), Count);
    if (Use == "science_lab") return FText::Format(LOCTEXT("RoomLab", "{0} science {0}|plural(one=laboratory,other=laboratories)"), Count);
    if (Use == "computer_lab") return FText::Format(LOCTEXT("RoomComputer", "{0} computing {0}|plural(one=room,other=rooms)"), Count);
    if (Use == "rune_workshop") return FText::Format(LOCTEXT("RoomRune", "{0} rune {0}|plural(one=workshop,other=workshops)"), Count);
    if (Use == "library") return LOCTEXT("RoomLibrary", "Living library");
    if (Use == "auditorium") return LOCTEXT("RoomAuditorium", "Auditorium");
    if (Use == "canteen") return LOCTEXT("RoomCanteen", "Canteen");
    if (Use == "medical_room") return LOCTEXT("RoomMedical", "Medical room");
    if (Use == "indoor_sports_hall") return LOCTEXT("RoomSports", "Indoor sports hall and gym");
    if (Use == "practice_hall") return LOCTEXT("RoomPractice", "Practice arena, equal in every school");
    if (Use == "glasshouse") return LOCTEXT("RoomGlass", "Gate-plant glasshouse");
    if (Use == "art_room") return LOCTEXT("RoomArt", "Art and music rooms");
    return FText::GetEmpty();
}

FText SwGround(const std::string_view Use)
{
    if (Use == "running_track") return LOCTEXT("GroundTrack", "400 m track and football ground");
    if (Use == "cricket_ground") return LOCTEXT("GroundCricket", "Cricket ground");
    if (Use == "swimming_pool") return LOCTEXT("GroundPool", "Swimming pool");
    if (Use == "courts") return LOCTEXT("GroundCourts", "Open courts");
    if (Use == "hover_court") return LOCTEXT("GroundHover", "Hover court");
    if (Use == "lake") return LOCTEXT("GroundLake", "A lake with boats");
    if (Use == "riding_ground") return LOCTEXT("GroundRiding", "Riding ground and stables");
    if (Use == "archery_ground") return LOCTEXT("GroundArchery", "Archery ground");
    if (Use == "hockey_ground") return LOCTEXT("GroundHockey", "Hockey ground");
    if (Use == "kitchen_garden") return LOCTEXT("GroundKitchen", "Kitchen garden");
    return FText::GetEmpty();
}
} // namespace

TArray<FPWCampusFacility> Facilities(const PerfectWorld::CampusPlan& Plan)
{
    TArray<FPWCampusFacility> Result;
    for (const std::string_view Use : {"lake", "riding_ground", "archery_ground", "hockey_ground", "kitchen_garden"})
        if (Plan.FindGround(Use) != nullptr) Result.Add({SwGround(Use), true});
    for (const PerfectWorld::CampusBuilding& Building : Plan.Buildings)
        if (Building.Id == "observatory") Result.Add({LOCTEXT("Observatory", "Observatory"), true});
    for (const std::string_view Use : {"classroom", "science_lab", "computer_lab", "rune_workshop", "library", "practice_hall"})
        if (const int32 Count = Plan.CountRooms(Use)) Result.Add({SwCounted(Use, Count), false});
    for (const std::string_view Use : {"running_track", "cricket_ground", "swimming_pool", "courts", "hover_court"})
        if (Plan.FindGround(Use) != nullptr) Result.Add({SwGround(Use), false});
    for (const std::string_view Use : {"indoor_sports_hall", "auditorium", "art_room", "glasshouse", "canteen", "medical_room"})
        if (const int32 Count = Plan.CountRooms(Use)) Result.Add({SwCounted(Use, Count), false});
    return Result;
}

FText CampusSize(const PerfectWorld::CampusPlan& Plan)
{
    FNumberFormattingOptions OneDigit;
    OneDigit.SetMinimumFractionalDigits(1).SetMaximumFractionalDigits(1);
    return FText::Format(LOCTEXT("SizeFmt", "{0} hectares \u00B7 {1} buildings \u00B7 {2} trees"), FText::AsNumber(static_cast<double>(Plan.AreaSquareMetres) / 10000.0, &OneDigit),
                         FText::AsNumber(static_cast<int32>(Plan.Buildings.size())), FText::AsNumber(static_cast<int32>(Plan.Trees.size())));
}

FText Narration(const FPWSchoolView& School)
{
    const FText Said = FText::Format(LOCTEXT("NarrationFmt", "{0}. {1}, {2}. {3}. {4}"), School.Name, School.TypeName, School.Area, StateText(School.State), PlaceLine(School));
    if (!School.bSelected) return Said;
    return FText::Format(School.State == EPWSchoolState::Closed ? LOCTEXT("NarrationLost", "{0}. Your school, but no longer open to you") : LOCTEXT("NarrationChosen", "{0}. Your school, selected"), Said);
}
} // namespace PWSchoolWords

#undef LOCTEXT_NAMESPACE
