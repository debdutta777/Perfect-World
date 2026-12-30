#include "UI/SPWStatusWindow.h"

#include "UI/PWStatusPaint.h"
#include "UI/PWStatusParts.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/SOverlay.h"

#define LOCTEXT_NAMESPACE "PWStatusPages"

namespace
{
using namespace PWStatusParts;

FText StNumber(const int64 Value) { return FText::AsNumber(Value); }

/** "1.2 s" from the rules' ticks. */
FText StSeconds(const int32 Ticks)
{
    FNumberFormattingOptions Options;
    Options.MinimumFractionalDigits = 0;
    Options.MaximumFractionalDigits = 2;
    return FText::Format(LOCTEXT("Seconds", "{0} s"), FText::AsNumber(static_cast<double>(Ticks) / static_cast<double>(PerfectWorld::ClassTicksPerSecond), &Options));
}

FText StPercent(const int32 Thousandths)
{
    FNumberFormattingOptions Options;
    Options.MinimumFractionalDigits = 0;
    Options.MaximumFractionalDigits = 1;
    return FText::Format(LOCTEXT("Percent", "{0}%"), FText::AsNumber(static_cast<double>(Thousandths) / 10.0, &Options));
}

TSharedRef<SWidget> StFact(const FText& Name, const FText& Value)
{
    return SNew(SBox).MinDesiredWidth(112.0f).Padding(FMargin(0.0f, 0.0f, 22.0f, 8.0f))
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Words(Name, 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]
            + SVerticalBox::Slot().AutoHeight()[Words(Value, 18, Look().TextPrimary, PWUI::EFontWeight::Medium, false)]];
}

/** A full bar of today, said in a word as well. */
TSharedRef<SWidget> StMeter(const FText& Name, const FText& Value, const PerfectWorld::ClassFamily Family)
{
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(82.0f)[Words(Name, 18, Look().TextPrimary, PWUI::EFontWeight::Regular, false)]]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[SNew(SPWStatusThread).Family(Family).Value(1.0f)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(12.0f, 0.0f, 0.0f, 0.0f)[Words(Value, 15, Look().TextSecondary, PWUI::EFontWeight::Medium, false)];
}

TSharedRef<SWidget> StKeyRound(const FText& Key, const bool bDim)
{
    return SNew(SBox).WidthOverride(28.0f).HeightOverride(28.0f)
        [SNew(SOverlay)
            + SOverlay::Slot()[SNew(SPWKnots).Total(1).Filled(0).Size(26.0f).Thread(false)]
            + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0.0f, 2.0f, 0.0f, 0.0f)
            [Words(Key, 15, bDim ? Look().TextSecondary : Look().TextPrimary, PWUI::EFontWeight::SemiBold, false)]];
}

} // namespace

// ---- Status ----

TSharedRef<SWidget> SPWStatusWindow::Person(const bool bLarge)
{
    const FString Mark = Model.HasClass() ? FString(UTF8_TO_TCHAR(Model.GetState().ActiveId.c_str())) : FString(TEXT("open"));
    const TAttribute<float> Drawn = TAttribute<float>::CreateLambda([this]() { return Sewing(); });
    const PerfectWorld::AwakenedClassDef* Class = Model.Def();
    const FText Family = Class != nullptr ? FText::Format(LOCTEXT("FamilyLine", "{0}, {1}"), PWStatus::FamilyName(Class->Family), PWStatus::FamilyPurpose(Class->Family))
                                          : LOCTEXT("OpenLine", "No class yet, and no hurry.");
    const TSharedRef<SHorizontalBox> ClassLine = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)[Words(Model.ClassName(), 22, Look().Accent, PWUI::EFontWeight::SemiBold, false)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(12.0f, 0.0f, 0.0f, 1.0f)[Words(Model.ClassScript(), 18, Look().TextSecondary, PWUI::EFontWeight::Regular, false)];
    if (bLarge)
    {
        return SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0.0f, 2.0f, 0.0f, 12.0f)[SNew(SPWClassMark).ClassId(Mark).Size(Logical.Y > 900.0 ? 168.0f : 104.0f).Reveal(Drawn)]
            + SVerticalBox::Slot().AutoHeight()[Words(Model.PersonName(), 30, Look().TextPrimary, PWUI::EFontWeight::SemiBold)]
            + SVerticalBox::Slot().AutoHeight()[ClassLine]
            + SVerticalBox::Slot().AutoHeight()[Small(Family)]
            + SVerticalBox::Slot().AutoHeight()[Small(Model.AgeAndDate())];
    }
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 14.0f, 0.0f)[SNew(SPWClassMark).ClassId(Mark).Size(78.0f).Reveal(Drawn)]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Words(Model.PersonName(), 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold)]
            + SVerticalBox::Slot().AutoHeight()[ClassLine]
            + SVerticalBox::Slot().AutoHeight()[Small(Family)]];
}

TSharedRef<SWidget> SPWStatusWindow::LevelBlock()
{
    const PerfectWorld::ClassFamily Family = Model.Def() != nullptr ? Model.Def()->Family : PerfectWorld::ClassFamily::Karigar;
    const TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(0.0f, 0.0f, 10.0f, 9.0f)[Words(LOCTEXT("Level", "Level"), 18, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)[Words(StNumber(Model.Level()), Mode == EMode::Wide ? 48 : 30, Look().TextPrimary, PWUI::EFontWeight::Medium, false)];
    if (Model.HighestLevel() > Model.Level())
    {
        Line->AddSlot().AutoWidth().VAlign(VAlign_Bottom).Padding(14.0f, 0.0f, 0.0f, 9.0f)
        [Words(FText::Format(LOCTEXT("Best", "{0} at your best"), StNumber(Model.HighestLevel())), 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)];
    }
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Line]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 2.0f)
        [SNew(SPWStatusThread).Family(Family).Value_Lambda([this]() { return Model.XpFraction() * Sewing(); })]
        + SVerticalBox::Slot().AutoHeight()
        [Small(FText::Format(LOCTEXT("XpLine", "{0} of {1} to level {2}. The same thread runs round the page."), StNumber(Model.Xp()), StNumber(Model.XpNeeded()), StNumber(Model.Level() + 1)))];
}

TSharedRef<SWidget> SPWStatusWindow::GradeBlock(const float Size)
{
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SPWGradeLabel).Letter(Model.GradeLetter()).Grade(Model.GradeIndex()).Size(Size)]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center).Padding(16.0f, 0.0f, 0.0f, 0.0f)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Words(Model.GradeLine(), 18, Look().TextPrimary, PWUI::EFontWeight::Medium)]
            + SVerticalBox::Slot().AutoHeight()[Small(Model.RatingLine())]];
}

TSharedRef<SWidget> SPWStatusWindow::DimensionShape(const float Size)
{
    TArray<SPWStatusShape::FPoint> Points;
    for (const PWStatus::FDimensionRow& Row : Model.Dimensions())
    {
        Points.Add({Row.Name, static_cast<float>(Row.Practised), static_cast<float>(Row.Total)});
    }
    return SNew(SPWStatusShape).Points(Points).Size(Size).Reveal_Lambda([this]() { return Sewing(); })
        .Marked_Lambda([this]()
        {
            const FString Name = CurrentStop.ToString();
            return Name.StartsWith(TEXT("dim:")) ? FCString::Atoi(*Name.RightChop(4)) : -1;
        });
}

TSharedRef<SWidget> SPWStatusWindow::DimensionList(const int32 Column)
{
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
    const bool bPoints = Model.PointsToPlace() > 0;
    for (const PWStatus::FDimensionRow& Row : Model.Dimensions())
    {
        const int32 Index = static_cast<int32>(Row.Dimension);
        const PerfectWorld::PowerDimension Dimension = Row.Dimension;
        const TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Words(Row.Name, 18, Look().TextPrimary, PWUI::EFontWeight::Regular, false)];
        if (Row.Asleep > 0)
        {
            Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 12.0f, 0.0f)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SPWKnots).Total(1).Filled(0).Size(10.0f).Thread(false)]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(5.0f, 0.0f, 0.0f, 0.0f)
                [Words(FText::Format(LOCTEXT("Asleep", "{0} sleeping"), StNumber(Row.Asleep)), 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]];
        }
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center)
        [SNew(SBox).MinDesiredWidth(96.0f).HAlign(HAlign_Right)
            [Words(FText::Format(LOCTEXT("Sum", "{0} + {1}"), StNumber(Row.Practised), StNumber(Row.FromClass)), 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]];
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center)
        [SNew(SBox).MinDesiredWidth(62.0f).HAlign(HAlign_Right)[Words(StNumber(Row.Total), 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold, false)]];
        if (bPoints)
        {
            Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(14.0f, 0.0f, 0.0f, 0.0f)
            [Words(LOCTEXT("Plus", "+1"), 18, Look().Accent, PWUI::EFontWeight::Medium, false)];
        }
        const FText Help = bPoints ? FText::Format(LOCTEXT("DimPlace", "{0} Choose to place one point here."), Row.Meaning) : Row.Meaning;
        List->AddSlot().AutoHeight().Padding(0.0f, 1.0f)
        [MakeStop(FName(*FString::Printf(TEXT("dim:%d"), Index)), Column, Index, Line, [this, Dimension]()
        {
            const FName Here = CurrentStop;
            const FText Refused = Model.PlacePoint(Dimension);
            Rebuild(Here);
            Say(Refused.IsEmpty() ? FText::Format(LOCTEXT("Placed", "One point placed in {0}. {1} left."), PWStatus::DimensionName(Dimension), StNumber(Model.PointsToPlace())) : Refused);
        }, ELook::Row, Help, FMargin(12.0f, 3.0f, 12.0f, 1.0f))];
    }
    return List;
}

TSharedRef<SWidget> SPWStatusWindow::TodayBlock()
{
    const PerfectWorld::ClassFamily Family = Model.Def() != nullptr ? Model.Def()->Family : PerfectWorld::ClassFamily::Karigar;
    const FText Full = LOCTEXT("Full", "full");
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)[Heading(LOCTEXT("Today", "Today"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f)[StMeter(LOCTEXT("Resolve", "Resolve"), Full, Family)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f)[StMeter(LOCTEXT("Stamina", "Stamina"), Full, Family)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f)[StMeter(LOCTEXT("Charge", "Charge"), Full, Family)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
        [Small(Model.IsTowerOpen() ? LOCTEXT("Rested", "Rested. No injury.") : LOCTEXT("RestedAfter", "Sore, and in one piece. No injury."))];
}

TSharedRef<SWidget> SPWStatusWindow::TowerBlock()
{
    const TSharedRef<SVerticalBox> Block = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)[Heading(LOCTEXT("Tower", "The Tower"))];
    for (const FText& Line : Model.TowerLines())
    {
        Block->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 3.0f)[Body(Line)];
    }
    for (const PWStatus::FGearRow& Gear : Model.Gear())
    {
        if (!Gear.Hangs.IsEmpty())
        {
            Block->AddSlot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
            [Small(FText::Format(LOCTEXT("HangsLine", "{0}: {1}"), Gear.Name, Gear.Hangs))];
        }
    }
    return Block;
}

TSharedRef<SWidget> SPWStatusWindow::GiftBlock()
{
    const TSharedRef<SVerticalBox> Block = SNew(SVerticalBox);
    if (!Model.FirstAct().IsEmpty())
    {
        Block->AddSlot().AutoHeight()[Label(LOCTEXT("FirstAct", "The first thing you did with it"))];
        Block->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 12.0f)[Body(Model.FirstAct())];
    }
    Block->AddSlot().AutoHeight()[Label(LOCTEXT("Gift", "First Gift"))];
    Block->AddSlot().AutoHeight()[Words(Model.GiftName(), 18, Look().TextPrimary, PWUI::EFontWeight::Medium)];
    Block->AddSlot().AutoHeight()[Small(Model.GiftWords())];
    return Block;
}

TSharedRef<SWidget> SPWStatusWindow::BuildStatus()
{
    const int64 Waiting = Model.PointsToPlace();
    const auto Points = [this, Waiting](const int32 Column) -> TSharedRef<SWidget>
    {
        if (!Model.HasClass())
        {
            return MakeWordStop(TEXT("offer_again"), Column, 0, LOCTEXT("OfferAgain", "Look at the classes"), [this]()
            {
                Model.LookAtOfferAgain();
                Rebuild();
            }, ELook::Primary, LOCTEXT("OfferAgainHelp", "The same offer as before. It does not run out."));
        }
        if (Waiting <= 0)
        {
            return SNullWidget::NullWidget;
        }
        return SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 9.0f, 0.0f)[SNew(SPWKnots).Total(1).Filled(1).Size(14.0f).Thread(false)]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
            [Words(FText::Format(LOCTEXT("PointsWait", "{0} {0}|plural(one=point,other=points) to place. Pick a dimension."), StNumber(Waiting)), 18, Look().Accent, PWUI::EFontWeight::Medium)];
    };
    const TSharedRef<SWidget> Legend = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Bottom)[Heading(LOCTEXT("Six", "Six dimensions"))]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom).Padding(8.0f, 0.0f, 12.0f, 3.0f)
        [Words(LOCTEXT("SixLegend", "practice + class"), 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)];
    if (Mode == EMode::Wide)
    {
        const bool bTall = Logical.Y > 900.0;
        const float Shape = bTall ? 400.0f : 226.0f;
        return SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.29f)
            [Scrolling(SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Person(true)]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, bTall ? 22.0f : 8.0f)[LevelBlock()]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bTall ? 20.0f : 10.0f)[Rule()]
                + SVerticalBox::Slot().AutoHeight()[GiftBlock()])]
            + SHorizontalBox::Slot().AutoWidth().Padding(22.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.42f)
            [Scrolling(SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Legend]
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, bTall ? 14.0f : 2.0f)[DimensionShape(Shape)]
                + SVerticalBox::Slot().AutoHeight()[DimensionList(0)])]
            + SHorizontalBox::Slot().AutoWidth().Padding(22.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.29f)
            [Scrolling(SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, bTall ? 22.0f : 12.0f)[GradeBlock(bTall ? 96.0f : 72.0f)]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bTall ? 20.0f : 10.0f)[Points(1)]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bTall ? 20.0f : 10.0f)[Rule()]
                + SVerticalBox::Slot().AutoHeight()[TodayBlock()]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, bTall ? 20.0f : 10.0f)[Rule()]
                + SVerticalBox::Slot().AutoHeight()[TowerBlock()])];
    }
    const bool bSmall = Mode == EMode::Small;
    const TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
    if (bSmall)
    {
        Column->AddSlot().AutoHeight()[Person(false)];
        Column->AddSlot().AutoHeight().Padding(0.0f, 6.0f)[GradeBlock(56.0f)];
        Column->AddSlot().AutoHeight()[LevelBlock()];
        Column->AddSlot().AutoHeight().Padding(0.0f, 8.0f)[Points(0)];
        Column->AddSlot().AutoHeight()[Legend];
        Column->AddSlot().AutoHeight()[DimensionList(0)];
        Column->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, 8.0f)[DimensionShape(230.0f)];
    }
    else
    {
        Column->AddSlot().AutoHeight()
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.54f)[Person(false)]
            + SHorizontalBox::Slot().FillWidth(0.46f).VAlign(VAlign_Center)[GradeBlock(66.0f)]];
        Column->AddSlot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 4.0f)[LevelBlock()];
        Column->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)[Points(0)];
        Column->AddSlot().AutoHeight()
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.54f)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Legend]
                + SVerticalBox::Slot().AutoHeight()[DimensionList(0)]]
            + SHorizontalBox::Slot().FillWidth(0.46f).VAlign(VAlign_Center).HAlign(HAlign_Center)[DimensionShape(236.0f)]];
    }
    Column->AddSlot().AutoHeight().Padding(0.0f, 12.0f)[Rule()];
    if (bSmall)
    {
        Column->AddSlot().AutoHeight()[TodayBlock()];
        Column->AddSlot().AutoHeight().Padding(0.0f, 12.0f)[TowerBlock()];
    }
    else
    {
        Column->AddSlot().AutoHeight()
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.5f).Padding(0.0f, 0.0f, 20.0f, 0.0f)[TodayBlock()]
            + SHorizontalBox::Slot().FillWidth(0.5f)[TowerBlock()]];
        Column->AddSlot().AutoHeight().Padding(0.0f, 12.0f)[Rule()];
    }
    Column->AddSlot().AutoHeight()[GiftBlock()];
    return Scrolling(Column);
}

// ---- Class ----

TSharedRef<SWidget> SPWStatusWindow::NoClassYet()
{
    return SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SNew(SBox).MaxDesiredWidth(560.0f)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[SNew(SPWClassMark).ClassId(TEXT("open")).Size(Mode == EMode::Wide ? 160.0f : 84.0f)]
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, 8.0f, 0.0f, 0.0f)[Heading(LOCTEXT("OpenHead", "Class open"))]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 12.0f)
                [Body(LOCTEXT("OpenBody", "You keep your gift, your levels and your own two hands. Choose on any day you like; the offer waits."))]
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                [MakeWordStop(TEXT("offer_again"), 0, 0, LOCTEXT("OfferAgain", "Look at the classes"), [this]()
                {
                    Model.LookAtOfferAgain();
                    Rebuild();
                }, ELook::Primary, LOCTEXT("OfferAgainHelp", "The same offer as before. It does not run out."))]]];
}

TSharedRef<SWidget> SPWStatusWindow::ClassWords()
{
    const PerfectWorld::AwakenedClassDef* Class = Model.Def();
    const bool bWide = Mode == EMode::Wide;
    const TSharedRef<SWidget> Names = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Words(Model.ClassName(), 30, Look().TextPrimary, PWUI::EFontWeight::SemiBold)]
        + SVerticalBox::Slot().AutoHeight()[Words(Model.ClassScript(), 22, Look().Accent, PWUI::EFontWeight::Medium)]
        + SVerticalBox::Slot().AutoHeight()[Body(PWStatus::ToText(Class->Meaning))]
        + SVerticalBox::Slot().AutoHeight()[Small(FText::Format(LOCTEXT("FamilyLine", "{0}, {1}"), PWStatus::FamilyName(Class->Family), PWStatus::FamilyPurpose(Class->Family)))];
    const auto Part = [](const FText& Name, const FText& First, const FText& Second) -> TSharedRef<SWidget>
    {
        const TSharedRef<SVerticalBox> Block = SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[Label(Name)]
            + SVerticalBox::Slot().AutoHeight()[Body(First)];
        if (!Second.IsEmpty())
        {
            Block->AddSlot().AutoHeight()[Small(Second)];
        }
        return Block;
    };
    const float Gap = bWide && Logical.Y > 900.0 ? 18.0f : 10.0f;
    const TSharedRef<SWidget> Mark = SNew(SPWClassMark).ClassId(UTF8_TO_TCHAR(Class->Id.c_str())).Size(bWide ? (Logical.Y > 900.0 ? 200.0f : 128.0f) : 92.0f)
        .Reveal_Lambda([this]() { return Sewing(); });
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Gap)
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, bWide ? 26.0f : 14.0f, 0.0f)[Mark]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Names]]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Gap)[Rule()]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Gap)
        [Part(LOCTEXT("PassiveHead", "Always with you"), PWStatus::ToText(Class->Passive.Name), PWStatus::ToText(Class->Passive.Text))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Gap)[Part(LOCTEXT("ToolHead", "Your tool"), PWStatus::ToText(Class->ToolText), FText::GetEmpty())]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Gap)[Part(LOCTEXT("WorksHead", "Its work in the world"), PWStatus::ToText(Class->WorksText), FText::GetEmpty())]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Gap)
        [Part(LOCTEXT("ChangeHead", "If it does not suit you"),
              FText::Format(LOCTEXT("ChangeBody", "Change freely until level {0}, or until {1} days after the Tower first opened to you. Later it takes two hours, once in {2} days. Your level always stays yours."),
                            StNumber(PerfectWorld::ClassTrialLevel), StNumber(PerfectWorld::ClassTrialDaysAfterTower), StNumber(PerfectWorld::ClassTurnWaitDays)), FText::GetEmpty())];
}

TSharedRef<SWidget> SPWStatusWindow::RoadList()
{
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 2.0f)[Heading(LOCTEXT("Roads", "Your roads"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 10.0f)[Small(LOCTEXT("RoadsSub", "Each one divides once. What you do not take is not lost: the fourth and fifth roads bring it back."))];
    for (const PWStatus::FRoadRow& Row : Model.Roads())
    {
        bool bTaken = false;
        for (const PWStatus::FRoadRow::FChoice& Choice : Row.Choices)
        {
            bTaken |= Choice.bTaken;
        }
        const FText State = bTaken ? LOCTEXT("RoadTaken", "taken") : Row.bOpen ? LOCTEXT("RoadOpen", "open: choose one") : LOCTEXT("RoadLater", "not open yet");
        const TSharedRef<SHorizontalBox> Head = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 10.0f, 0.0f)[SNew(SPWKnots).Total(1).Filled(bTaken || (Row.Choices.IsEmpty() && Row.bOpen) ? 1 : 0).Size(18.0f).Thread(false)]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Words(Row.When, 18, Look().TextPrimary, PWUI::EFontWeight::Medium)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Words(State, 15, Row.bOpen && !bTaken ? Look().Accent : Look().TextSecondary, PWUI::EFontWeight::Regular, false)];
        List->AddSlot().AutoHeight()[Head];
        if (Row.Choices.IsEmpty())
        {
            List->AddSlot().AutoHeight().Padding(28.0f, 0.0f, 0.0f, 10.0f)
            [Small(Row.Road == 4 ? LOCTEXT("RoadFour", "The other choice of the second road, as well.") : LOCTEXT("RoadFive", "The other choice of the third road, as well."))];
            continue;
        }
        const TSharedRef<SWrapBox> Pair = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(10.0, 6.0));
        const TSharedRef<SHorizontalBox> Side = SNew(SHorizontalBox);
        const TSharedRef<SVerticalBox> Stack = SNew(SVerticalBox);
        for (int32 Index = 0; Index < Row.Choices.Num(); ++Index)
        {
            const PWStatus::FRoadRow::FChoice& Choice = Row.Choices[Index];
            const FString Id = Choice.Id;
            const FText Name = Choice.Name;
            const int32 Road = Row.Road;
            const TSharedRef<SHorizontalBox> NameLine = SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1.0f)[Words(Choice.Name, 18, Row.bOpen ? Look().TextPrimary : Look().TextSecondary, PWUI::EFontWeight::Medium)];
            if (Choice.bTaken)
            {
                NameLine->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(8.0f, 0.0f, 0.0f, 0.0f)[Words(LOCTEXT("Yours", "yours"), 15, Look().Accent, PWUI::EFontWeight::Medium, false)];
            }
            const TSharedRef<SWidget> Card = SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[NameLine]
                + SVerticalBox::Slot().AutoHeight()[Small(Choice.Words)];
            const FText Help = Row.bOpen ? (Choice.bTaken ? LOCTEXT("ChoiceTaken", "This is the way you took. At a landing or at home you may take the other instead.")
                                                          : LOCTEXT("ChoiceFree", "Choose to take this way. You may change it again at a landing or at home."))
                                         : FText::Format(LOCTEXT("ChoiceLater", "This opens with: {0}."), Row.When);
            const TSharedRef<SWidget> StopWidget = MakeStop(FName(*FString::Printf(TEXT("road:%d:%d"), Road, Index)), Mode == EMode::Small ? 0 : Index, Mode == EMode::Small ? Road * 2 + Index : Road, Card,
                [this, Road, Id, Name]()
                {
                    const FName Here = CurrentStop;
                    const FText Refused = Model.ChooseRoad(Road, Id);
                    Rebuild(Here);
                    Say(Refused.IsEmpty() ? FText::Format(LOCTEXT("RoadChosen", "{0} is your way now."), Name) : Refused);
                }, ELook::Outline, Help, FMargin(14.0f, 9.0f, 14.0f, 7.0f), Choice.bTaken);
            if (Mode == EMode::Small)
            {
                Stack->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[StopWidget];
            }
            else
            {
                Side->AddSlot().FillWidth(1.0f).Padding(Index == 0 ? FMargin(0.0f, 0.0f, 6.0f, 0.0f) : FMargin(6.0f, 0.0f, 0.0f, 0.0f))[StopWidget];
            }
        }
        List->AddSlot().AutoHeight().Padding(Mode == EMode::Small ? 0.0f : 28.0f, 6.0f, 0.0f, Mode == EMode::Wide && Logical.Y > 900.0 ? 22.0f : 12.0f)
        [Mode == EMode::Small ? StaticCastSharedRef<SWidget>(Stack) : StaticCastSharedRef<SWidget>(Side)];
    }
    return List;
}

TSharedRef<SWidget> SPWStatusWindow::BuildClass()
{
    if (Model.Def() == nullptr)
    {
        return NoClassYet();
    }
    if (Mode == EMode::Wide)
    {
        return SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.42f)[Scrolling(ClassWords())]
            + SHorizontalBox::Slot().AutoWidth().Padding(26.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.58f)[Scrolling(RoadList())];
    }
    return Scrolling(SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[ClassWords()]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 12.0f)[Rule()]
        + SVerticalBox::Slot().AutoHeight()[RoadList()]);
}

// ---- Skills ----

TSharedRef<SWidget> SPWStatusWindow::BuildSkills()
{
    const TArray<PWStatus::FSkillRow> Rows = Model.Skills();
    if (ChosenSkill.IsEmpty() || !Rows.ContainsByPredicate([this](const PWStatus::FSkillRow& Row) { return Row.Id == ChosenSkill; }))
    {
        ChosenSkill = Rows.IsEmpty() ? FString() : Rows[0].Id;
    }
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
    List->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, Mode == EMode::Wide ? 10.0f : 4.0f)
    [Words(Model.HasClass() ? FText::Format(LOCTEXT("SkillPoints", "{0} skill {0}|plural(one=point,other=points) to spend"), StNumber(Model.SkillPoints()))
                            : LOCTEXT("SkillsOpen", "Skills come with a class. Your gift is already yours."), 18, Model.SkillPoints() > 0 ? Look().Accent : Look().TextSecondary, PWUI::EFontWeight::Medium)];
    for (int32 Index = 0; Index < Rows.Num(); ++Index)
    {
        const PWStatus::FSkillRow& Row = Rows[Index];
        const FString Id = Row.Id;
        const FText Side = Row.bClosed ? LOCTEXT("SkillLater", "later") : Row.bGift ? LOCTEXT("SkillGift", "gift")
                                       : FText::Format(LOCTEXT("Rank", "rank {0}"), StNumber(Row.Rank));
        List->AddSlot().AutoHeight().Padding(0.0f, 2.0f)
        [MakeStop(FName(*(FString(TEXT("skill:")) + Id)), 0, Index,
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 10.0f, 0.0f)[StKeyRound(Row.Key, Row.bClosed)]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Words(Row.Name, 18, Row.bClosed ? Look().TextSecondary : Look().TextPrimary, PWUI::EFontWeight::Medium)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8.0f, 0.0f, 0.0f, 0.0f)[Words(Side, 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)],
            [this]() { Move(EMoved::Right); }, ELook::Row, FText::GetEmpty(), FMargin(12.0f, 4.0f),
            TAttribute<bool>::CreateLambda([this, Id]() { return ChosenSkill == Id; }))];
    }
    SAssignNew(DetailHolder, SBox);
    TSharedRef<SWidget> Whole = SNullWidget::NullWidget;
    if (Mode == EMode::Small)
    {
        Whole = Scrolling(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[List]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f)[Rule()]
            + SVerticalBox::Slot().AutoHeight()[DetailHolder.ToSharedRef()]);
    }
    else
    {
        Whole = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(Mode == EMode::Wide ? 0.34f : 0.40f)[Scrolling(List)]
            + SHorizontalBox::Slot().AutoWidth().Padding(Mode == EMode::Wide ? 28.0f : 12.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(Mode == EMode::Wide ? 0.66f : 0.60f)[Scrolling(DetailHolder.ToSharedRef())];
    }
    BuildSkillDetail();
    return Whole;
}

void SPWStatusWindow::BuildSkillDetail()
{
    if (!DetailHolder.IsValid())
    {
        return;
    }
    PageStops.RemoveAll([](const FStop& Stop) { return Stop.Column == 1; });
    const TArray<PWStatus::FSkillRow> Rows = Model.Skills();
    const PWStatus::FSkillRow* Row = Rows.FindByPredicate([this](const PWStatus::FSkillRow& Entry) { return Entry.Id == ChosenSkill; });
    if (Row == nullptr)
    {
        DetailHolder->SetContent(SNullWidget::NullWidget);
        return;
    }
    const bool bWide = Mode == EMode::Wide;
    const TSharedRef<SVerticalBox> Page_ = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Words(Row->Name, bWide ? 30 : 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold)]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bWide ? 16.0f : 8.0f)[Body(Row->Words)];
    if (Row->bGift)
    {
        Page_->AddSlot().AutoHeight()[Small(LOCTEXT("GiftWords", "The small knack your awakening gave you beside the class. It has no ranks and needs none; it stays whatever class you take."))];
    }
    else if (!Row->bClosed)
    {
        // Ranks: ten knots, tied as far as you are.
        Page_->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 2.0f)
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SPWKnots).Total(PerfectWorld::ClassMaxSkillRank).Filled(Row->Rank).Size(bWide ? 18.0f : 14.0f).Gap(bWide ? 14.0f : 9.0f)]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center).Padding(16.0f, 0.0f, 0.0f, 0.0f)
            [Words(FText::Format(LOCTEXT("RankOf", "Rank {0} of {1}"), StNumber(Row->Rank), StNumber(PerfectWorld::ClassMaxSkillRank)), 18, Look().TextPrimary, PWUI::EFontWeight::Medium)]];
        Page_->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bWide ? 16.0f : 8.0f)
        [Small(Row->NextCost > 0
            ? FText::Format(LOCTEXT("EffectNext", "It works at {0} of its written strength; at rank {1}, {2}."), StPercent(Row->Effect), StNumber(Row->Rank + 1), StPercent(Row->NextEffect))
            : FText::Format(LOCTEXT("EffectTop", "It works at {0} of its written strength."), StPercent(Row->Effect)))];
        if (const PerfectWorld::ClassSkillDef* Def = Row->Def)
        {
            const TSharedRef<SWrapBox> Facts = SNew(SWrapBox).UseAllottedSize(true);
            const auto Fact = [&Facts](const FText& Name, const FText& Value) { Facts->AddSlot()[StFact(Name, Value)]; };
            if (Def->Damage > 0) { Fact(LOCTEXT("Damage", "Damage"), StNumber(Def->Damage)); }
            if (Def->Protection > 0) { Fact(LOCTEXT("Protection", "Protection"), StNumber(Def->Protection)); }
            if (Def->Control > 0) { Fact(LOCTEXT("Control", "Hold"), StSeconds(Def->Control / 1000)); }
            Fact(LOCTEXT("Reach", "Reach"), FText::Format(LOCTEXT("Metres", "{0} m"), StNumber(Def->ReachMm / 1000)));
            Fact(LOCTEXT("ChargeCost", "Charge"), StNumber(Def->Charge));
            if (Def->Stamina > 0) { Fact(LOCTEXT("StaminaCost", "Stamina"), StNumber(Def->Stamina)); }
            Fact(LOCTEXT("Every", "Ready again"), StSeconds(Def->CooldownTicks));
            Page_->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 2.0f)[Label(LOCTEXT("AtRankOne", "As written, at rank 1"))];
            Page_->AddSlot().AutoHeight()[Facts];
            Page_->AddSlot().AutoHeight().Padding(0.0f, bWide ? 10.0f : 2.0f, 0.0f, 0.0f)[Label(LOCTEXT("Rhythm", "How it moves"))];
            Page_->AddSlot().AutoHeight().HAlign(HAlign_Left)
            [SNew(SBox).WidthOverride(bWide ? 520.0f : 330.0f)[SNew(SPWSkillRhythm).Startup(Def->StartupTicks).Active(Def->ActiveTicks).Recovery(Def->RecoveryTicks)]];
            Page_->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, bWide ? 18.0f : 8.0f)
            [Small(FText::Format(LOCTEXT("RhythmWords", "Dots: getting ready, {0}. Full line: it acts, {1}. Dashes: settling, {2}, and here you can still dodge out."),
                                 StSeconds(Def->StartupTicks), StSeconds(Def->ActiveTicks), StSeconds(Def->RecoveryTicks)))];
        }
        else if (!Row->bPassive)
        {
            Page_->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 10.0f)[Small(LOCTEXT("NoNumbers", "The numbers of this skill are still being worked out."))];
        }
        if (Row->NextCost > 0)
        {
            const FString Id = Row->Id;
            const FText Name = Row->Name;
            const int32 Next = Row->Rank + 1;
            Page_->AddSlot().AutoHeight().HAlign(HAlign_Left)
            [MakeWordStop(TEXT("raise"), 1, 0, FText::Format(LOCTEXT("Raise", "Raise to rank {0}, for {1} {1}|plural(one=point,other=points)"), StNumber(Next), StNumber(Row->NextCost)),
                [this, Id, Name]()
                {
                    const FText Refused = Model.RaiseSkill(Id);
                    Rebuild(TEXT("raise"));
                    Say(Refused.IsEmpty() ? FText::Format(LOCTEXT("Raised", "{0} has a new knot. Undo puts it back."), Name) : Refused);
                }, Model.SkillPoints() >= Row->NextCost ? ELook::Primary : ELook::Outline, LOCTEXT("RaiseHelp", "A rank adds a little to the whole effect. Points can be placed again at a landing or at home."))];
        }
    }
    DetailHolder->SetContent(Page_);
}

// ---- Equipment ----

TSharedRef<SWidget> SPWStatusWindow::BuildEquipment()
{
    const TArray<PWStatus::FGearRow> Rows = Model.Gear();
    if (ChosenGear.IsNone() && !Rows.IsEmpty())
    {
        ChosenGear = Rows[0].Id;
    }
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
    for (int32 Index = 0; Index < Rows.Num(); ++Index)
    {
        const PWStatus::FGearRow& Row = Rows[Index];
        const FName Id = Row.Id;
        const FText Side = !Row.Hangs.IsEmpty() ? LOCTEXT("HangsShort", "hangs in the Tower") : Row.Quality;
        List->AddSlot().AutoHeight().Padding(0.0f, 2.0f)
        [MakeStop(FName(*(FString(TEXT("gear:")) + Id.ToString())), 0, Index,
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1.0f)[Words(Row.Slot, 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]
                + SHorizontalBox::Slot().AutoWidth()[Words(Side, 15, Row.Hangs.IsEmpty() ? Look().TextSecondary : Look().Accent, PWUI::EFontWeight::Regular, false)]]
            + SVerticalBox::Slot().AutoHeight()[Words(Row.Name, 18, Row.bEmpty ? Look().TextSecondary : Look().TextPrimary, PWUI::EFontWeight::Medium)],
            [this]() { Say(LOCTEXT("GearNoAct", "Changing gear comes with the gear rules. This page only shows how it will read.")); }, ELook::Row, FText::GetEmpty(),
            FMargin(12.0f, 6.0f, 12.0f, 3.0f), TAttribute<bool>::CreateLambda([this, Id]() { return ChosenGear == Id; }))];
    }
    SAssignNew(DetailHolder, SBox);
    TSharedRef<SWidget> Whole = SNullWidget::NullWidget;
    if (Mode == EMode::Wide)
    {
        Whole = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.34f)[Scrolling(List)]
            + SHorizontalBox::Slot().AutoWidth().Padding(22.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.30f).Padding(0.0f, 6.0f)[SNew(SPWStatusFigure).Marked_Lambda([this]() { return ChosenGear; })]
            + SHorizontalBox::Slot().AutoWidth().Padding(22.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.36f)[Scrolling(DetailHolder.ToSharedRef())];
    }
    else if (Mode == EMode::Narrow)
    {
        Whole = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(0.44f)[Scrolling(List)]
            + SHorizontalBox::Slot().AutoWidth().Padding(10.0f, 0.0f)[Divide()]
            + SHorizontalBox::Slot().FillWidth(0.20f)[SNew(SPWStatusFigure).Marked_Lambda([this]() { return ChosenGear; })]
            + SHorizontalBox::Slot().FillWidth(0.36f).Padding(8.0f, 0.0f, 0.0f, 0.0f)[Scrolling(DetailHolder.ToSharedRef())];
    }
    else
    {
        Whole = Scrolling(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[DetailHolder.ToSharedRef()]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f)[Rule()]
            + SVerticalBox::Slot().AutoHeight()[List]);
    }
    BuildGearDetail();
    return Whole;
}

void SPWStatusWindow::BuildGearDetail()
{
    if (!DetailHolder.IsValid())
    {
        return;
    }
    const TArray<PWStatus::FGearRow> Rows = Model.Gear();
    const PWStatus::FGearRow* Row = Rows.FindByPredicate([this](const PWStatus::FGearRow& Entry) { return Entry.Id == ChosenGear; });
    if (Row == nullptr)
    {
        DetailHolder->SetContent(SNullWidget::NullWidget);
        return;
    }
    const float Gap = Mode == EMode::Wide ? 16.0f : 8.0f;
    const TSharedRef<SVerticalBox> Block = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Label(Row->Slot)]
        + SVerticalBox::Slot().AutoHeight()[Words(Row->Name, Mode == EMode::Wide ? 30 : 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold)];
    if (!Row->Quality.IsEmpty())
    {
        Block->AddSlot().AutoHeight()[Body(Row->Quality)];
    }
    Block->AddSlot().AutoHeight().Padding(0.0f, Gap * 0.5f, 0.0f, 0.0f)[Body(Row->Words)];
    if (!Row->Hangs.IsEmpty())
    {
        Block->AddSlot().AutoHeight().Padding(0.0f, Gap, 0.0f, 0.0f)[Rule()];
        Block->AddSlot().AutoHeight().Padding(0.0f, Gap * 0.6f, 0.0f, 0.0f)[Words(Row->Hangs, 18, Look().Accent)];
    }
    if (!Row->Compared.IsEmpty())
    {
        Block->AddSlot().AutoHeight().Padding(0.0f, Gap, 0.0f, 0.0f)[Rule()];
        Block->AddSlot().AutoHeight().Padding(0.0f, Gap * 0.6f, 0.0f, 0.0f)[Small(Row->Compared)];
    }
    Block->AddSlot().AutoHeight().Padding(0.0f, Gap, 0.0f, 0.0f)
    [Small(LOCTEXT("GearSample", "Sample gear: its rules are not built yet, so nothing here is counted."))];
    DetailHolder->SetContent(Block);
}

#undef LOCTEXT_NAMESPACE
