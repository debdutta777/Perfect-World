#include "UI/SPWReviewPage.h"

#include "GameClock.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWDoorway.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldReviewPage"

namespace
{
float CpReviewWidthOverride = 0.0f;
}

// Rules the review page follows, linked by name so the PerfectWorld.CreationPause automation can exercise them without a
// header (UP-06). Widths are the page's own logical width.
namespace PWCreationPause
{
/** Below 1100 units the background panel drops under the other sections instead of squeezing them beside it. */
bool ReviewStackTraits(const float Width)
{
    return Width < 1100.0f;
}

/** The size the lit doorway of the first morning is drawn from: 160 where there is room, smaller as the window narrows. */
float ReviewHeroDiameter(const float Width)
{
    return Width >= 1440.0f ? 160.0f : (Width >= 1100.0f ? 120.0f : 88.0f);
}

/** When play opens, from the core's own campaign constants: for example "Monday 2 June 2042, 07:30". */
FText ReviewFirstMorningStamp()
{
    const PerfectWorld::GameInstant Start = PerfectWorld::GameClock::FromCalendar(
        PerfectWorld::CampaignStartYear, PerfectWorld::CampaignStartMonth, PerfectWorld::CampaignStartDay,
        PWLaneLife::CampaignStartMinuteOfDay / 60, PWLaneLife::CampaignStartMinuteOfDay % 60);
    const PerfectWorld::CalendarTime Calendar = PerfectWorld::GameClock::ToCalendar(Start);
    static const TCHAR* const Months[12] = {TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"),
        TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December")};
    const FString Weekday(UTF8_TO_TCHAR(std::string(PerfectWorld::WeekdayName(Calendar.DayOfWeek)).c_str()));
    return FText::FromString(FString::Printf(TEXT("%s %d %s %d, %02d:%02d"), *Weekday, Calendar.Day, Months[FMath::Clamp(Calendar.Month - 1, 0, 11)], Calendar.Year, Calendar.Hour, Calendar.Minute));
}

void SetReviewWidthForTest(const float Width)
{
    CpReviewWidthOverride = Width;
}
} // namespace PWCreationPause

namespace
{
/** The page's own width; before the first layout it reports a roomy window so nothing starts squeezed. */
float CpReviewWidth(const SWidget& Page)
{
    if (CpReviewWidthOverride > 0.0f)
    {
        return CpReviewWidthOverride;
    }
    const float Width = static_cast<float>(Page.GetCachedGeometry().GetLocalSize().X);
    return Width > 1.0f ? Width : 1920.0f;
}

/** One beat of the first morning: an icon, a line, and a quieter line beneath it that collapses when empty. */
TSharedRef<SWidget> CpMakeMorningBeat(const FName Icon, const TAttribute<FText>& Line, const TAttribute<FText>& Sub)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<STextBlock> SubText = PWUI::MakePx(Sub, 17, PWUI::EFontWeight::Regular, Style.TextSecondary, true);
    SubText->SetVisibility(TAttribute<EVisibility>::CreateLambda(
        [Sub]() { return Sub.Get(FText::GetEmpty()).IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; }));
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.0f, 2.0f, 14.0f, 0.0f)
        [
            PWUI::MakeIcon(Icon, 34.0f, FSlateColor(Style.Accent))
        ]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Top)
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [
                PWUI::MakePx(Line, 20, PWUI::EFontWeight::SemiBold, Style.TextPrimary, true)
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 0.0f)
            [
                SubText
            ]
        ];
}
} // namespace

namespace
{
/** Where the first morning begins, named as a place. */
FText CpWakeSentence(const FName HomeKit)
{
    if (HomeKit == TEXT("compact_family_flat")) return LOCTEXT("WakeFamilyFlat", "You wake in a compact family flat.");
    if (HomeKit == TEXT("row_house")) return LOCTEXT("WakeRowHouse", "You wake in a row house.");
    if (HomeKit == TEXT("cooperative_flat")) return LOCTEXT("WakeCooperative", "You wake in an older cooperative flat.");
    if (HomeKit == TEXT("rented_flat")) return LOCTEXT("WakeRented", "You wake in a rented flat.");
    if (HomeKit == TEXT("staff_quarters")) return LOCTEXT("WakeStaff", "You wake in staff quarters.");
    return LOCTEXT("WakeHome", "You wake at home.");
}
} // namespace

void SPWReviewPage::Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    OnJumpToStep = InArgs._OnJumpToStep;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();

    const TSharedRef<SWidget> Who =
        SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            SNew(STextBlock)
            .Text_Lambda([this]() { return Model->Summary.FullName; })
            .Font(PWUI::FontPx(31.0f, PWUI::EFontWeight::Heading))
            .ColorAndOpacity(FSlateColor(Style.TextPrimary))
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 6.0f, 0.0f, 0.0f)
        [
            PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
            {
                return FText::Format(LOCTEXT("BornFmt", "Born {0}. Age {1} on 2 June 2042."), Model->Summary.BirthDateText,
                                     FText::AsNumber(Model->Summary.AgeOnCampaignStart));
            }), 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
        [
            PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
            {
                return FText::Format(LOCTEXT("DetailsFmt", "Pronouns: {0} · Language: {1} · Home city: {2}"),
                                     Model->Summary.PronounsText, Model->Summary.LanguageText, Model->Summary.HomeCityText);
            }), 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)
        ];

    const TSharedRef<SWidget> Household =
        SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            SNew(STextBlock)
            .Text_Lambda([this]() { return Model->Summary.HouseholdName; })
            .Font(PWUI::FontPx(26.0f, PWUI::EFontWeight::Heading)).AutoWrapText(true)
            .ColorAndOpacity(FSlateColor(Style.TextPrimary))
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
        [
            PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
            {
                return FText::Format(LOCTEXT("GuardianFmt", "Guardian: {0}"), Model->Summary.GuardianText);
            }), 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 0.0f)
        [
            PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return Model->Summary.OpeningHomeText; }),
                           18, PWUI::EFontWeight::Regular, Style.TextPrimary, true)
        ];

    const TSharedRef<STextBlock> ReasonText = PWUI::MakePx(
        TAttribute<FText>::CreateLambda([this]()
        {
            return FText::Format(LOCTEXT("ReasonFmt", "Your reason: {0}"), Model->Summary.StreamReason);
        }), 17, PWUI::EFontWeight::Regular, Style.TextSecondary, true);
    ReasonText->SetVisibility(TAttribute<EVisibility>::CreateLambda(
        [this]() { return Model->Summary.StreamReason.IsEmpty() ? EVisibility::Collapsed : EVisibility::Visible; }));

    const TSharedRef<STextBlock> SiteNote = PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return Model->Summary.SchoolSiteNote; }), 16, PWUI::EFontWeight::Regular, Style.TextSecondary, true);
    SiteNote->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return Model->Summary.SchoolSiteNote.IsEmpty() ? EVisibility::Collapsed : EVisibility::Visible; }));
    const TSharedRef<SWidget> ChosenSchool =
        SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.0f, 4.0f, 20.0f, 0.0f)
        [
            SNew(SPWPicture).Size(FVector2D(76.0, 76.0)).Path_Lambda([this]()
            {
                const FPWSchoolView* Chosen = Model->SchoolChoice.Selected();
                return Chosen != nullptr ? Chosen->CrestPicture : FName(TEXT("Look/crest_nabapara_vidyalaya"));
            })
        ]
        + SHorizontalBox::Slot().FillWidth(1.0f)
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return Model->Summary.SchoolName; }), 26, PWUI::EFontWeight::Heading, Style.TextPrimary, true)]
            + SVerticalBox::Slot().AutoHeight()
            [PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return Model->Summary.SchoolPlaceText; }), 18, PWUI::EFontWeight::SemiBold, Style.TextPrimary, true)]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)[SiteNote]
        ];

    const TSharedRef<SWidget> School =
        SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            SNew(STextBlock)
            .Text_Lambda([this]() { return Model->Summary.StreamName; })
            .Font(PWUI::FontPx(24.0f, PWUI::EFontWeight::Heading)).AutoWrapText(true)
            .ColorAndOpacity(FSlateColor(Style.TextPrimary))
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
        [
            ReasonText
        ];

    // The first morning: what the core's summary already says, told as the day it opens on. Nothing here is added to it.
    const TSharedRef<FPWCreationModel> Data = InModel;
    const TSharedRef<SWidget> MorningBeats =
        SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            PWUI::MakePx(LOCTEXT("FirstMorning", "Your first morning"), 32, PWUI::EFontWeight::Heading, Style.TextPrimary, true)
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 12.0f)
        [
            SNew(STextBlock)
            .Tag(TEXT("CpMorningStamp"))
            .Text(PWCreationPause::ReviewFirstMorningStamp())
            .Font(PWUI::FontPx(19.0f, PWUI::EFontWeight::SemiBold))
            .ColorAndOpacity(FSlateColor(Style.Accent))
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 10.0f)
        [
            CpMakeMorningBeat(TEXT("person"),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    return FText::Format(LOCTEXT("BeatWhoFmt", "You are {0}, {1}."), Data->Summary.FullName,
                                         FText::AsNumber(Data->Summary.AgeOnCampaignStart));
                }),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    return Data->Summary.HomeCityText.IsEmpty() ? FText::GetEmpty()
                        : FText::Format(LOCTEXT("BeatWhoSubFmt", "Home city: {0}"), Data->Summary.HomeCityText);
                }))
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 10.0f)
        [
            CpMakeMorningBeat(TEXT("family"),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    if (Data->Summary.bGrewUpInCare) return LOCTEXT("BeatWakeCare", "You wake in a children's home.");
                    return CpWakeSentence(Data->OpeningHome.HomeKitId);
                }),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    const FText Guardian = Data->Summary.GuardianText.IsEmpty() ? FText::GetEmpty()
                        : FText::Format(LOCTEXT("BeatGuardianFmt", "Guardian: {0}"), Data->Summary.GuardianText);
                    if (Data->Summary.bGrewUpInCare && !Data->Summary.CareNote.IsEmpty())
                    {
                        return Guardian.IsEmpty() ? Data->Summary.CareNote
                            : FText::Format(LOCTEXT("BeatCareFmt", "{0}. {1}"), Guardian, Data->Summary.CareNote);
                    }
                    return Guardian;
                }))
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 10.0f)
        [
            CpMakeMorningBeat(TEXT("uniform"),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    return FText::Format(LOCTEXT("BeatSchoolFmt", "You start Class XI at {0}."), Data->Summary.SchoolName);
                }),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    const FPWSchoolView* Chosen = Data->SchoolChoice.Selected();
                    return Chosen != nullptr ? Chosen->UniformText : FText::GetEmpty();
                }))
        ]
        + SVerticalBox::Slot().AutoHeight()
        [
            CpMakeMorningBeat(TEXT("cognition"),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    return FText::Format(LOCTEXT("BeatStreamFmt", "Your stream is {0}."), Data->Summary.StreamName);
                }),
                TAttribute<FText>::CreateLambda([Data]()
                {
                    return Data->Summary.StreamReason.IsEmpty() ? FText::GetEmpty()
                        : FText::Format(LOCTEXT("ReasonFmt2", "Your reason: {0}"), Data->Summary.StreamReason);
                }))
        ];

    const TSharedRef<SWidget> FirstMorning = PWUI::MakeBracketPanel(
        SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 24.0f, 0.0f)
        [
            // The door this life opens from: the chosen household's, or the children's home. Lit either way.
            SNew(SOverlay)
            + SOverlay::Slot()
            [
                SNew(SPWDoorway).CutBottom(11.0f)
                .Household_Lambda([Data]()
                {
                    if (Data->Summary.bGrewUpInCare) return SPWDoorway::ChildrensHome();
                    for (const FPWHouseholdView& Home : Data->Households) if (Home.bSelected) return Home.Id;
                    return FName(NAME_None);
                })
                .Height_Lambda([this]() { return PWCreationPause::ReviewHeroDiameter(CpReviewWidth(*this)) * 1.4f; })
            ]
            + SOverlay::Slot()[SNew(SPWPlate).BorderImage(&Style.BrushEdgeSelected)]
        ]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
        [
            MorningBeats
        ],
        FMargin(30.0f, 24.0f));

    const auto StackedVisibility = [this](const bool bWhenStacked) -> EVisibility
    {
        return PWCreationPause::ReviewStackTraits(CpReviewWidth(*this)) == bWhenStacked ? EVisibility::Visible : EVisibility::Collapsed;
    };

    const auto Beside = [&](const TSharedRef<SWidget>& Panel)
    {
        return SNew(SBox).Tag(TEXT("CpTraitsBeside")).WidthOverride_Lambda([this]() { return CpReviewWidth(*this) >= 1440.0f ? 560.0f : 430.0f; })
            .Visibility_Lambda([StackedVisibility]() { return StackedVisibility(false); })[Panel];
    };
    ChildSlot
    [
        SNew(SVerticalBox)
        // The core's verdict comes first: it is what the player needs before anything else on this page.
        + SVerticalBox::Slot().AutoHeight()[BuildVerdict()]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1.0f)
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[FirstMorning]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
                [BuildSection(LOCTEXT("WhoHeading", "Who you are"), static_cast<int32>(PWUI::ECreationStep::Identity), Who)]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
                [BuildSection(LOCTEXT("ChosenSchoolHeading", "Your school"), static_cast<int32>(PWUI::ECreationStep::School), ChosenSchool)]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
                [
                    SNew(SHorizontalBox)
                    + SHorizontalBox::Slot().FillWidth(1.5f)
                    [BuildSection(LOCTEXT("HouseholdHeading", "Where you live"), static_cast<int32>(PWUI::ECreationStep::Household), Household)]
                    + SHorizontalBox::Slot().FillWidth(1.0f).Padding(18.0f, 0.0f, 0.0f, 0.0f)
                    [BuildSection(LOCTEXT("SchoolHeading", "Your stream"), static_cast<int32>(PWUI::ECreationStep::Stream), School)]
                ]
            ]
            + SHorizontalBox::Slot().AutoWidth().Padding(TAttribute<FMargin>::CreateLambda([StackedVisibility]()
                { return StackedVisibility(false) == EVisibility::Visible ? FMargin(18.0f, 0.0f, 0.0f, 0.0f) : FMargin(0.0f); }))
            [Beside(BuildTraitsPanel())]
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
        [
            SNew(SBox).Tag(TEXT("CpTraitsBelow")).Visibility_Lambda([StackedVisibility]() { return StackedVisibility(true); })[BuildTraitsPanel()]
        ]
    ];
}

TSharedRef<SWidget> SPWReviewPage::BuildVerdict()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();

    const TSharedRef<STextBlock> Ready = PWUI::MakePx(
        LOCTEXT("ReadyText", "Everything adds up. Choose Start Life when you are ready. Once your life begins these choices are locked."),
        20, PWUI::EFontWeight::SemiBold, Style.Good, true);
    Ready->SetVisibility(TAttribute<EVisibility>::CreateLambda(
        [this]() { return Model->Summary.bReadyToStart ? EVisibility::Visible : EVisibility::Collapsed; }));

    const TSharedRef<STextBlock> Blocked = PWUI::MakePx(
        TAttribute<FText>::CreateLambda([this]() { return Model->Summary.BlockingMessage; }), 20, PWUI::EFontWeight::SemiBold, Style.Danger, true);
    Blocked->SetVisibility(TAttribute<EVisibility>::CreateLambda(
        [this]() { return Model->Summary.bReadyToStart ? EVisibility::Collapsed : EVisibility::Visible; }));

    const TSharedRef<STextBlock> Warnings = PWUI::MakePx(
        TAttribute<FText>::CreateLambda([this]()
        {
            return FText::Join(FText::FromString(TEXT("\n\n")), Model->Summary.Warnings);
        }), 17, PWUI::EFontWeight::Regular, Style.TextSecondary, true);
    Warnings->SetVisibility(TAttribute<EVisibility>::CreateLambda(
        [this]() { return Model->Summary.Warnings.Num() > 0 ? EVisibility::Visible : EVisibility::Collapsed; }));

    return SNew(SPWPlate)
        .BorderImage(&Style.BrushInset)
        .Padding(FMargin(26.0f, 16.0f))
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Ready]
            + SVerticalBox::Slot().AutoHeight()[Blocked]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 0.0f)[Warnings]
        ];
}

TSharedRef<SWidget> SPWReviewPage::BuildSection(const FText& Heading, int32 StepToEdit, const TSharedRef<SWidget>& Body)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    return SNew(SPWPlate)
        .BorderImage(&Style.BrushCard)
        .Padding(FMargin(26.0f, 18.0f))
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [
                SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
                [
                    PWUI::MakePx(Heading, 18, PWUI::EFontWeight::SemiBold, Style.Accent)
                ]
                + SHorizontalBox::Slot().AutoWidth()
                [
                    PWUI::MakeFormButton(LOCTEXT("Change", "Change"), PWUI::EButtonKind::Secondary,
                                     FOnClicked::CreateLambda([this, StepToEdit]()
                                     {
                                         OnJumpToStep.ExecuteIfBound(StepToEdit);
                                         return FReply::Handled();
                                     }), true, 44.0f, 16.0f)
                ]
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 10.0f, 0.0f, 0.0f)
            [
                Body
            ]
        ];
}

TSharedRef<SWidget> SPWReviewPage::BuildTraitsPanel()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();

    const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
    for (int32 Index = 0; Index < Model->Traits.Num(); ++Index)
    {
        Rows->AddSlot().AutoHeight().Padding(0.0f, 3.0f)
        [
            SNew(SHorizontalBox)
            .Visibility_Lambda([this, Index]()
            {
                return Model->Traits.IsValidIndex(Index) && Model->Traits[Index].Rank > 0 ? EVisibility::Visible : EVisibility::Collapsed;
            })
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 14.0f, 0.0f)
            [
                PWUI::MakeIcon(Model->Traits[Index].Id, 24.0f, FSlateColor(Style.Accent))
            ]
            + SHorizontalBox::Slot().FillWidth(1.0f)
            [
                PWUI::MakePx(TAttribute<FText>::CreateLambda([this, Index]()
                {
                    return Model->Traits.IsValidIndex(Index) ? Model->Traits[Index].DisplayName : FText::GetEmpty();
                }), 18, PWUI::EFontWeight::Regular, Style.TextPrimary, true)
            ]
            + SHorizontalBox::Slot().AutoWidth().Padding(12.0f, 0.0f)
            [
                PWUI::MakePx(TAttribute<FText>::CreateLambda([this, Index]()
                {
                    return Model->Traits.IsValidIndex(Index)
                        ? FText::Format(LOCTEXT("RankFmt", "Rank {0}"), FText::AsNumber(Model->Traits[Index].Rank))
                        : FText::GetEmpty();
                }), 18, PWUI::EFontWeight::SemiBold, Style.Accent)
            ]
            + SHorizontalBox::Slot().AutoWidth()
            [
                SNew(SBox)
                .WidthOverride(90.0f)
                [
                    PWUI::MakePx(TAttribute<FText>::CreateLambda([this, Index]()
                    {
                        return Model->Traits.IsValidIndex(Index)
                            ? FText::Format(LOCTEXT("CostFmt", "{0} pts"), FText::AsNumber(Model->Traits[Index].Cost))
                            : FText::GetEmpty();
                    }), 18, PWUI::EFontWeight::Regular, Style.TextSecondary)
                ]
            ]
        ];
    }

    const TSharedRef<SWidget> Body =
        SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
            {
                return FText::Format(LOCTEXT("TotalFmt", "{0} / {1} points spent"), FText::AsNumber(Model->Summary.Spent),
                                     FText::AsNumber(Model->Summary.TotalBudget));
            }), 27, PWUI::EFontWeight::Heading, Style.TextPrimary, true)
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 12.0f, 0.0f, 0.0f)
        [
            Rows
        ];
    return BuildSection(LOCTEXT("TraitsHeading", "Your background"), static_cast<int32>(PWUI::ECreationStep::Traits), Body);
}

#undef LOCTEXT_NAMESPACE
