#include "UI/SPWIdentityPage.h"

#include "Fonts/FontCache.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/DateTime.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldIdentityPage"

namespace
{
FText IdentityMonthName(int32 Month)
{
    switch (Month)
    {
    case 1: return LOCTEXT("MonthJan", "January");
    case 2: return LOCTEXT("MonthFeb", "February");
    case 3: return LOCTEXT("MonthMar", "March");
    case 4: return LOCTEXT("MonthApr", "April");
    case 5: return LOCTEXT("MonthMay", "May");
    case 6: return LOCTEXT("MonthJun", "June");
    case 7: return LOCTEXT("MonthJul", "July");
    case 8: return LOCTEXT("MonthAug", "August");
    case 9: return LOCTEXT("MonthSep", "September");
    case 10: return LOCTEXT("MonthOct", "October");
    case 11: return LOCTEXT("MonthNov", "November");
    default: return LOCTEXT("MonthDec", "December");
    }
}

FText IdentityPlain(int32 Number)
{
    return FText::AsCultureInvariant(FString::FromInt(Number));
}

TSharedRef<SWidget> IdentityLabelled(const FText& Label, const TSharedRef<SWidget>& Field)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(2.0f, 0.0f, 0.0f, 6.0f)
        [
            PWUI::MakePx(Label, 17, PWUI::EFontWeight::SemiBold, Style.Accent)
        ]
        + SVerticalBox::Slot().AutoHeight()
        [
            Field
        ];
}

/** The box with the line under it that shows the limit. Out is the box itself. */
TSharedRef<SWidget> IdentityMakeBox(TSharedPtr<SEditableTextBox>& Out, const FString& Initial, const FText& Hint, int32 Max,
                                    TFunction<void(const FString&)> OnChanged)
{
    const PWUI::FLimitedText Made = PWUI::MakeLimitedText(Initial, Hint, Max, false, MoveTemp(OnChanged));
    Out = Made.Box;
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Made.Box.ToSharedRef()]
        + SVerticalBox::Slot().AutoHeight()[Made.Note.ToSharedRef()];
}
} // namespace

void SPWIdentityPage::Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    const FPWIdentityView& Start = Model->Identity;

    TSharedPtr<SEditableTextBox> Given, Family;
    const TSharedRef<SWidget> GivenBox = IdentityMakeBox(
        Given, Start.GivenName, LOCTEXT("GivenHint", "Given name"), Start.MaxNameCharacters,
        [this](const FString& Value) { Model->Edit([&Value](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetGivenName(Value); }); });
    const TSharedRef<SWidget> FamilyBox = IdentityMakeBox(
        Family, Start.FamilyName, LOCTEXT("FamilyHint", "Family name"), Start.MaxNameCharacters,
        [this](const FString& Value) { Model->Edit([&Value](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetFamilyName(Value); }); });
    const TSharedRef<SWidget> PronounsField = IdentityMakeBox(
        PronounsBox, Start.Pronouns, LOCTEXT("PronounsHint", "For example she/her, he/him, they/them, or your own"), 16,
        [this](const FString& Value) { Model->Edit([&Value](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetPronouns(Value); }); });
    const TSharedRef<SWidget> LanguageField = IdentityMakeBox(
        LanguageBox, Start.PrimaryLanguage, LOCTEXT("LanguageHint", "The language you speak most at home"), 16,
        [this](const FString& Value) { Model->Edit([&Value](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetPrimaryLanguage(Value); }); });

    NamesPanel = BuildNamesPanel(GivenBox, FamilyBox, PronounsField, LanguageField);
    DatePanel = BuildDatePanel();
    SchoolCard = BuildSchoolCard();
    ChildSlot[SAssignNew(Body, SBox)];
    Arrange(false);
}

void SPWIdentityPage::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    const float Width = static_cast<float>(AllottedGeometry.GetLocalSize().X);
    if (Width <= 1.0f || (Width < 1060.0f) == bStacked) return;
    const TSharedPtr<SWidget> Focused = FSlateApplication::Get().GetKeyboardFocusedWidget();
    const bool bMine = HasFocusedDescendants();
    Arrange(Width < 1060.0f);
    if (bMine && Focused.IsValid()) FSlateApplication::Get().SetKeyboardFocus(Focused, EFocusCause::SetDirectly);
}

void SPWIdentityPage::Arrange(const bool bInStacked)
{
    bStacked = bInStacked;
    Body->SetContent(SNullWidget::NullWidget);
    const TSharedRef<SVerticalBox> Birth = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[DatePanel.ToSharedRef()]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 24.0f, 0.0f, 0.0f)[SchoolCard.ToSharedRef()];
    if (bStacked) Body->SetContent(SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[NamesPanel.ToSharedRef()]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 16.0f, 0.0f, 0.0f)[Birth]);
    else Body->SetContent(SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.15f).Padding(0.0f, 0.0f, 28.0f, 0.0f)[NamesPanel.ToSharedRef()]
        + SHorizontalBox::Slot().FillWidth(1.0f)[Birth]);
}

TSharedRef<SWidget> SPWIdentityPage::BuildNamesPanel(const TSharedRef<SWidget>& GivenBox, const TSharedRef<SWidget>& FamilyBox,
                                                     const TSharedRef<SWidget>& PronounsField, const TSharedRef<SWidget>& LanguageField)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto WithChips = [](const TSharedRef<SWidget>& Box, const TSharedRef<SWidget>& Chips)
    {
        return SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Box]
            + SVerticalBox::Slot().AutoHeight()[Chips];
    };
    return PWUI::MakePanel(SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1.0f).Padding(0.0f, 0.0f, 12.0f, 0.0f)[IdentityLabelled(LOCTEXT("GivenLabel", "Given name"), GivenBox)]
            + SHorizontalBox::Slot().FillWidth(1.0f).Padding(12.0f, 0.0f, 0.0f, 0.0f)[IdentityLabelled(LOCTEXT("FamilyLabel", "Family name"), FamilyBox)]
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 12.0f, 0.0f, 0.0f)
        [IdentityLabelled(LOCTEXT("PronounsLabel", "Pronouns"), WithChips(PronounsField, BuildChipRow({TEXT("she/her"), TEXT("he/him"), TEXT("they/them")}, true)))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 28.0f, 0.0f, 0.0f)
        [IdentityLabelled(LOCTEXT("LanguageLabel", "Primary language"), WithChips(LanguageField,
            BuildChipRow({TEXT("Bengali"), TEXT("Hindi"), TEXT("English"), TEXT("Urdu"), TEXT("Nepali")}, false)))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 28.0f, 0.0f, 0.0f)
        [IdentityLabelled(LOCTEXT("HomeCityLabel", "Home city"),
            PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return FText::FromString(Model->Identity.HomeCity); }), 24.0f, PWUI::EFontWeight::Heading, Style.TextPrimary, true))],
        FMargin(38.0f, 32.0f));
}

TSharedRef<SWidget> SPWIdentityPage::BuildSchoolCard()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto Live = [](TFunction<FText()> Read) { return TAttribute<FText>::CreateLambda(MoveTemp(Read)); };
    // Nothing here is a new fact: it is what the fields say, on the card this student carries.
    return SNew(SPWPlate).BorderImage(&Style.BrushCard).Padding(FMargin(26.0f, 22.0f))
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 26.0f, 0.0f)
            [SNew(SPWPicture).Size(FVector2D(112.0, 112.0)).Path_Lambda([this]()
                {
                    const FPWSchoolView* Chosen = Model->SchoolChoice.Selected();
                    return Chosen != nullptr ? Chosen->CrestPicture : FName(TEXT("Look/crest_nabapara_vidyalaya"));
                })]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Live([this]() { return FText::Format(LOCTEXT("SchoolFmt", "{0} · Class XI"), Model->Summary.SchoolName); }), 17.0f, PWUI::EFontWeight::SemiBold, Style.Accent, true)]
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Live([this]() { return Model->Summary.FullName; }), 30.0f, PWUI::EFontWeight::Heading, Style.TextPrimary, true)]
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Live([this]() { return FText::Format(LOCTEXT("CardBorn", "Born {0}"), Model->Summary.BirthDateText); }), 18.0f, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]
                + SVerticalBox::Slot().AutoHeight()
                [PWUI::MakePx(Live([this]() { return FText::Format(LOCTEXT("CardSpeaks", "{0} · {1}"), Model->Summary.PronounsText, Model->Summary.LanguageText); }), 18.0f, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]
            ]
        ];
}

TSharedRef<SWidget> SPWIdentityPage::BuildChipRow(const TArray<FString>& Choices, bool bPronouns)
{
    const TSharedRef<SWrapBox> Row = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(10.0, 10.0));
    for (const FString& Choice : Choices)
    {
        Row->AddSlot()
        [
            PWUI::MakeButton(
                FText::FromString(Choice), PWUI::EButtonKind::Chip,
                FOnClicked::CreateLambda([this, Choice, bPronouns]()
                {
                    const TSharedPtr<SEditableTextBox> Box = bPronouns ? PronounsBox : LanguageBox;
                    if (Box.IsValid())
                    {
                        Box->SetText(FText::FromString(Choice));
                    }
                    Model->Edit([&Choice, bPronouns](UPerfectWorldCharacterCreatorSubsystem& Creator)
                    {
                        return bPronouns ? Creator.SetPronouns(Choice) : Creator.SetPrimaryLanguage(Choice);
                    });
                    return FReply::Handled();
                }),
                true, 16, 0.0f,
                TAttribute<bool>::CreateLambda([this, Choice, bPronouns]()
                {
                    return (bPronouns ? Model->Identity.Pronouns : Model->Identity.PrimaryLanguage) == Choice;
                }))
        ];
    }
    return Row;
}

TSharedRef<SWidget> SPWIdentityPage::BuildDatePart(const FText& Label, TAttribute<FText> Value, int32 Part)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto Stepper = [this, Part, &Style, &Label](const FText& Sign, const int32 Direction)
    {
        const TSharedRef<SWidget> Button = PWUI::MakeContentButton(SNew(SBox).WidthOverride(44.0f).HeightOverride(44.0f).HAlign(HAlign_Center).VAlign(VAlign_Center)
            [PWUI::MakePx(Sign, 24.0f, PWUI::EFontWeight::SemiBold, Style.TextPrimary)], PWUI::EButtonKind::Secondary,
            FOnClicked::CreateLambda([this, Part, Direction]() { StepBirth(Part, Direction); return FReply::Handled(); }), false, true, FMargin(0.0f));
#if WITH_ACCESSIBILITY
        Button->SetAccessibleBehavior(EAccessibleBehavior::Custom, FText::Format(Direction > 0 ? LOCTEXT("Later", "{0}: later") : LOCTEXT("Earlier", "{0}: earlier"), Label));
#endif
        return Button;
    };
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[PWUI::MakePx(Label, 16.0f, PWUI::EFontWeight::Medium, Style.TextSecondary)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 6.0f, 0.0f, 0.0f)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth()[Stepper(INVTEXT("\u2212"), -1)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [
                SNew(SBox).WidthOverride(Part == 1 ? 124.0f : Part == 0 ? 52.0f : 72.0f)
                [
                    SNew(STextBlock).Text(Value).Font(PWUI::FontPx(24.0f, PWUI::EFontWeight::SemiBold))
                    .ColorAndOpacity(FSlateColor(Style.TextPrimary)).Justification(ETextJustify::Center)
                ]
            ]
            + SHorizontalBox::Slot().AutoWidth()[Stepper(INVTEXT("+"), +1)]
        ];
}

TSharedRef<SWidget> SPWIdentityPage::BuildDatePanel()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto Live = [](TFunction<FText()> Read) { return TAttribute<FText>::CreateLambda(MoveTemp(Read)); };
    const TSharedRef<SWrapBox> Parts = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(22.0, 14.0));
    Parts->AddSlot()[BuildDatePart(LOCTEXT("DayLabel", "Day"), Live([this]() { return IdentityPlain(Model->Identity.BirthDay); }), 0)];
    Parts->AddSlot()[BuildDatePart(LOCTEXT("MonthLabel", "Month"), Live([this]() { return IdentityMonthName(Model->Identity.BirthMonth); }), 1)];
    Parts->AddSlot()[BuildDatePart(LOCTEXT("YearLabel", "Year"), Live([this]() { return IdentityPlain(Model->Identity.BirthYear); }), 2)];
    return PWUI::MakePanel(SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(LOCTEXT("DobLabel", "Date of birth"), 17.0f, PWUI::EFontWeight::SemiBold, Style.Accent)]
        + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Live([this]() { return Model->Summary.BirthDateText; }), 38.0f, PWUI::EFontWeight::Heading, Style.TextPrimary, true)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 18.0f)
        [PWUI::MakePx(Live([this]() { return FText::Format(LOCTEXT("AgeFmt", "Age on 2 June 2042: {0}"), IdentityPlain(Model->Identity.AgeOnCampaignStart)); }), 19.0f, PWUI::EFontWeight::SemiBold, Style.Good)]
        + SVerticalBox::Slot().AutoHeight()[Parts]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
        [PWUI::MakePx(Live([this]()
        {
            const FPWIdentityView& Id = Model->Identity;
            return FText::Format(
                LOCTEXT("WindowFmt", "You are exactly 16 when the story opens, so the date must fall between {0} {1} {2} and {3} {4} {5}. The buttons stop at those two dates."),
                IdentityPlain(Id.EarliestDay), IdentityMonthName(Id.EarliestMonth), IdentityPlain(Id.EarliestYear),
                IdentityPlain(Id.LatestDay), IdentityMonthName(Id.LatestMonth), IdentityPlain(Id.LatestYear));
        }), 17.0f, PWUI::EFontWeight::Regular, Style.TextSecondary, true)], FMargin(38.0f, 28.0f));
}

void SPWIdentityPage::StepBirth(int32 Part, int32 Direction)
{
    const FPWIdentityView& Id = Model->Identity;
    int32 Year = Id.BirthYear;
    int32 Month = Id.BirthMonth;
    int32 Day = Id.BirthDay;

    if (Part == 0)
    {
        const FDateTime Next = FDateTime(Year, Month, Day) + FTimespan::FromDays(Direction);
        Year = Next.GetYear();
        Month = Next.GetMonth();
        Day = Next.GetDay();
    }
    else if (Part == 1)
    {
        Month += Direction;
        if (Month < 1)
        {
            Month = 12;
            --Year;
        }
        else if (Month > 12)
        {
            Month = 1;
            ++Year;
        }
        Day = FMath::Min(Day, FDateTime::DaysInMonth(Year, Month));
    }
    else
    {
        Year += Direction;
        Day = FMath::Min(Day, FDateTime::DaysInMonth(Year, Month));
    }

    // Stop at the ends of the window. The core still validates whatever is sent.
    FDateTime Candidate(Year, Month, Day);
    const FDateTime Earliest(Id.EarliestYear, Id.EarliestMonth, Id.EarliestDay);
    const FDateTime Latest(Id.LatestYear, Id.LatestMonth, Id.LatestDay);
    if (Candidate < Earliest)
    {
        Candidate = Earliest;
    }
    else if (Candidate > Latest)
    {
        Candidate = Latest;
    }
    Model->Edit([Candidate](UPerfectWorldCharacterCreatorSubsystem& Creator)
    {
        return Creator.SetDateOfBirth(Candidate.GetYear(), Candidate.GetMonth(), Candidate.GetDay());
    });
}

#undef LOCTEXT_NAMESPACE
