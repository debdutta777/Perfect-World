// The status windows (order SP-7a, the windows only). Run in the editor under "PerfectWorld.Status". The model runs on the real Data/Content
// through the real core; the windows are the real widgets, built without a window: moving is SPWStatusWindow::Move and Press (what a key
// calls), and sizes come through the SpaceForTest seam. Real focus and pictures are the scenario status_windows, not this file.

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING

#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PerfectWorldAcceptanceStatus.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "UI/PWStatusModel.h"
#include "UI/PWStatusPaint.h"
#include "UI/SPWStatusWindow.h"
#include "UI/SPWTitleScreen.h"
#include "Widgets/Text/STextBlock.h"

#include <memory>

namespace PWStatusTest
{
using EPage = SPWStatusWindow::EPage;
using EOverlay = SPWStatusWindow::EOverlay;
using EMoved = SPWStatusWindow::EMoved;
using EMode = SPWStatusWindow::EMode;

/** The real content, read once and kept for the whole run: the model keeps pointers into it. */
const PerfectWorld::ContentDb* StContent(FAutomationTestBase& Test)
{
    static std::unique_ptr<PerfectWorld::ContentDb> Db;
    if (Db != nullptr)
    {
        return Db.get();
    }
    const FString Root = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/Content")));
    TArray<FString> Paths;
    IFileManager::Get().FindFilesRecursive(Paths, *Root, TEXT("*.json"), true, false);
    Paths.Sort();
    std::vector<PerfectWorld::ContentFile> Files;
    for (FString Path : Paths)
    {
        FPaths::NormalizeFilename(Path);
        FString Text;
        if (!FFileHelper::LoadFileToString(Text, *Path))
        {
            Test.AddError(FString::Printf(TEXT("cannot read %s"), *Path));
            return nullptr;
        }
        Files.push_back({std::string(TCHAR_TO_UTF8(*Path)), std::string(TCHAR_TO_UTF8(*Text))});
    }
    PerfectWorld::ContentLoadResult Loaded = PerfectWorld::LoadContent(Files);
    if (!Loaded.Ok())
    {
        Test.AddError(TEXT("the content database does not validate"));
        return nullptr;
    }
    Db = std::make_unique<PerfectWorld::ContentDb>(std::move(Loaded.Db));
    return Db.get();
}

void StWalk(const TSharedRef<SWidget>& Widget, const TFunctionRef<void(const TSharedRef<SWidget>&)>& Visit)
{
    if (!Widget->GetVisibility().IsVisible())
    {
        return;
    }
    Visit(Widget);
    FChildren* Children = Widget->GetChildren();
    for (int32 Index = 0; Children != nullptr && Index < Children->Num(); ++Index)
    {
        StWalk(Children->GetChildAt(Index), Visit);
    }
}

TArray<FString> StTexts(const TSharedRef<SWidget>& Root)
{
    TArray<FString> Texts;
    StWalk(Root, [&Texts](const TSharedRef<SWidget>& Widget)
    {
        if (Widget->GetTypeAsString() == TEXT("STextBlock"))
        {
            Texts.Add(StaticCastSharedRef<STextBlock>(Widget)->GetText().ToString());
        }
    });
    return Texts;
}

TSharedRef<SPWStatusWindow> StWindow(const PerfectWorld::ContentDb* Content, const FVector2D& Pixels, const float TextScale)
{
    const TSharedRef<SPWStatusWindow> Window = SNew(SPWStatusWindow).Content(Content).SpaceForTest(Pixels).TextScale(TextScale);
    Window->SlatePrepass(1.0f);
    return Window;
}

/** Every stop on screen can be reached from the first one by the four directions alone. */
void StAllReachable(FAutomationTestBase& Test, SPWStatusWindow& Window, const FString& Where)
{
    const TArray<FName> Stops = Window.GetStops();
    Test.TestTrue(Where + TEXT(": there is something to stand on"), Stops.Num() > 0);
    const TSet<FName> Unique(Stops);
    Test.TestEqual(Where + TEXT(": every stop has its own name"), Unique.Num(), Stops.Num());
    if (Stops.IsEmpty())
    {
        return;
    }
    // From each stop reached, try each way. A stop is stood on again by walking the recorded way to it.
    TMap<FName, TArray<EMoved>> Ways;
    TArray<FName> Queue;
    const FName First = Window.GetStop();
    Ways.Add(First, {});
    Queue.Add(First);
    for (int32 Index = 0; Index < Queue.Num(); ++Index)
    {
        const TArray<EMoved> Way = Ways[Queue[Index]];
        for (const EMoved Next : {EMoved::Up, EMoved::Down, EMoved::Left, EMoved::Right})
        {
            Window.StandOnForTest(First);
            for (const EMoved Step : Way)
            {
                Window.Move(Step);
            }
            Window.Move(Next);
            const FName Now = Window.GetStop();
            if (!Ways.Contains(Now))
            {
                TArray<EMoved> Longer = Way;
                Longer.Add(Next);
                Ways.Add(Now, Longer);
                Queue.Add(Now);
            }
        }
    }
    for (const FName Stop : Window.GetStops())
    {
        Test.TestTrue(FString::Printf(TEXT("%s: %s can be reached"), *Where, *Stop.ToString()), Ways.Contains(Stop));
    }
    Window.StandOnForTest(First);
}

void StReadable(FAutomationTestBase& Test, const TSharedRef<SPWStatusWindow>& Window, const FString& Where)
{
    int32 Count = 0;
    StWalk(Window, [&](const TSharedRef<SWidget>& Widget)
    {
        if (Widget->GetTypeAsString() == TEXT("STextBlock"))
        {
            const TSharedRef<STextBlock> Text = StaticCastSharedRef<STextBlock>(Widget);
            ++Count;
            if (Text->GetFont().Size < 14.99f)
            {
                Test.AddError(FString::Printf(TEXT("%s: '%s' is smaller than 15"), *Where, *Text->GetText().ToString()));
            }
            if (Text->GetText().ToString().Contains(TEXT("{")))
            {
                Test.AddError(FString::Printf(TEXT("%s: '%s' has an unfilled place"), *Where, *Text->GetText().ToString()));
            }
        }
    });
    Test.TestTrue(Where + TEXT(": there are words"), Count > 5);
}
} // namespace PWStatusTest

using namespace PWStatusTest;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusSwitchTest, "PerfectWorld.Status.Switch", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusSwitchTest::RunTest(const FString&)
{
    TestTrue(TEXT("the switch"), PWStatus::IsDemoOnCommandLine(TEXT("Game.exe -PWStatusDemo -windowed")));
    TestFalse(TEXT("no switch"), PWStatus::IsDemoOnCommandLine(TEXT("Game.exe -windowed")));
    TestEqual(TEXT("125"), PWStatus::TextScaleFromCommandLine(TEXT("-PWStatusText=125")), 1.25f);
    TestEqual(TEXT("150"), PWStatus::TextScaleFromCommandLine(TEXT("-PWStatusText=150")), 1.5f);
    TestEqual(TEXT("nonsense is 100"), PWStatus::TextScaleFromCommandLine(TEXT("-PWStatusText=900")), 1.0f);
    TArray<PWAcceptance::FStepDef> Steps;
    TestTrue(TEXT("the scenario is registered"), PWAcceptance::BuildScenario(TEXT("status_windows"), Steps) && Steps.Num() > 40);
    TSet<FString> Names;
    for (const PWAcceptance::FStepDef& Step : Steps)
    {
        TestFalse(TEXT("no step name twice: ") + Step.Name, Names.Contains(Step.Name));
        Names.Add(Step.Name);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusModelTest, "PerfectWorld.Status.Model", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusModelTest::RunTest(const FString&)
{
    const PerfectWorld::ContentDb* Content = StContent(*this);
    if (Content == nullptr)
    {
        return false;
    }
    PWStatus::FModel Model;
    TestFalse(TEXT("no content is said, not crashed on"), Model.Load(nullptr));
    TestFalse(TEXT("with words"), Model.GetError().IsEmpty());
    if (!TestTrue(TEXT("the model loads"), Model.Load(Content)))
    {
        AddError(Model.GetError().ToString());
        return false;
    }
    // The sample morning is the day the design names.
    const PerfectWorld::CalendarTime Morning = PerfectWorld::GameClock::ToCalendar(739 * PerfectWorld::MinutesPerDay);
    TestEqual(TEXT("10"), static_cast<int32>(Morning.Day), 10);
    TestEqual(TEXT("June"), static_cast<int32>(Morning.Month), 6);
    TestEqual(TEXT("2044"), static_cast<int32>(Morning.Year), 2044);

    TestTrue(TEXT("the first morning has the offer"), Model.IsOfferOpen());
    TestTrue(TEXT("three cards, or four with a wish outside them"), Model.Cards().Num() == 3 || Model.Cards().Num() == 4);
    TestEqual(TEXT("all 24 are there"), Model.AllClasses().Num(), 24);
    int32 WithReasons = 0;
    for (const PWStatus::FOfferCard& Card : Model.Cards())
    {
        WithReasons += Card.Reasons.IsEmpty() ? 0 : 1;
        TestFalse(TEXT("a card has words"), Card.Why.IsEmpty() || Card.Name.IsEmpty() || Card.Say.IsEmpty() || Card.Meaning.IsEmpty());
    }
    int32 Bengali = 0;
    for (const PWStatus::FOfferCard& Card : Model.AllClasses())
    {
        Bengali += Card.Script.IsEmpty() ? 0 : 1; // six classes have an English name and no Bengali spelling
    }
    TestEqual(TEXT("eighteen names have their Bengali spelling"), Bengali, 18);
    TestTrue(TEXT("a full life gives reasons"), WithReasons > 0);

    Model.SetMoment(PWStatus::EMoment::QuietMorning);
    for (const PWStatus::FOfferCard& Card : Model.Cards())
    {
        TestTrue(TEXT("nothing known gives no reasons"), Card.Reasons.IsEmpty());
        TestFalse(TEXT("and still something kind"), Card.Why.IsEmpty());
    }
    Model.DecideLater();
    TestFalse(TEXT("putting it off closes the offer"), Model.IsOfferOpen());
    TestFalse(TEXT("and gives no class"), Model.HasClass());
    TestFalse(TEXT("the class has a name all the same"), Model.ClassName().IsEmpty());
    Model.LookAtOfferAgain();
    TestTrue(TEXT("the offer waits"), Model.IsOfferOpen());
    for (const PWStatus::FOfferCard& Card : Model.AllClasses())
    {
        PWStatus::FModel Each;
        Each.Load(Content);
        TestTrue(TEXT("any class can be taken: ") + Card.ClassId, Each.TakeClass(Card.ClassId).IsEmpty() && Each.HasClass());
    }

    Model.SetMoment(PWStatus::EMoment::Autumn);
    TestTrue(TEXT("autumn: level 24 or more"), Model.Level() >= 24);
    const int64 Points = Model.PointsToPlace();
    TestTrue(TEXT("autumn: points wait"), Points > 0);
    const int64 Core = PerfectWorld::ClassPointsToPlace(Model.GetState());
    TestEqual(TEXT("the count is the core's"), Points, Core);
    const PerfectWorld::ClassState Before = Model.GetState();
    TestTrue(TEXT("a point is placed"), Model.PlacePoint(PerfectWorld::PowerDimension::Output).IsEmpty());
    TestEqual(TEXT("one fewer"), Model.PointsToPlace(), Points - 1);
    TestTrue(TEXT("undo"), Model.Undo());
    TestEqual(TEXT("as before"), Model.PointsToPlace(), Points);
    TestTrue(TEXT("the very same state"), Model.GetState() == Before);
    TestFalse(TEXT("nothing left to undo"), Model.Undo());
    TestTrue(TEXT("the Tower is open"), Model.IsTowerOpen());
    const int32 Level = Model.Level();
    const PWStatus::FLevelUp Up = Model.ClearNextFloor();
    TestTrue(TEXT("a floor cleared brings a level"), Up.bShown && Model.Level() == Up.Level && Up.Level > Level);

    Model.SetMoment(PWStatus::EMoment::AfterFall);
    TestFalse(TEXT("after a fall the Tower rests"), Model.IsTowerOpen());
    const int32 Price = PerfectWorld::TowerPriceOf(17).Levels;
    TestTrue(TEXT("a fall on floor 17 has a price in levels"), Price > 0);
    TestEqual(TEXT("the levels the core's table takes are gone"), Model.Level(), Level - Price);
    TestEqual(TEXT("and the best level is remembered"), Model.HighestLevel(), Level);
    TestTrue(TEXT("the page says how to win them back"), Model.TowerLines().Num() >= 4);
    int32 Hanging = 0;
    for (const PWStatus::FGearRow& Gear : Model.Gear())
    {
        Hanging += Gear.Hangs.IsEmpty() ? 0 : 1;
    }
    TestTrue(TEXT("worn gear hangs in the Tower"), Hanging > 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusMarksTest, "PerfectWorld.Status.Marks", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusMarksTest::RunTest(const FString&)
{
    PWStatus::FModel Model;
    if (!Model.Load(StContent(*this)))
    {
        return false;
    }
    TSet<FString> Seen;
    for (const PWStatus::FOfferCard& Card : Model.AllClasses())
    {
        FString Shape;
        for (const PWStatusPaint::FStroke& Stroke : PWStatusPaint::ClassMark(Card.ClassId))
        {
            for (const FVector2f& Point : Stroke.Points)
            {
                Shape += FString::Printf(TEXT("%.2f,%.2f;"), Point.X, Point.Y);
                TestTrue(Card.ClassId + TEXT(": the mark stays inside its square"), Point.X >= 0.0f && Point.Y >= 0.0f && Point.X <= 100.0f && Point.Y <= 100.0f);
            }
            Shape += TEXT("|");
        }
        TestTrue(Card.ClassId + TEXT(" has a mark"), Shape.Len() > 20);
        TestFalse(Card.ClassId + TEXT(" has a mark of its own"), Seen.Contains(Shape));
        Seen.Add(Shape);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusLayoutTest, "PerfectWorld.Status.Layout", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusLayoutTest::RunTest(const FString&)
{
    const auto Mode = [](const double W, const double H, const float LayoutScale, const float TextScale)
    { return SPWStatusWindow::ModeFor(SPWStatusWindow::LogicalFor(FVector2D(W, H), LayoutScale, TextScale)); };
    TestTrue(TEXT("1920x1080 has columns"), Mode(1920, 1080, 1.0f, 1.0f) == EMode::Wide);
    TestTrue(TEXT("1280x720 has columns"), Mode(1280, 720, 0.666f, 1.0f) == EMode::Wide);
    TestTrue(TEXT("853x480 is one page"), Mode(853, 480, 0.444f, 1.0f) == EMode::Narrow);
    TestTrue(TEXT("1280x720 at 150% is the same page"), Mode(1280, 720, 0.666f, 1.5f) == EMode::Narrow);
    TestTrue(TEXT("853x480 at 150% is the smallest"), Mode(853, 480, 0.444f, 1.5f) == EMode::Small);
    TestTrue(TEXT("3840x2160 is 1920x1080 in finer lines"), SPWStatusWindow::LogicalFor(FVector2D(3840, 2160), 2.0f, 1.0f).Equals(FVector2D(1920, 1080), 0.5));
    TestTrue(TEXT("a unit is never less than a pixel"), SPWStatusWindow::LogicalFor(FVector2D(853, 480), 0.444f, 1.0f).Equals(FVector2D(853, 480), 0.5));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusWindowsTest, "PerfectWorld.Status.Windows", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusWindowsTest::RunTest(const FString&)
{
    const PerfectWorld::ContentDb* Content = StContent(*this);
    if (Content == nullptr)
    {
        return false;
    }
    struct FSpace { FVector2D Pixels; float Text; };
    for (const FSpace& Space : {FSpace{FVector2D(1920, 1080), 1.0f}, FSpace{FVector2D(1280, 720), 1.0f}, FSpace{FVector2D(853, 480), 1.0f}, FSpace{FVector2D(853, 480), 1.5f}})
    {
        const TSharedRef<SPWStatusWindow> Window = StWindow(Content, Space.Pixels, Space.Text);
        for (int32 Moment = 0; Moment < PWStatus::MomentCount; ++Moment)
        {
            Window->SetMoment(static_cast<PWStatus::EMoment>(Moment));
            const FString Where = FString::Printf(TEXT("%.0fx%.0f at %.0f%%, moment %d"), Space.Pixels.X, Space.Pixels.Y, Space.Text * 100.0f, Moment);
            const auto Look = [&](const FString& What)
            {
                Window->SlatePrepass(1.0f);
                StAllReachable(*this, *Window, Where + TEXT(", ") + What);
                StReadable(*this, Window, Where + TEXT(", ") + What);
            };
            if (Window->IsOfferShown())
            {
                Look(TEXT("offer"));
                Window->OpenOverlay(EOverlay::AllClasses);
                TestEqual(Where + TEXT(": 24 to choose from"), Window->GetStops().Num(), 24);
                Look(TEXT("all classes"));
                Window->Press();
                TestTrue(Where + TEXT(": a class opens its page"), Window->GetOverlay() == EOverlay::Confirm);
                Look(TEXT("confirm"));
                Window->CloseOverlay();
                continue;
            }
            for (int32 Page = 0; Page < static_cast<int32>(EPage::Count); ++Page)
            {
                Window->OpenPage(static_cast<EPage>(Page));
                TestEqual(Where + TEXT(": the page opens"), static_cast<int32>(Window->GetPage()), Page);
                Look(FString::Printf(TEXT("page %d"), Page));
            }
            Window->OpenOverlay(EOverlay::Options);
            Look(TEXT("options"));
            Window->CloseOverlay();
            Window->ShowLevelUp();
            if (Window->GetOverlay() == EOverlay::LevelUp)
            {
                Look(TEXT("level up"));
                Window->CloseOverlay();
            }
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusActsTest, "PerfectWorld.Status.Acts", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusActsTest::RunTest(const FString&)
{
    const PerfectWorld::ContentDb* Content = StContent(*this);
    if (Content == nullptr)
    {
        return false;
    }
    const TSharedRef<SPWStatusWindow> Window = StWindow(Content, FVector2D(1920, 1080), 1.0f);
    TestTrue(TEXT("it opens on the offer"), Window->IsOfferShown());
    TestTrue(TEXT("a card is chosen"), Window->Press() && Window->GetOverlay() == EOverlay::Confirm);
    TestTrue(TEXT("and the class taken"), Window->Press() && Window->GetModel().HasClass());
    TestTrue(TEXT("which leads to the status page"), Window->GetPage() == EPage::Status && !Window->IsOfferShown());

    Window->SetMoment(PWStatus::EMoment::Autumn);
    const int64 Points = Window->GetModel().PointsToPlace();
    TestTrue(TEXT("a dimension takes a point"), Window->Press() && Window->GetModel().PointsToPlace() == Points - 1);
    Window->OpenPage(EPage::Skills);
    TestTrue(TEXT("right goes to the button"), Window->Move(EMoved::Right) && Window->GetStop() == FName(TEXT("raise")));
    const int64 Skill = Window->GetModel().SkillPoints();
    Window->Press();
    TestTrue(TEXT("a rank costs skill points"), Skill > 0 && Window->GetModel().SkillPoints() < Skill);
    TestEqual(TEXT("the button keeps the focus"), Window->GetStop(), FName(TEXT("raise")));

    // A person who put it off sees Class open, and can come back to the offer.
    Window->SetMoment(PWStatus::EMoment::QuietMorning);
    Window->GetModel().DecideLater();
    Window->OpenPage(EPage::Class);
    Window->SlatePrepass(1.0f);
    TestTrue(TEXT("Class open is said"), StTexts(Window).ContainsByPredicate([](const FString& Text) { return Text == TEXT("Class open"); }));
    TestTrue(TEXT("and the offer comes back"), Window->Press() && Window->IsOfferShown());

    // Content that cannot be read gives a sentence and a way out, not a crash.
    bool bClosed = false;
    const TSharedRef<SPWStatusWindow> Broken = SNew(SPWStatusWindow).SpaceForTest(FVector2D(853, 480)).OnClose(FSimpleDelegate::CreateLambda([&bClosed]() { bClosed = true; }));
    Broken->SlatePrepass(1.0f);
    TestTrue(TEXT("it says that the content is missing"), StTexts(Broken).Num() > 1);
    Broken->OnKeyDown(FGeometry(), FKeyEvent(EKeys::Escape, FModifierKeysState(), 0, false, 0, 0));
    TestTrue(TEXT("Escape leaves"), bClosed);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWStatusTitleTest, "PerfectWorld.Status.TitleRow", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWStatusTitleTest::RunTest(const FString&)
{
    PWTitleR5::FTitleSaves Saves;
    const auto Has = [](const TSharedRef<SWidget>& Root) { return StTexts(Root).Contains(TEXT("Test: status windows")); };
    const TSharedRef<SPWTitleScreen> Plain = SNew(SPWTitleScreen, static_cast<UPerfectWorldCharacterCreatorSubsystem*>(nullptr)).Saves(&Saves);
    Plain->SlatePrepass(1.0f);
    TestFalse(TEXT("not there unless the front end asks for it"), Has(Plain));
    const TSharedRef<SPWTitleScreen> Test = SNew(SPWTitleScreen, static_cast<UPerfectWorldCharacterCreatorSubsystem*>(nullptr)).Saves(&Saves).OnStatusDemo(FSimpleDelegate::CreateLambda([]() {}));
    Test->SlatePrepass(1.0f);
    TestTrue(TEXT("clearly marked as a test"), Has(Test));
    return true;
}

#endif
