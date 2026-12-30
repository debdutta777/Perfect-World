#include "UI/SPWStatusWindow.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "PerfectWorldPresentationSettings.h"
#include "UI/PWStatusPaint.h"
#include "UI/PWStatusParts.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/SOverlay.h"

#define LOCTEXT_NAMESPACE "PWStatusOffer"

namespace
{
using namespace PWStatusParts;

FName StAllTag(const FString& Id) { return FName(*(FString(TEXT("all:")) + Id)); }

/** The leaf an overlay is written on: the same page as the window, without the binding. */
TSharedRef<SWidget> StLeaf(const TSharedRef<SWidget>& Content, const PerfectWorld::ClassFamily Family, const float Progress, const FMargin& Padding)
{
    return SNew(SOverlay)
        + SOverlay::Slot()[SNew(SPWStatusPage).Family(Family).Progress(Progress).Leaf(true).Lit(true)]
        + SOverlay::Slot().Padding(Padding)[Content];
}

/** How well a class fits, as knots and as words, so the knots are never needed alone. */
TSharedRef<SWidget> StFit(const PWStatus::FOfferCard& Card)
{
    const int32 Tied = Card.Band == PerfectWorld::ClassFitBand::NewGround ? 1 : Card.Band == PerfectWorld::ClassFitBand::WithinReach ? 2 : 3;
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SPWKnots).Total(3).Filled(Tied).Size(11.0f).Gap(7.0f)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(9.0f, 2.0f, 0.0f, 0.0f)[Words(Card.BandText, 15, Look().TextPrimary, PWUI::EFontWeight::Medium, false)];
}

FText StSkillNames(const PerfectWorld::AwakenedClassDef& Class)
{
    TArray<FText> Names;
    for (const PerfectWorld::ClassSkillDef& Skill : Class.Skills)
    {
        Names.Add(PWStatus::ToText(Skill.Name));
    }
    return FText::Join(LOCTEXT("Comma", ", "), Names);
}
} // namespace

// ---- The offer ----

TSharedRef<SWidget> SPWStatusWindow::BuildOfferCard(const PWStatus::FOfferCard& Card, const int32 Index, const int32 Count)
{
    const FString Id = Card.ClassId;
    const FName StopTag(*FString::Printf(TEXT("card:%d"), Index));
    const TAttribute<float> Drawn = TAttribute<float>::CreateLambda([this]() { return Sewing(); });
    const TAttribute<bool> Lit = TAttribute<bool>::CreateLambda([this, StopTag]() { return IsStopHere(StopTag); });
    const FText Help = FText::Format(LOCTEXT("CardHelp", "{0}: choose to read what comes with it. Nothing is decided yet."), Card.Name);
    TFunction<void()> Do = [this, Id]()
    {
        Considered = Id;
        bFromAllClasses = false;
        OpenOverlay(EOverlay::Confirm);
    };
    TSharedRef<SWidget> WishTag = SNew(SBox).HeightOverride(22.0f);
    if (Card.bWish)
    {
        WishTag = SNew(SBox).HeightOverride(22.0f)[Label(LOCTEXT("Wish", "What you hoped for"))];
    }
    if (Mode == EMode::Wide)
    {
        const bool bTall = Logical.Y > 900.0;
        const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[SNew(SPWClassMark).ClassId(Id).Size(bTall ? 196.0f : 104.0f).Reveal(Drawn)]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, bTall ? 14.0f : 4.0f, 0.0f, 0.0f)[WishTag]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(Card.Name, 30, Look().TextPrimary, PWUI::EFontWeight::SemiBold, false)]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(Card.Script.IsEmpty() ? Card.Say : Card.Script, 22, Look().Accent, PWUI::EFontWeight::Medium, false)]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(Card.Meaning, 18, Look().TextSecondary)]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, bTall ? 12.0f : 4.0f, 0.0f, 0.0f)[StFit(Card)]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, bTall ? 18.0f : 7.0f)[Rule()]
            + SVerticalBox::Slot().AutoHeight()[Body(Card.Why)];
        if (Card.Def != nullptr)
        {
            Lines->AddSlot().AutoHeight().Padding(0.0f, bTall ? 16.0f : 6.0f, 0.0f, 0.0f)[Label(LOCTEXT("CardSkills", "Four skills"))];
            Lines->AddSlot().AutoHeight()[Small(StSkillNames(*Card.Def))];
            if (bTall)
            {
                Lines->AddSlot().AutoHeight().Padding(0.0f, 12.0f, 0.0f, 0.0f)[Label(LOCTEXT("CardTool", "Tool"))];
                Lines->AddSlot().AutoHeight()[Small(PWStatus::ToText(Card.Def->ToolText))];
            }
        }
        const TSharedRef<SWidget> Content = SNew(SOverlay)
            + SOverlay::Slot()[SNew(SPWStatusPage).Family(Card.Def != nullptr ? Card.Def->Family : PerfectWorld::ClassFamily::Karigar).Progress(0.0f).Leaf(true).Lit(Lit)]
            + SOverlay::Slot().Padding(FMargin(28.0f, bTall ? 30.0f : 16.0f, 28.0f, 16.0f))[Lines];
        return MakeStop(StopTag, Index, 0, Content, MoveTemp(Do), ELook::Bare, Help, FMargin(4.0f));
    }
    // Narrow: the cards lie under one another; each keeps its mark, its fit and its reasons.
    const TSharedRef<SWidget> Names = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)[Words(Card.Name, 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold, false)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(10.0f, 0.0f, 0.0f, 1.0f)[Words(Card.Script, 18, Look().Accent, PWUI::EFontWeight::Regular, false)]
            + SHorizontalBox::Slot().FillWidth(1.0f)[SNullWidget::NullWidget]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(8.0f, 0.0f, 0.0f, 3.0f)
            [Card.bWish && Mode == EMode::Narrow ? StaticCastSharedRef<SWidget>(Label(LOCTEXT("Wish", "What you hoped for"))) : SNullWidget::NullWidget]]
        + SVerticalBox::Slot().AutoHeight()[Small(FText::Format(LOCTEXT("MeaningFamily", "{0} {1}."), Card.Meaning, Card.Family))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 1.0f)[StFit(Card)]
        + SVerticalBox::Slot().AutoHeight()[Words(Card.Why, 15, Look().TextPrimary)];
    const TSharedRef<SWidget> Content = SNew(SOverlay)
        + SOverlay::Slot()[SNew(SPWStatusPage).Family(Card.Def != nullptr ? Card.Def->Family : PerfectWorld::ClassFamily::Karigar).Progress(0.0f).Leaf(true).Lit(Lit)]
        + SOverlay::Slot().Padding(FMargin(16.0f, 10.0f, 18.0f, 8.0f))
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 14.0f, 0.0f)[SNew(SPWClassMark).ClassId(Id).Size(Mode == EMode::Narrow ? 82.0f : 60.0f).Reveal(Drawn)]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Names]];
    return MakeStop(StopTag, 0, Index, Content, MoveTemp(Do), ELook::Bare, Help, FMargin(3.0f));
}

TSharedRef<SWidget> SPWStatusWindow::BuildOffer()
{
    const TArray<PWStatus::FOfferCard>& Cards = Model.Cards();
    const bool bWide = Mode == EMode::Wide;
    const FText Said = LOCTEXT("OfferWords", "Everyone who is eighteen felt it this morning. These come nearest to the life you have lived. All 24 are open to you, and you may change later.");
    const auto See = [this]() { OpenOverlay(EOverlay::AllClasses); };
    const auto Later = [this]()
    {
        Model.DecideLater();
        Page = EPage::Status;
        Rebuild();
        Say(LOCTEXT("LaterSaid", "No class for now. The offer waits for you, on any day."));
    };
    const FText SeeWords = LOCTEXT("SeeAll", "See all 24 classes");
    const FText LaterWords = LOCTEXT("Later", "Decide later");
    const FText SeeHelp = LOCTEXT("SeeAllHelp", "Every class, whether or not it is on a card. Any of them can be yours.");
    const FText LaterHelp = LOCTEXT("LaterHelp", "You keep your gift and your levels. The offer does not run out.");
    if (bWide)
    {
        const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
        for (int32 Index = 0; Index < Cards.Num(); ++Index)
        {
            Row->AddSlot().FillWidth(1.0f).Padding(Index == 0 ? 0.0f : 10.0f, 0.0f, Index + 1 == Cards.Num() ? 0.0f : 10.0f, 0.0f)[BuildOfferCard(Cards[Index], Index, Cards.Num())];
        }
        return SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().Padding(4.0f, 0.0f, 0.0f, 12.0f)[Words(Said, 18, Look().TextSecondary)]
            + SVerticalBox::Slot().FillHeight(1.0f)[Row]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, 14.0f, 0.0f, 0.0f)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[MakeWordStop(TEXT("all"), 0, 1, SeeWords, See, ELook::Outline, SeeHelp)]
                + SHorizontalBox::Slot().AutoWidth()[MakeWordStop(TEXT("later"), Cards.Num() - 1, 1, LaterWords, Later, ELook::Outline, LaterHelp)]];
    }
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(2.0f, 0.0f, 0.0f, 6.0f)[Small(Said)];
    for (int32 Index = 0; Index < Cards.Num(); ++Index)
    {
        List->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)[BuildOfferCard(Cards[Index], Index, Cards.Num())];
    }
    List->AddSlot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
    [SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f).Padding(3.0f, 0.0f, 6.0f, 0.0f)[MakeWordStop(TEXT("all"), 0, Cards.Num(), SeeWords, See, ELook::Outline, SeeHelp)]
        + SHorizontalBox::Slot().FillWidth(1.0f).Padding(6.0f, 0.0f, 3.0f, 0.0f)[MakeWordStop(TEXT("later"), 1, Cards.Num(), LaterWords, Later, ELook::Outline, LaterHelp)]];
    return Scrolling(List);
}

TSharedRef<SWidget> SPWStatusWindow::BuildConfirm()
{
    const PWStatus::FOfferCard* Card = Model.AllClasses().FindByPredicate([this](const PWStatus::FOfferCard& Each) { return Each.ClassId == Considered; });
    if (Card == nullptr || Card->Def == nullptr)
    {
        return SNullWidget::NullWidget;
    }
    const bool bWide = Mode == EMode::Wide;
    const TSharedRef<SVerticalBox> Inside = SNew(SVerticalBox);
    for (const PerfectWorld::ClassSkillDef& Skill : Card->Def->Skills)
    {
        Inside->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bWide ? 7.0f : 4.0f)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Words(PWStatus::ToText(Skill.Name), 18, Look().TextPrimary, PWUI::EFontWeight::Medium)]
            + SVerticalBox::Slot().AutoHeight()[Small(PWStatus::ToText(Skill.Text))]];
    }
    const TSharedRef<SVerticalBox> About = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("Passive", "Always with you"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 8.0f)[Body(PWStatus::ToText(Card->Def->Passive.Text))]
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("CardTool", "Tool"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 8.0f)[Body(PWStatus::ToText(Card->Def->ToolText))]
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("Start", "Your start"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 8.0f)[Body(Card->HeadStart)]
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("Change", "And if it does not suit you"))]
        + SVerticalBox::Slot().AutoHeight()
        [Body(FText::Format(LOCTEXT("ChangeShort", "Change freely until level {0}. Later it takes two hours. No choice here closes a door."), FText::AsNumber(PerfectWorld::ClassTrialLevel)))];
    const FString Id = Considered;
    const TSharedRef<SWidget> Buttons = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().Padding(0.0f, 0.0f, 12.0f, 0.0f)
        [MakeWordStop(TEXT("take"), 0, 0, FText::Format(LOCTEXT("Take", "Take {0}"), Card->Name), [this, Id]()
        {
            const FText Refused = Model.TakeClass(Id);
            if (!Refused.IsEmpty())
            {
                Say(Refused);
                return;
            }
            Overlay = EOverlay::None;
            Page = EPage::Status;
            LastStop.Reset();
            Rebuild();
            Say(FText::Format(LOCTEXT("Taken", "You are {0} now. Nothing you were before is gone."), Model.ClassName()));
            Opening.JumpToStart();
            PWUI::PlayMotion(Opening, AsShared());
        }, ELook::Primary)]
        + SHorizontalBox::Slot().AutoWidth()[MakeWordStop(TEXT("look_on"), 1, 0, LOCTEXT("LookOn", "Look again"), [this]() { Back(); }, ELook::Outline)];
    const TSharedRef<SWidget> Head = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 20.0f, 0.0f)[SNew(SPWClassMark).ClassId(Id).Size(bWide ? 112.0f : 66.0f)]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)[Words(Card->Name, bWide ? 30 : 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold, false)]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(12.0f, 0.0f, 0.0f, 2.0f)[Words(Card->Script, bWide ? 22 : 18, Look().Accent, PWUI::EFontWeight::Medium, false)]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(12.0f, 0.0f, 0.0f, 3.0f)[Words(Card->Say, 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]]
            + SVerticalBox::Slot().AutoHeight()[Body(Card->Meaning)]
            + SVerticalBox::Slot().AutoHeight()[StFit(*Card)]];
    TSharedRef<SWidget> Middle = SNullWidget::NullWidget;
    if (bWide)
    {
        Middle = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.54f)[Inside]
            + SHorizontalBox::Slot().AutoWidth().Padding(20.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.46f)[About];
    }
    else
    {
        Middle = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[About] + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f)[Rule()] + SVerticalBox::Slot().AutoHeight()[Inside];
    }
    return SNew(SBox).WidthOverride(bWide ? 900.0f : static_cast<float>(Logical.X) - 40.0f).MaxDesiredHeight(static_cast<float>(Logical.Y) - (bWide ? 120.0f : 36.0f))
        [StLeaf(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Head]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, bWide ? 14.0f : 6.0f)[Rule()]
            + SVerticalBox::Slot().FillHeight(1.0f)[Scrolling(Middle)]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, bWide ? 14.0f : 6.0f, 0.0f, 0.0f)[Buttons],
            Card->Def->Family, 0.0f, bWide ? FMargin(34.0f, 28.0f) : FMargin(20.0f, 14.0f))];
}

TSharedRef<SWidget> SPWStatusWindow::BuildAllClasses()
{
    const bool bWide = Mode == EMode::Wide;
    const int32 Columns = bWide ? 4 : Mode == EMode::Narrow ? 2 : 1;
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
    int32 GridRow = 0;
    for (const PerfectWorld::ClassFamily Family : {PerfectWorld::ClassFamily::Karigar, PerfectWorld::ClassFamily::Rakshi, PerfectWorld::ClassFamily::Arogya,
                                                    PerfectWorld::ClassFamily::Pathik, PerfectWorld::ClassFamily::Vidya, PerfectWorld::ClassFamily::Sabha})
    {
        List->AddSlot().AutoHeight().Padding(4.0f, GridRow == 0 ? 0.0f : 10.0f, 0.0f, 4.0f)
        [Label(FText::Format(LOCTEXT("FamilyLine", "{0}, {1}"), PWStatus::FamilyName(Family), PWStatus::FamilyPurpose(Family)))];
        TSharedPtr<SHorizontalBox> Line;
        int32 Column = 0;
        for (const PWStatus::FOfferCard& Card : Model.AllClasses())
        {
            if (Card.Def == nullptr || Card.Def->Family != Family)
            {
                continue;
            }
            if (Column == 0)
            {
                Line = SNew(SHorizontalBox);
                List->AddSlot().AutoHeight()[Line.ToSharedRef()];
            }
            const FString Id = Card.ClassId;
            const TSharedRef<SWidget> Entry = SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 10.0f, 0.0f)[SNew(SPWClassMark).ClassId(Id).Size(bWide ? 52.0f : 42.0f).Ring(false)]
                + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
                [SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight()[Words(Card.Name, 18, Look().TextPrimary, PWUI::EFontWeight::Medium)]
                    + SVerticalBox::Slot().AutoHeight()[Small(Card.Meaning)]];
            Line->AddSlot().FillWidth(1.0f).Padding(2.0f)
            [MakeStop(StAllTag(Id), Column, GridRow, Entry, [this, Id]()
            {
                Considered = Id;
                bFromAllClasses = true;
                Overlay = EOverlay::Confirm;
                Rebuild();
            }, ELook::Row, FText::Format(LOCTEXT("AllHelp", "{0}: {1}."), Card.Name, Card.BandText), FMargin(8.0f, 4.0f))];
            if (++Column == Columns)
            {
                Column = 0;
                ++GridRow;
            }
        }
        if (Column != 0)
        {
            while (Column++ < Columns)
            {
                Line->AddSlot().FillWidth(1.0f)[SNullWidget::NullWidget];
            }
            ++GridRow;
        }
    }
    return SNew(SBox).WidthOverride(bWide ? 1180.0f : static_cast<float>(Logical.X) - 40.0f).MaxDesiredHeight(static_cast<float>(Logical.Y) - (bWide ? 90.0f : 36.0f))
        [StLeaf(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().Padding(4.0f, 0.0f, 0.0f, 8.0f)[Heading(LOCTEXT("AllHead", "All 24 classes, and all are open to you"))]
            + SVerticalBox::Slot().FillHeight(1.0f)[Scrolling(List)],
            PerfectWorld::ClassFamily::Karigar, 0.0f, bWide ? FMargin(34.0f, 26.0f) : FMargin(18.0f, 14.0f))];
}

// ---- A new level ----

TSharedRef<SWidget> SPWStatusWindow::BuildLevelUp()
{
    const PerfectWorld::ClassFamily Family = Model.Def() != nullptr ? Model.Def()->Family : PerfectWorld::ClassFamily::Karigar;
    TArray<FText> Gains;
    for (int32 Index = 0; Index < 6; ++Index)
    {
        if (LevelUp.Gains[Index] > 0)
        {
            Gains.Add(FText::Format(LOCTEXT("Gain", "{0} +{1}"), PWStatus::DimensionName(static_cast<PerfectWorld::PowerDimension>(Index)), FText::AsNumber(LevelUp.Gains[Index])));
        }
    }
    const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
        [SNew(SPWKnots).Total(1).Filled_Lambda([this]() { return PWUI::MotionLerp(TyingThread.GetLerp()) > 0.55f ? 1 : 0; }).Size(28.0f).Thread(false)]
        + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, 8.0f, 0.0f, 0.0f)
        [Words(FText::Format(LOCTEXT("LevelUpHead", "Level {0}"), FText::AsNumber(LevelUp.Level)), 48, Look().TextPrimary, PWUI::EFontWeight::Medium, false)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 8.0f)
        [SNew(SPWStatusThread).Family(Family).Value_Lambda([this]() { return PWUI::MotionLerp(TyingThread.GetLerp()); })]
        + SVerticalBox::Slot().AutoHeight()
        [Body(FText::Format(LOCTEXT("LevelWhy", "Floor {0} is behind you, and the thread has come all the way round."), FText::AsNumber(LevelUp.Floor)))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 10.0f, 0.0f, 0.0f)[Label(LOCTEXT("ClassBrings", "The class brings"))]
        + SVerticalBox::Slot().AutoHeight()[Body(FText::Join(LOCTEXT("GainGap", ",  "), Gains))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 10.0f, 0.0f, 0.0f)[Label(LOCTEXT("YoursNow", "Yours to place"))]
        + SVerticalBox::Slot().AutoHeight()
        [Body(FText::Format(LOCTEXT("PointsNow", "{0} for the six dimensions, {1} for skills"), FText::AsNumber(LevelUp.PointsToPlace), FText::AsNumber(LevelUp.SkillPoints)))];
    if (LevelUp.bRoadOpened)
    {
        Lines->AddSlot().AutoHeight().Padding(0.0f, 10.0f, 0.0f, 0.0f)[Body(LOCTEXT("RoadNow", "A new road has opened on the Class page."))];
    }
    Lines->AddSlot().AutoHeight().Padding(0.0f, 18.0f, 0.0f, 0.0f)
    [MakeWordStop(TEXT("place_now"), 0, 0, LOCTEXT("PlaceNow", "Place points now"), [this]()
    {
        Overlay = EOverlay::None;
        Page = EPage::Status;
        Rebuild(TEXT("dim:0"));
    }, ELook::Primary)];
    Lines->AddSlot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 0.0f)
    [MakeWordStop(TEXT("place_later"), 0, 1, LOCTEXT("PlaceLater", "Later. Nothing is lost."), [this]() { CloseOverlay(); }, ELook::Outline)];
    return SNew(SBox).WidthOverride(FMath::Min(480.0f, static_cast<float>(Logical.X) - 40.0f)).MaxDesiredHeight(static_cast<float>(Logical.Y) - 24.0f)
        [SNew(SOverlay)
            + SOverlay::Slot()
            [SNew(SPWStatusPage).Family(Family).Leaf(true).Lit(true).Progress_Lambda([this]() { return PWUI::MotionLerp(TyingThread.GetLerp()); })]
            + SOverlay::Slot().Padding(FMargin(32.0f, Mode == EMode::Wide ? 30.0f : 18.0f))[Scrolling(Lines)]];
}

// ---- The test's own menu ----

TSharedRef<SWidget> SPWStatusWindow::BuildOptions()
{
    const bool bNarrow = Mode != EMode::Wide;
    const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Heading(LOCTEXT("OptionsHead", "Test options"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 10.0f)[Small(LOCTEXT("OptionsSub", "For looking at the windows. None of this belongs to a life."))]
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("Moments", "Which day"))];
    const FText Moments[] = {LOCTEXT("MomentMorning", "The first morning"), LOCTEXT("MomentQuiet", "The first morning, little known"), LOCTEXT("MomentAutumn", "The autumn after"),
                             LOCTEXT("MomentFall", "The day after a fall")};
    int32 Row = 0;
    for (int32 Index = 0; Index < PWStatus::MomentCount; ++Index)
    {
        const PWStatus::EMoment Each = static_cast<PWStatus::EMoment>(Index);
        Lines->AddSlot().AutoHeight().Padding(0.0f, 2.0f)
        [MakeStop(FName(*FString::Printf(TEXT("moment:%d"), Index)), 0, Row++, Body(Moments[Index]), [this, Each]() { SetMoment(Each); }, ELook::Outline, FText::GetEmpty(), FMargin(14.0f, 5.0f, 14.0f, 3.0f),
                  Model.GetMoment() == Each)];
    }
    Lines->AddSlot().AutoHeight().Padding(0.0f, 10.0f, 0.0f, 0.0f)[Label(LOCTEXT("TextSize", "Text size"))];
    const TSharedRef<SHorizontalBox> Sizes = SNew(SHorizontalBox);
    int32 Column = 0;
    for (const int32 Percent : {100, 125, 150})
    {
        Sizes->AddSlot().FillWidth(1.0f).Padding(Column == 0 ? 0.0f : 6.0f, 2.0f, 0.0f, 2.0f)
        [MakeStop(FName(*FString::Printf(TEXT("text:%d"), Percent)), Column, Row, Body(FText::Format(LOCTEXT("PercentSize", "{0}%"), FText::AsNumber(Percent))),
                  [this, Percent]() { SetTextScale(static_cast<float>(Percent) / 100.0f); }, ELook::Outline, FText::GetEmpty(), FMargin(14.0f, 5.0f, 14.0f, 3.0f),
                  FMath::RoundToInt(TextScale * 100.0f) == Percent)];
        ++Column;
    }
    ++Row;
    Lines->AddSlot().AutoHeight()[Sizes];
    const bool bReduced = PWUI::IsReducedMotion();
    Lines->AddSlot().AutoHeight().Padding(0.0f, 10.0f, 0.0f, 2.0f)
    [MakeStop(TEXT("motion"), 0, Row++, Body(bReduced ? LOCTEXT("MotionReduced", "Reduced motion: on") : LOCTEXT("MotionFull", "Reduced motion: off")), [this]()
    {
        UPerfectWorldPresentationSettings::Get().SetReducedMotion(!UPerfectWorldPresentationSettings::Get().IsReducedMotion());
        Rebuild(TEXT("motion"));
    }, ELook::Outline, LOCTEXT("MotionHelp", "This is the game's own setting, the same as in Settings."), FMargin(14.0f, 5.0f, 14.0f, 3.0f), bReduced)];
    Lines->AddSlot().AutoHeight().Padding(0.0f, 2.0f)
    [MakeStop(TEXT("next_floor"), 0, Row++, Body(LOCTEXT("NextFloor", "Clear the next floor")), [this]() { ShowLevelUp(); }, ELook::Outline,
              LOCTEXT("NextFloorHelp", "Uses the game's own rules on the sample person; a new level shows its notice."), FMargin(14.0f, 5.0f, 14.0f, 3.0f))];
    return SNew(SBox).WidthOverride(FMath::Min(520.0f, static_cast<float>(Logical.X) - 40.0f)).MaxDesiredHeight(static_cast<float>(Logical.Y) - 24.0f)
        [StLeaf(Scrolling(Lines), PerfectWorld::ClassFamily::Karigar, 0.0f, bNarrow ? FMargin(20.0f, 14.0f) : FMargin(30.0f, 26.0f))];
}

#undef LOCTEXT_NAMESPACE
