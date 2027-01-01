#include "UI/SPWSchoolPage.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "CampusPlan.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWSchoolWords.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWCampusPlan.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldSchoolPage"

// The right half of the school page: one school in full. It is built again whenever another school is looked at or the
// answers change, so every line here can be a plain value.
namespace
{
TSharedRef<SWidget> SdHeading(const FText& Text) { return PWUI::MakePx(Text, 18.0f, PWUI::EFontWeight::SemiBold, PWUI::FStyle::Get().Accent, true); }

/** Two columns side by side, or one under the other where there is no room. */
TSharedRef<SWidget> SdPair(const TSharedRef<SWidget>& Left, const TSharedRef<SWidget>& Right, const bool bStacked, const float LeftShare = 1.0f, const float Gap = 28.0f)
{
    if (bStacked) return SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Left] + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 16.0f, 0.0f, 0.0f)[Right];
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(LeftShare)[Left]
        + SHorizontalBox::Slot().FillWidth(1.0f).Padding(Gap, 0.0f, 0.0f, 0.0f)[Right];
}

/** A line with a small sign before it. */
TSharedRef<SWidget> SdLine(const TSharedRef<SWidget>& Sign, const FText& Text, const FLinearColor& Colour, const float Pixels = 18.0f)
{
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.0f, 6.0f, 12.0f, 0.0f)[SNew(SBox).WidthOverride(16.0f).HAlign(HAlign_Center)[Sign]]
        + SHorizontalBox::Slot().FillWidth(1.0f)[PWUI::MakePx(Text, Pixels, PWUI::EFontWeight::Regular, Colour, true)];
}

/** How far a figure reaches on the way to what a place needs. The words beside it say the same. */
TSharedRef<SWidget> SdMeter(const FPWSchoolNeedView& Need)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const float Have = FMath::Clamp(Need.Have / 100.0f, 0.01f, 1.0f), Bar = FMath::Clamp(Need.Need / 100.0f, 0.01f, 0.995f);
    const auto Part = [](const float Share) { return FMath::Max(0.001f, Share); };
    return SNew(SBox).HeightOverride(14.0f).Visibility(EVisibility::HitTestInvisible)
        [SNew(SOverlay)
            + SOverlay::Slot().VAlign(VAlign_Center)[SNew(SBox).HeightOverride(6.0f)[SNew(SImage).Image(&Style.BrushTrack)]]
            + SOverlay::Slot().VAlign(VAlign_Center)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(Part(Have))[SNew(SBox).HeightOverride(6.0f)[SNew(SImage).Image(Need.bMet ? &Style.BrushFillGood : &Style.BrushFillDanger)]]
                + SHorizontalBox::Slot().FillWidth(Part(1.0f - Have))]
            + SOverlay::Slot()
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(Part(Bar))
                + SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(3.0f)[SNew(SImage).Image(&Style.BrushFillAccent)]]
                + SHorizontalBox::Slot().FillWidth(Part(1.0f - Bar))]];
}
} // namespace

void SPWSchoolPage::FillDetails()
{
    ChooseButton.Reset();
    const FPWSchoolView* School = Looked();
    if (School == nullptr || !DetailBox.IsValid()) return;
    const bool bCompact = Layout == ELayout::Compact, bWide = Layout == ELayout::Wide;
    const float Gap = bWide ? 20.0f : 16.0f;
    const TSharedRef<SVerticalBox> Body = SNew(SVerticalBox);
    const auto Add = [&Body, Gap](const TSharedRef<SWidget>& Part, const bool bRule)
    {
        if (bRule) Body->AddSlot().AutoHeight().Padding(0.0f, Gap, 0.0f, 0.0f)[PWUI::MakeRule()];
        Body->AddSlot().AutoHeight().Padding(0.0f, Body->NumSlots() == 0 ? 0.0f : bRule ? Gap - 4.0f : 16.0f, 0.0f, 0.0f)[Part];
    };
    Add(BuildHeader(*School), false);
    Add(BuildVerdict(*School), false);
    Add(SdPair(BuildCampus(*School), BuildWaysIn(*School), bCompact, 1.12f, 26.0f), false);
    Add(BuildCharacter(*School), true);
    Add(BuildDay(*School), true);
    Add(BuildFacilities(*School), true);
    Add(BuildUniform(*School), true);
    DetailBox->SetContent(PWUI::MakePanel(Body, bWide ? FMargin(30.0f, 26.0f, 30.0f, 28.0f) : bCompact ? FMargin(18.0f, 16.0f, 18.0f, 20.0f) : FMargin(26.0f, 22.0f, 26.0f, 24.0f)));
}

TSharedRef<SWidget> SPWSchoolPage::BuildHeader(const FPWSchoolView& School)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const bool bWide = Layout == ELayout::Wide, bCompact = Layout == ELayout::Compact;
    const float Crest = bWide ? 104.0f : bCompact ? 60.0f : 88.0f;
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(bCompact ? VAlign_Top : VAlign_Center).Padding(0.0f, 0.0f, bCompact ? 14.0f : 22.0f, 0.0f)
        [SNew(SPWPicture).Path(School.CrestPicture).Size(FVector2D(Crest, Crest))]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(School.Name, bWide ? 33.0f : bCompact ? 24.0f : 28.0f, EFontWeight::Heading, Style.TextPrimary, true)]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(FText::Format(LOCTEXT("KindFmt", "{0} \u00B7 {1}"), School.TypeName, School.Area), 17.0f, EFontWeight::SemiBold, Style.Accent, true)]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)[PWUI::MakePx(School.Character, 18.0f, EFontWeight::Regular, Style.TextSecondary, true)]];
}

TSharedRef<SWidget> SPWSchoolPage::BuildVerdict(const FPWSchoolView& School)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FLinearColor Colour = PWSchoolWords::StateColour(School.State);
    const bool bClosed = School.State == EPWSchoolState::Closed;
    const TSharedRef<SVerticalBox> Words = SNew(SVerticalBox);
    Words->AddSlot().AutoHeight()[PWUI::MakePx(PWSchoolWords::StateText(School.State), 23.0f, EFontWeight::SemiBold, Colour, true)];
    Words->AddSlot().AutoHeight()[PWUI::MakePx(PWSchoolWords::PlaceLine(School), 19.0f, EFontWeight::SemiBold, Style.TextPrimary, true)];
    for (const FText& Line : PWSchoolWords::Explain(School, Model->SchoolChoice.MonthlyBudgetRupees))
        Words->AddSlot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 0.0f)[PWUI::MakePx(Line, 17.0f, EFontWeight::Regular, bClosed ? Style.TextPrimary : Style.TextSecondary, true)];

    TSharedPtr<SWidget> Action;
    if (School.bSelected)
        Action = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 10.0f, 0.0f)
            [SNew(SOverlay)
                + SOverlay::Slot()[PWUI::MakeDiamond(bClosed ? PWUI::EDiamond::OffHere : PWUI::EDiamond::Proposed, FText::GetEmpty(), 40.0f)]
                + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[PWUI::MakeIcon(bClosed ? TEXT("closed") : TEXT("tick"), 18.0f, FSlateColor(bClosed ? Style.Danger : Style.Background))]]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [SNew(SPWLabelRoom)[PWUI::MakePx(bClosed ? LOCTEXT("StillYours", "Your choice until now") : LOCTEXT("Yours", "Your school"), 19.0f, EFontWeight::SemiBold, Style.TextPrimary)]];
    else if (!bClosed)
    {
        const FName Id = School.Id;
        ChooseButton = PWUI::MakeFormButton(LOCTEXT("Choose", "Choose this school"), PWUI::EButtonKind::Primary,
            FOnClicked::CreateLambda([this, Id]() { Press(Id); return FReply::Handled(); }), true, 52.0f, 18.0f, nullptr, false, 210.0f);
        Action = ChooseButton;
    }
    const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.0f, 3.0f, 16.0f, 0.0f)[PWUI::MakeIcon(PWSchoolWords::StateIcon(School.State), 30.0f, FSlateColor(Colour))]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Words];
    const TSharedRef<SVerticalBox> Whole = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Row];
    if (Action.IsValid() && Layout == ELayout::Compact) Whole->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0.0f, 10.0f, 0.0f, 0.0f)[Action.ToSharedRef()];
    else if (Action.IsValid()) Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(20.0f, 0.0f, 0.0f, 0.0f)[Action.ToSharedRef()];
    return SNew(SPWPlate).BorderImage(&Style.BrushInset).Padding(FMargin(20.0f, 14.0f, 18.0f, 14.0f))[Whole];
}

TSharedRef<SWidget> SPWSchoolPage::BuildCampus(const FPWSchoolView& School)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const UPerfectWorldCharacterCreatorSubsystem* Creator = Model->GetSubsystem();
    const TSharedPtr<const PerfectWorld::CampusPlan> Plan = Creator != nullptr ? Creator->GetSchoolCampus(School.Id) : nullptr;
    const TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
    if (!Plan.IsValid()) return Column;
    Column->AddSlot().AutoHeight()
    [SNew(SPWPlate).BorderImage(&Style.BrushInset).Padding(FMargin(4.0f)).HAlign(HAlign_Center)
        [SNew(SPWCampusPlan).Plan(Plan).Height(Layout == ELayout::Wide ? 336.0f : Layout == ELayout::Narrow ? 300.0f : 320.0f)]];
    Column->AddSlot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 4.0f)[PWUI::MakePx(PWSchoolWords::CampusSize(*Plan), 17.0f, EFontWeight::SemiBold, Style.TextPrimary, true)];
    // The key to the numbers on the drawing, down two columns.
    const TArray<FPWCampusMark> Marks = PWCampus::Marks(*Plan);
    const int32 Half = (Marks.Num() + 1) / 2;
    const auto KeyColumn = [&Marks, &Style](const int32 From, const int32 To)
    {
        const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox);
        for (int32 Index = From; Index < FMath::Min(To, Marks.Num()); ++Index)
            Lines->AddSlot().AutoHeight()
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(26.0f)[PWUI::MakePx(FText::AsNumber(Index + 1), 16.0f, PWUI::EFontWeight::Bold, Style.AccentBright)]]
                + SHorizontalBox::Slot().FillWidth(1.0f)[PWUI::MakePx(Marks[Index].Name, 16.0f, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]];
        return Lines;
    };
    Column->AddSlot().AutoHeight()
    [SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f)[KeyColumn(0, Half)]
        + SHorizontalBox::Slot().FillWidth(1.0f).Padding(10.0f, 0.0f, 0.0f, 0.0f)[KeyColumn(Half, Marks.Num())]];
    return Column;
}

TSharedRef<SWidget> SPWSchoolPage::BuildWaysIn(const FPWSchoolView& School)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
    Column->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 2.0f)[SdHeading(School.Routes.Num() == 1 ? LOCTEXT("WayIn", "The way in") : LOCTEXT("WaysIn", "Ways in"))];
    for (const FPWSchoolRouteView& Route : School.Routes)
    {
        const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox);
        Lines->AddSlot().AutoHeight()
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 10.0f, 0.0f)
            [PWUI::MakeIcon(Route.bOpen ? (Route.bAward ? TEXT("award") : TEXT("tick")) : TEXT("closed"), 20.0f, FSlateColor(Route.bOpen ? (Route.bAward ? Style.AccentBright : Style.Good) : Style.TextMuted))]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[PWUI::MakePx(Route.Name, 18.0f, EFontWeight::SemiBold, Route.bOpen ? Style.TextPrimary : Style.TextSecondary, true)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8.0f, 0.0f, 0.0f, 0.0f)
            [PWUI::MakePx(PWSchoolWords::Cost(Route.MonthlyRupees), 17.0f, EFontWeight::SemiBold, Route.bCostTooHigh ? Style.Danger : Route.bOpen ? Style.TextPrimary : Style.TextSecondary)]];
        for (const FPWSchoolNeedView& Need : Route.Needs)
        {
            Lines->AddSlot().AutoHeight().Padding(30.0f, 2.0f, 0.0f, 0.0f)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1.0f)[PWUI::MakePx(FText::Format(LOCTEXT("NeedsFmt", "{0} {1}"), PWSchoolWords::MeasureName(Need.Measure), FText::AsNumber(Need.Need)), 16.0f, EFontWeight::Regular, Style.TextSecondary, true)]
                + SHorizontalBox::Slot().AutoWidth()[PWUI::MakePx(FText::Format(LOCTEXT("HaveFmt", "you: {0}"), FText::AsNumber(Need.Have)), 16.0f, EFontWeight::SemiBold, Need.bMet ? Style.Good : Style.Danger)]];
            Lines->AddSlot().AutoHeight().Padding(30.0f, 0.0f, 0.0f, 0.0f)[SdMeter(Need)];
        }
        if (const FText Kept = PWSchoolWords::KeptFor(Route); !Kept.IsEmpty())
            Lines->AddSlot().AutoHeight().Padding(30.0f, 1.0f, 0.0f, 0.0f)[PWUI::MakePx(Kept, 16.0f, EFontWeight::Regular, Route.bHouseholdTooRich ? Style.Danger : Style.TextSecondary, true)];
        if (Route.Needs.IsEmpty() && Route.MaxHouseholdRank >= 4)
            Lines->AddSlot().AutoHeight().Padding(30.0f, 1.0f, 0.0f, 0.0f)[PWUI::MakePx(Route.Places, 16.0f, EFontWeight::Regular, Style.TextSecondary, true)];
        Column->AddSlot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 0.0f)[Lines];
    }
    return Column;
}

TSharedRef<SWidget> SPWSchoolPage::BuildCharacter(const FPWSchoolView& School)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto List = [&Style](const FText& Heading, const TArray<FText>& Lines, const bool bGood)
    {
        const TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
        Column->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)[SdHeading(Heading)];
        for (const FText& Line : Lines)
            Column->AddSlot().AutoHeight().Padding(0.0f, 2.0f)
            [SdLine(bGood ? PWUI::MakeIcon(TEXT("tick"), 16.0f, FSlateColor(Style.Good)) : PWUI::MakeMark(), Line, bGood ? Style.TextPrimary : Style.TextSecondary)];
        return Column;
    };
    return SdPair(List(LOCTEXT("GoodAt", "What it is good at"), School.Strengths, true), List(LOCTEXT("Harder", "What is harder here"), School.Drawbacks, false), Layout == ELayout::Compact);
}

TSharedRef<SWidget> SPWSchoolPage::BuildDay(const FPWSchoolView& School)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto Fact = [&Style](const TCHAR* Icon, const FText& Value, const FText& Label)
    {
        return SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.0f, 3.0f, 14.0f, 0.0f)[PWUI::MakeIcon(FName(Icon), 30.0f, FSlateColor(Style.Accent))]
            + SHorizontalBox::Slot().FillWidth(1.0f)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Value, 20.0f, EFontWeight::SemiBold, Style.TextPrimary, true)]
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Label, 16.0f, EFontWeight::Regular, Style.TextSecondary, true)]];
    };
    const bool bCompact = Layout == ELayout::Compact;
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 8.0f)[SdHeading(LOCTEXT("EveryDay", "An ordinary day"))]
        + SVerticalBox::Slot().AutoHeight()
        [SdPair(Fact(TEXT("pod"), FText::Format(LOCTEXT("TravelFmt", "{0} each way"), PWSchoolWords::Minutes(School.TravelMinutes)), FText::Format(LOCTEXT("TravelBy", "By {0}"), School.TravelBy)),
                Fact(TEXT("learning_discipline"), FText::Format(LOCTEXT("HomeworkFmt", "{0} of homework"), PWSchoolWords::Minutes(School.HomeworkMinutes)),
                     FText::Format(LOCTEXT("OutsideFmt", "{0} with the ride there and back"), PWSchoolWords::Minutes(School.OutsideClassMinutes))), bCompact)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 12.0f, 0.0f, 0.0f)
        [SdPair(Fact(TEXT("person"), FText::Format(LOCTEXT("ClassFmt", "{0} in a class"), FText::AsNumber(School.ClassSize)), FText::Format(LOCTEXT("PupilsFmt", "{0} pupils. Pressure: {1}"), FText::AsNumber(School.Pupils), PWSchoolWords::PressureText(School.Pressure))),
                Fact(TEXT("clock"), School.LaboratoryWaitMinutes == 0 ? LOCTEXT("NoWait", "No queue for laboratories") : FText::Format(LOCTEXT("WaitFmt", "{0} queue for laboratories"), PWSchoolWords::Minutes(School.LaboratoryWaitMinutes)),
                     FText::Format(LOCTEXT("WaitMore", "Library {0}, sports grounds {1}"), PWSchoolWords::Minutes(School.LibraryWaitMinutes), PWSchoolWords::Minutes(School.SportsWaitMinutes))), bCompact)];
}

TSharedRef<SWidget> SPWSchoolPage::BuildFacilities(const FPWSchoolView& School)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const UPerfectWorldCharacterCreatorSubsystem* Creator = Model->GetSubsystem();
    const TSharedPtr<const PerfectWorld::CampusPlan> Plan = Creator != nullptr ? Creator->GetSchoolCampus(School.Id) : nullptr;
    const TSharedRef<SVerticalBox> Body = SNew(SVerticalBox);
    Body->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)[SdHeading(LOCTEXT("OnCampus", "On the campus"))];
    if (!Plan.IsValid()) return Body;
    const TArray<FPWCampusFacility> Places = PWSchoolWords::Facilities(*Plan);
    const int32 Half = (Places.Num() + 1) / 2;
    const auto Half1 = [&](const int32 From, const int32 To)
    {
        const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox);
        for (int32 Index = From; Index < FMath::Min(To, Places.Num()); ++Index)
            Lines->AddSlot().AutoHeight().Padding(0.0f, 1.0f)[SdLine(PWUI::MakeMark(), Places[Index].Name, Places[Index].bSpecial ? Style.AccentBright : Style.TextPrimary, 17.0f)];
        return Lines;
    };
    Body->AddSlot().AutoHeight()[SdPair(Half1(0, Half), Half1(Half, Places.Num()), false)];
    Body->AddSlot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 0.0f)
    [PWUI::MakePx(LOCTEXT("Equal", "A finer campus saves time. It never makes a student stronger: the practice arena and the Awakening are the same in every school."), 16.0f, PWUI::EFontWeight::Regular, Style.TextSecondary, true)];
    return Body;
}

TSharedRef<SWidget> SPWSchoolPage::BuildUniform(const FPWSchoolView& School)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto Cloth = [&Style](const FLinearColor& Colour)
    {
        // The brush lives as long as the picture that draws it.
        const TSharedRef<FSlateRoundedBoxBrush> Brush = MakeShared<FSlateRoundedBoxBrush>(Colour, 5.0f, Style.Accent, 1.5f);
        return SNew(SBox).WidthOverride(44.0f).HeightOverride(44.0f)[SNew(SImage).Image_Lambda([Brush]() -> const FSlateBrush* { return &Brush.Get(); })];
    };
    const TSharedRef<SVerticalBox> Body = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Cloth(School.UniformMain)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8.0f, 0.0f, 18.0f, 0.0f)[Cloth(School.UniformSecond)]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[SdHeading(LOCTEXT("Uniform", "Uniform"))]
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(School.UniformText, 18.0f, EFontWeight::Regular, Style.TextPrimary, true)]]];
    if (!School.bOwnCampus)
        Body->AddSlot().AutoHeight().Padding(0.0f, 14.0f, 0.0f, 0.0f)[PWUI::MakePx(PWSchoolWords::SiteNote(School), 16.0f, EFontWeight::Medium, Style.Accent, true)];
    return Body;
}

#undef LOCTEXT_NAMESPACE
