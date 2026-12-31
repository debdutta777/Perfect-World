// The seven-pane window on the traits page. It took the place of the radar chart; the values, the motion and the refusal are the
// same and are held to the same tests, whose name is kept. Run in the editor under "PerfectWorld.AttributeRadar". The values come from a
// real creator subsystem in a throw-away game world (play never begins, no save slot is touched); the geometry, the morph
// and the fit are exercised on the pure model with exact time steps; the widget and the page are the real ones, built
// without a window and evaluated with SlatePrepass. Window sizes follow the other creation tests: 1280x720, 1920x1080 and
// both at 150% UI scale (853x480 and 1280x720 logical units).

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING

#include "CharacterCreation.h"
#include "CreationPresentation.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldPresentationSettings.h"
#include "UI/PWAttributeRadarModel.h"
#include "UI/PWAttributeRadarMotion.h"
#include "UI/PWCreationModel.h"
#include "UI/PWStyle.h"
#include "UI/SPWTraitWindow.h"
#include "UI/SPWTraitsPage.h"

namespace PWAttributeRadarTest
{
/** A throw-away game world with a game instance, so the creator exists. */
struct FPgScene
{
    UWorld* World = nullptr;
    UGameInstance* Instance = nullptr;
    UPerfectWorldCharacterCreatorSubsystem* Creator = nullptr;

    FPgScene()
    {
        World = UWorld::CreateWorld(EWorldType::Game, false);
        Instance = NewObject<UGameInstance>();
        Instance->AddToRoot();
        Instance->Init();
        if (World == nullptr) return;
        World->SetGameInstance(Instance);
        Creator = Instance->GetSubsystem<UPerfectWorldCharacterCreatorSubsystem>();
        if (Creator != nullptr) Creator->BeginNewCreation();
    }
    ~FPgScene()
    {
        if (World != nullptr) World->DestroyWorld(false);
        Instance->Shutdown();
        Instance->RemoveFromRoot();
    }
    FPgScene(const FPgScene&) = delete;
};

/** Sets the player's motion preference for one test and puts it back. */
struct FPgMotionScope
{
    explicit FPgMotionScope(const bool bReduced) : bBefore(UPerfectWorldPresentationSettings::Get().IsReducedMotion())
    {
        UPerfectWorldPresentationSettings::Get().SetReducedMotion(bReduced);
    }
    ~FPgMotionScope() { UPerfectWorldPresentationSettings::Get().SetReducedMotion(bBefore); }
    FPgMotionScope(const FPgMotionScope&) = delete;
    bool bBefore = false;
};

int32 PgAxisOf(const PWRadar::FSnapshot& Snapshot, const TCHAR* GroupId)
{
    for (int32 Index = 0; Index < Snapshot.Axes.Num(); ++Index)
        if (Snapshot.Axes[Index].Id == FName(GroupId)) return Index;
    return INDEX_NONE;
}

int32 PgCountType(const TSharedRef<SWidget>& Widget, const TCHAR* Type)
{
    int32 Count = Widget->GetTypeAsString() == Type ? 1 : 0;
    FChildren* Children = Widget->GetChildren();
    for (int32 Index = 0; Children != nullptr && Index < Children->Num(); ++Index) Count += PgCountType(Children->GetChildAt(Index), Type);
    return Count;
}

struct FPgSize { float Width; float Height; };
const FPgSize PgSizes[] = {{1280.0f, 720.0f}, {1920.0f, 1080.0f}, {1280.0f / 1.5f, 720.0f / 1.5f}, {1920.0f / 1.5f, 1080.0f / 1.5f}};
} // namespace PWAttributeRadarTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarCoreValuesTest, "PerfectWorld.AttributeRadar.ValuesAreTheCoresAndScaledByItsCaps",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarCoreValuesTest::RunTest(const FString& Parameters)
{
    using namespace PWAttributeRadarTest;
    FPgScene Scene;
    if (!TestNotNull(TEXT("creator"), Scene.Creator)) return false;
    TestTrue(TEXT("the preset applies"), Scene.Creator->ApplyBalancedScholarPreset());
    const TSharedRef<FPWCreationModel> Model = MakeShared<FPWCreationModel>(Scene.Creator);
    const PWRadar::FSnapshot Snapshot = PWRadar::ReadSnapshot(*Model);

    TestEqual(TEXT("one axis for each domain the core publishes"), Snapshot.Axes.Num(), static_cast<int32>(PerfectWorld::TraitGroupCount));
    TestEqual(TEXT("the budget is the core's"), Snapshot.Budget, Model->Summary.TotalBudget);
    TestEqual(TEXT("the remaining points are the core's"), Snapshot.Remaining, Model->Summary.Remaining);
    const TArray<FPWTraitGroupView> Groups = Scene.Creator->GetTraitGroups();
    int32 Total = 0;
    const int32 TopRank = PerfectWorld::CumulativeCostAtRank(PerfectWorld::MaxRank);
    for (int32 Index = 0; Index < Snapshot.Axes.Num(); ++Index)
    {
        const PWRadar::FAxis& Axis = Snapshot.Axes[Index];
        TestTrue(TEXT("axes follow the core's order"), Axis.Id == Groups[Index].Id);
        TestEqual(TEXT("points are the core's group total"), Axis.Points, Groups[Index].AllocatedPoints);
        int32 Traits = 0;
        for (const FPWTraitView& Trait : Model->Traits) Traits += Trait.Group == Axis.Id ? 1 : 0;
        TestEqual(TEXT("the cap is the core's top-rank cost for each trait, held to the budget"), Axis.Cap, FMath::Min(Traits * TopRank, Snapshot.Budget));
        const float Fraction = PWRadar::Fraction(Axis.Points, Axis.Cap);
        TestTrue(TEXT("a fraction is 0 to 1"), Fraction >= 0.0f && Fraction <= 1.0f);
        TestEqual(TEXT("a fraction is points over cap"), Fraction, static_cast<float>(Axis.Points) / static_cast<float>(Axis.Cap), 0.0001f);
        Total += Axis.Points;
    }
    TestEqual(TEXT("the axes together hold everything spent"), Total, Model->Summary.Spent);

    // Clear, then raise one trait: only its own domain moves, by exactly its cost, and the points left fall by the same.
    TestTrue(TEXT("clear"), Model->Edit([](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.ClearAllocation(); }));
    PWRadar::FSnapshot Cleared = PWRadar::ReadSnapshot(*Model);
    for (const PWRadar::FAxis& Axis : Cleared.Axes) TestEqual(TEXT("cleared axes are empty"), Axis.Points, 0);
    TestEqual(TEXT("cleared: everything is left"), Cleared.Remaining, Cleared.Budget);
    TestTrue(TEXT("raise vitality"), Model->Edit([](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetTraitRank(FName(TEXT("vitality")), 4); }));
    const PWRadar::FSnapshot Raised = PWRadar::ReadSnapshot(*Model);
    const int32 Physical = PgAxisOf(Raised, TEXT("physical"));
    TestTrue(TEXT("the physical axis exists"), Physical != INDEX_NONE);
    if (Physical != INDEX_NONE) TestEqual(TEXT("the physical axis holds the rank's cost"), Raised.Axes[Physical].Points, TopRank);
    TestEqual(TEXT("the points left fall by the same"), Raised.Remaining, Cleared.Remaining - TopRank);
    for (int32 Index = 0; Index < Raised.Axes.Num(); ++Index)
        if (Index != Physical) TestEqual(TEXT("no other axis moves"), Raised.Axes[Index].Points, 0);

    // The pure builder holds every cap to the budget and gives 0 for a domain with no capacity.
    TArray<FPWTraitGroupView> Fake;
    FPWTraitGroupView& Group = Fake.AddDefaulted_GetRef();
    Group.Id = FName(TEXT("fake"));
    Group.AllocatedPoints = 30;
    TArray<FPWTraitView> FakeTraits;
    for (int32 Index = 0; Index < 8; ++Index)
    {
        FPWTraitView& Trait = FakeTraits.AddDefaulted_GetRef();
        Trait.Id = FName(*FString::Printf(TEXT("t%d"), Index));
        Trait.Group = Group.Id;
    }
    const PWRadar::FSnapshot Built = PWRadar::BuildSnapshot(Fake, FakeTraits, [](FName) { return 180; }, 1000, 970);
    TestEqual(TEXT("eight traits at 180 are held to the budget"), Built.Axes[0].Cap, 1000);
    TestEqual(TEXT("no capacity gives no fraction"), PWRadar::Fraction(5, 0), 0.0f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarGeometryTest, "PerfectWorld.AttributeRadar.PanesFillAsFarAsTheValuesPutThem",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarGeometryTest::RunTest(const FString& Parameters)
{
    TestEqual(TEXT("an empty pane is dark to the hub"), PWRadar::FillRadius(0.0f), PWRadar::HubRadius);
    TestEqual(TEXT("a full pane is lit to the rim"), PWRadar::FillRadius(1.0f), PWRadar::RimRadius);
    TestEqual(TEXT("the display curve is 0 at 0"), PWRadar::DisplayRadius(0.0f), 0.0f);
    TestEqual(TEXT("and 1 at 1"), PWRadar::DisplayRadius(1.0f), 1.0f);
    float Previous = -1.0f;
    bool bMonotonic = true;
    for (int32 Step = 0; Step <= 20; ++Step)
    {
        const float Value = PWRadar::FillRadius(static_cast<float>(Step) / 20.0f);
        bMonotonic = bMonotonic && Value > Previous;
        Previous = Value;
    }
    TestTrue(TEXT("the light rises with the value"), bMonotonic);
    TestTrue(TEXT("a small value is still visible"), PWRadar::DisplayRadius(0.05f) > 0.15f);

    // Seven panes share the half circle evenly from left to right, and a point in a pane finds that pane at every size.
    const int32 Count = static_cast<int32>(PerfectWorld::TraitGroupCount);
    TestEqual(TEXT("the first pane begins at the far left"), PWRadar::PaneAngles(0, Count).Y, 180.0f, 0.001f);
    TestEqual(TEXT("the last ends at the far right"), PWRadar::PaneAngles(Count - 1, Count).X, 0.0f, 0.001f);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        const FVector2f Angles = PWRadar::PaneAngles(Index, Count);
        TestEqual(TEXT("panes are equally wide"), Angles.Y - Angles.X, 180.0f / Count, 0.001f);
        if (Index > 0) TestEqual(TEXT("and meet"), Angles.Y, PWRadar::PaneAngles(Index - 1, Count).X, 0.001f);
        for (const float Width : {440.0f, 260.0f})
            for (const float Radius : {PWRadar::HubRadius + 4.0f, 140.0f, PWRadar::RimRadius - 4.0f})
            {
                const FVector2f At = PWRadar::WindowPoint(Radius, (Angles.X + Angles.Y) * 0.5f);
                TestTrue(TEXT("the pane is inside the picture"), At.X >= 0.0f && At.Y >= 0.0f && At.X <= PWRadar::WindowBox.X && At.Y <= PWRadar::WindowBox.Y);
                TestEqual(TEXT("a point in the pane finds it"), PWRadar::PaneAt(At * (Width / PWRadar::WindowBox.X), Width, Count), Index);
            }
    }
    TestEqual(TEXT("the hub is no pane"), PWRadar::PaneAt(PWRadar::WindowHub - FVector2f(0.0f, 20.0f), PWRadar::WindowBox.X, Count), static_cast<int32>(INDEX_NONE));
    TestEqual(TEXT("nor is the frame's corner"), PWRadar::PaneAt(FVector2f(2.0f, 2.0f), PWRadar::WindowBox.X, Count), static_cast<int32>(INDEX_NONE));

    // The icons are part of the pictures, so the pictures must be in the core's order (Tools/Art/ui/creation_art.py GROUPS).
    const TCHAR* Drawn[] = {TEXT("appearance_presentation"), TEXT("family_resources_support"), TEXT("physical"), TEXT("cognition"), TEXT("talents"), TEXT("social"), TEXT("prior_experiences")};
    TestEqual(TEXT("one drawn icon for each group"), static_cast<int32>(UE_ARRAY_COUNT(Drawn)), Count);
    for (const PerfectWorld::TraitGroup& Entry : PerfectWorld::TraitGroups())
        TestEqual(TEXT("the drawn order is the core's"), FString(UTF8_TO_TCHAR(std::string(Entry.Id).c_str())), FString(Drawn[Entry.DisplayOrder]));
    for (const TCHAR* Layer : {TEXT("base"), TEXT("lit"), TEXT("lines"), TEXT("pick_even"), TEXT("pick_odd")})
        TestTrue(*FString::Printf(TEXT("the window's %s picture is there"), Layer), PWUI::Picture(FName(*(FString(TEXT("Look/window_")) + Layer))).Sizes.Num() == 4);
    for (const PerfectWorld::TraitDefinition& Trait : PerfectWorld::CharacterCreator::TraitDefinitions())
    {
        const FString Id = UTF8_TO_TCHAR(std::string(Trait.Id).c_str());
        TestTrue(*(TEXT("a drawn icon for ") + Id), PWUI::Picture(FName(*(TEXT("Look/icon_") + Id))).Sizes.Num() == 4);
    }
    for (const PerfectWorld::HouseholdDefinition& Home : PerfectWorld::CharacterCreator::HouseholdDefinitions())
        for (const TCHAR* Light : {TEXT("lit"), TEXT("dim")})
        {
            const FString Door = FString::Printf(TEXT("Look/door_%s_%s"), UTF8_TO_TCHAR(std::string(Home.Id).c_str()), Light);
            TestTrue(*(TEXT("a doorway picture ") + Door), PWUI::Picture(FName(*Door)).Sizes.Num() == 4);
        }
    TestTrue(TEXT("and one for the children's home"), PWUI::Picture(FName(TEXT("Look/door_childrens_home_lit"))).Sizes.Num() == 4);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarMorphTest, "PerfectWorld.AttributeRadar.MorphGoesFromOneShapeToTheNextInTwoHundredMilliseconds",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarMorphTest::RunTest(const FString& Parameters)
{
    PWRadar::FMotion Motion;
    Motion.Snap({0.2f, 0.4f, 0.6f}, {100, 200, 300});
    TestFalse(TEXT("a snap does not morph"), Motion.IsMorphing());
    TestFalse(TEXT("and highlights nothing"), Motion.IsActive());

    Motion.Retarget({0.5f, 0.4f, 0.1f}, {250, 200, 50}, false);
    TestTrue(TEXT("a change morphs"), Motion.IsMorphing());
    TestEqual(TEXT("the start is the old shape (0)"), Motion.Displayed(0), 0.2f, 0.0001f);
    TestEqual(TEXT("the start is the old shape (2)"), Motion.Displayed(2), 0.6f, 0.0001f);
    TestTrue(TEXT("the axis that rose is marked"), Motion.Signal(0) == PWRadar::EAxisSignal::Rose);
    TestEqual(TEXT("with its change"), Motion.SignalDelta(0), 150);
    TestTrue(TEXT("the axis that held is not"), Motion.Signal(1) == PWRadar::EAxisSignal::None);
    TestTrue(TEXT("the axis that fell is marked"), Motion.Signal(2) == PWRadar::EAxisSignal::Fell);
    TestEqual(TEXT("with its change"), Motion.SignalDelta(2), -250);

    Motion.Advance(0.05f);
    const float Early = Motion.Displayed(0);
    TestTrue(TEXT("part-way is between the two shapes"), Early > 0.2f && Early < 0.5f);
    TestTrue(TEXT("ease-out leads: a quarter of the time is more than a quarter of the way"), Early > 0.2f + 0.25f * 0.3f);
    Motion.Advance(0.05f);
    const float Middle = Motion.Displayed(0);
    TestTrue(TEXT("and keeps going"), Middle > Early && Middle < 0.5f);
    Motion.Advance(0.1f);
    TestFalse(TEXT("200 ms lands it"), Motion.IsMorphing());
    TestEqual(TEXT("the end is the new shape (0)"), Motion.Displayed(0), 0.5f, 0.0001f);
    TestEqual(TEXT("the end is the new shape (2)"), Motion.Displayed(2), 0.1f, 0.0001f);
    TestEqual(TEXT("the morph length is about 200 ms"), PWRadar::FMotion::MorphSeconds, 0.2f, 0.0001f);

    // A change that arrives mid-morph continues from what is on screen: no jump.
    Motion.Retarget({0.9f, 0.4f, 0.1f}, {450, 200, 50}, false);
    Motion.Advance(0.05f);
    const float Mid = Motion.Displayed(0);
    Motion.Retarget({0.0f, 0.4f, 0.1f}, {0, 200, 50}, false);
    TestEqual(TEXT("a retarget begins where the picture is"), Motion.Displayed(0), Mid, 0.0001f);

    // The highlight outlasts the morph and then goes.
    Motion.Advance(0.5f);
    TestTrue(TEXT("still highlighted after half a second"), Motion.Signal(0) == PWRadar::EAxisSignal::Fell);
    TestTrue(TEXT("and fading"), Motion.SignalStrength(0) < 1.0f && Motion.SignalStrength(0) > 0.0f);
    Motion.Advance(PWRadar::FMotion::SignalSeconds);
    TestTrue(TEXT("gone after its time"), Motion.Signal(0) == PWRadar::EAxisSignal::None);
    TestFalse(TEXT("nothing left running"), Motion.IsActive());

    // A refused edit shakes, damped, and comes to rest.
    Motion.Reject(false);
    bool bMoved = false;
    for (int32 Step = 0; Step < 18; ++Step)
    {
        Motion.Advance(0.02f);
        bMoved = bMoved || FMath::Abs(Motion.ShakeOffset()) > 0.5f;
        TestTrue(TEXT("the shake stays small"), FMath::Abs(Motion.ShakeOffset()) <= PWRadar::FMotion::ShakeAmplitude + 0.001f);
    }
    TestTrue(TEXT("a refusal shakes"), bMoved);
    Motion.Advance(0.1f);
    TestEqual(TEXT("and rests"), Motion.ShakeOffset(), 0.0f);
    TestEqual(TEXT("the flash ends"), Motion.RejectFlash(), 0.0f);
    TestEqual(TEXT("ease-out ends at 1"), PWRadar::EaseOut(1.0f), 1.0f);
    TestEqual(TEXT("and starts at 0"), PWRadar::EaseOut(0.0f), 0.0f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarReducedMotionTest, "PerfectWorld.AttributeRadar.ReducedMotionLandsAtOnceAndNothingMoves",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarReducedMotionTest::RunTest(const FString& Parameters)
{
    using namespace PWAttributeRadarTest;
    PWRadar::FMotion Motion;
    Motion.Snap({0.2f, 0.4f}, {100, 200});
    Motion.Retarget({0.7f, 0.1f}, {350, 50}, true);
    TestFalse(TEXT("no morph under reduced motion"), Motion.IsMorphing());
    TestEqual(TEXT("the new shape at once (0)"), Motion.Displayed(0), 0.7f, 0.0001f);
    TestEqual(TEXT("the new shape at once (1)"), Motion.Displayed(1), 0.1f, 0.0001f);
    TestTrue(TEXT("the highlight is still given"), Motion.Signal(0) == PWRadar::EAxisSignal::Rose && Motion.Signal(1) == PWRadar::EAxisSignal::Fell);
    Motion.Advance(0.6f);
    TestEqual(TEXT("held steady, not faded"), Motion.SignalStrength(0), 1.0f);
    Motion.Advance(1.0f);
    TestTrue(TEXT("and removed when its time is up"), Motion.Signal(0) == PWRadar::EAxisSignal::None);
    Motion.Reject(true);
    for (int32 Step = 0; Step < 10; ++Step)
    {
        Motion.Advance(0.02f);
        TestEqual(TEXT("a refusal never shakes"), Motion.ShakeOffset(), 0.0f);
    }
    TestEqual(TEXT("but it is flashed steadily"), Motion.RejectFlash(), 1.0f);
    Motion.Advance(1.0f);
    TestEqual(TEXT("until it ends"), Motion.RejectFlash(), 0.0f);

    // The same through the widget: the player's own setting decides.
    FPgScene Scene;
    if (!TestNotNull(TEXT("creator"), Scene.Creator)) return false;
    Scene.Creator->ApplyBalancedScholarPreset();
    const TSharedRef<FPWCreationModel> Model = MakeShared<FPWCreationModel>(Scene.Creator);
    for (const bool bReduced : {true, false})
    {
        FPgMotionScope Scope(bReduced);
        TestTrue(TEXT("restore"), Model->Edit([](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.ApplyBalancedScholarPreset(); }));
        const TSharedRef<SPWTraitWindow> Radar = SNew(SPWTraitWindow, Model);
        // Lower the first trait that holds any points; its domain's axis must fall.
        FName Lowered, LoweredGroup;
        for (const FPWTraitView& Trait : Model->Traits)
            if (Trait.Rank > 0) { Lowered = Trait.Id; LoweredGroup = Trait.Group; break; }
        if (!TestFalse(TEXT("the preset gives some trait a rank"), Lowered.IsNone())) return false;
        const int32 Axis = PgAxisOf(Radar->GetSnapshot(), *LoweredGroup.ToString());
        if (!TestTrue(TEXT("its domain has an axis"), Axis != INDEX_NONE)) return false;
        const float Before = Radar->GetMotion().Displayed(Axis);
        TestTrue(TEXT("lower the trait to rank 0"), Model->Edit([Lowered](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetTraitRank(Lowered, 0); }));
        Radar->Sync();
        const float Target = Radar->GetMotion().Target(Axis);
        TestTrue(TEXT("the target fell"), Target < Before);
        if (bReduced) TestEqual(TEXT("reduced motion: displayed at the target at once"), Radar->GetMotion().Displayed(Axis), Target, 0.0001f);
        else
        {
            TestEqual(TEXT("normal motion: still at the old shape"), Radar->GetMotion().Displayed(Axis), Before, 0.0001f);
            Radar->Advance(0.2f);
            TestEqual(TEXT("normal motion: lands after 200 ms"), Radar->GetMotion().Displayed(Axis), Target, 0.0001f);
        }
        TestTrue(TEXT("the domain that fell is marked either way"), Radar->GetMotion().Signal(Axis) == PWRadar::EAxisSignal::Fell);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarRejectionTest, "PerfectWorld.AttributeRadar.ARefusedEditShakesTheBudgetAndMovesNothing",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarRejectionTest::RunTest(const FString& Parameters)
{
    using namespace PWAttributeRadarTest;
    FPgMotionScope Scope(false);
    FPgScene Scene;
    if (!TestNotNull(TEXT("creator"), Scene.Creator)) return false;
    Scene.Creator->ApplyBalancedScholarPreset();
    const TSharedRef<FPWCreationModel> Model = MakeShared<FPWCreationModel>(Scene.Creator);
    const TSharedRef<SPWTraitWindow> Radar = SNew(SPWTraitWindow, Model);
    const PWRadar::FSnapshot Before = Radar->GetSnapshot();
    const int32 Serial = Model->RejectionSerial;

    // Every point is spent, so raising a trait that has room to rise is refused by the core's own ledger.
    bool bRefused = false;
    for (const FPWTraitView& Trait : Model->Traits)
    {
        if (Trait.Rank >= PerfectWorld::MaxRank - 1) continue;
        const FName Id = Trait.Id;
        bRefused = !Model->Edit([Id](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetTraitRank(Id, PerfectWorld::MaxRank); });
        if (bRefused) break;
    }
    TestTrue(TEXT("the core refuses an edit it cannot afford"), bRefused);
    TestEqual(TEXT("the refusal is counted once"), Model->RejectionSerial, Serial + 1);
    Radar->Sync();
    TestTrue(TEXT("nothing moved"), Radar->GetSnapshot().SameValues(Before));
    TestFalse(TEXT("and the light does not move"), Radar->GetMotion().IsMorphing());
    TestTrue(TEXT("the budget shakes and flashes"), Radar->GetMotion().RejectFlash() > 0.9f);
    Radar->Advance(0.04f);
    TestTrue(TEXT("sideways"), FMath::Abs(Radar->GetShakeOffset()) > 0.0f);
    Radar->Advance(1.0f);
    TestEqual(TEXT("it comes to rest"), Radar->GetShakeOffset(), 0.0f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarFitTest, "PerfectWorld.AttributeRadar.FitsAtEveryWindowAndScale",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarFitTest::RunTest(const FString& Parameters)
{
    using namespace PWAttributeRadarTest;
    for (const FPgSize& Window : PgSizes)
    {
        // The page is the window less the flow's own margins: 88 on each side when wide, at most 56 when narrow.
        const bool bNarrow = Window.Width < 1440.0f;
        const float PageWidth = Window.Width - (bNarrow ? 112.0f : 176.0f);
        const FString Name = FString::Printf(TEXT("%.0fx%.0f"), Window.Width, Window.Height);
        const float Width = PWRadar::WindowWidth(PageWidth, bNarrow), Height = Width * PWRadar::WindowBox.Y / PWRadar::WindowBox.X;
        TestTrue(*(Name + TEXT(": the window leaves room beside it")), Width <= PageWidth * 0.5f);
        TestTrue(*(Name + TEXT(": it stays readable")), Width >= 220.0f);
        TestTrue(*(Name + TEXT(": and does not take over the screen")), Height <= Window.Height * 0.6f);
        // Seven panes to hit with a pointer: the narrowest place of a pane where the icon stands.
        TestTrue(*(Name + TEXT(": a pane is wide enough to click")), Width / PWRadar::WindowBox.X * 154.0f * FMath::DegreesToRadians(180.0f / 7.0f) >= 30.0f);
    }

    FPgScene Scene;
    if (!TestNotNull(TEXT("creator"), Scene.Creator)) return false;
    Scene.Creator->ApplyBalancedScholarPreset();
    const TSharedRef<FPWCreationModel> Model = MakeShared<FPWCreationModel>(Scene.Creator);
    float Available = 440.0f;
    FName Picked;
    const TSharedRef<SPWTraitWindow> Radar = SNew(SPWTraitWindow, Model).Width_Lambda([&Available]() { return Available; })
        .Selected_Lambda([&Picked]() { return Picked; })
        .OnPick(FPWTraitGroupDelegate::CreateLambda([&Picked](const FName Id) { Picked = Id; }));
    for (const float Room : {440.0f, 330.0f, 220.0f})
    {
        Available = Room;
        const FVector2D Desired = Radar->ComputeDesiredSize(1.0f);
        TestEqual(TEXT("the window is as wide as its place"), static_cast<float>(Desired.X), Room, 0.01f);
        TestEqual(TEXT("and keeps its shape"), static_cast<float>(Desired.X / Desired.Y), PWRadar::WindowBox.X / PWRadar::WindowBox.Y, 0.01f);
    }

    // It is one focus stop: the arrows walk the panes and Enter opens the one they stand on.
    TestTrue(TEXT("the window takes focus"), Radar->SupportsKeyboardFocus());
    const FKeyEvent Enter(EKeys::Enter, FModifierKeysState(), 0, false, 0, 0);
    Radar->OnKeyDown(FGeometry(), Enter);
    TestTrue(TEXT("Enter opens the first pane"), Picked == Radar->GetSnapshot().Axes[0].Id);
    const FNavigationReply Right = Radar->OnNavigation(FGeometry(), FNavigationEvent(FModifierKeysState(), 0, EUINavigation::Right, ENavigationGenesis::Keyboard));
    if (TestTrue(TEXT("Right stays in the window"), Right.GetBoundaryRule() == EUINavigationRule::Custom)) Right.GetFocusDelegate().Execute(EUINavigation::Right);
    TestEqual(TEXT("on the next pane"), Radar->GetFocusPane(), 1);
    Radar->OnKeyDown(FGeometry(), Enter);
    TestTrue(TEXT("which Enter opens"), Picked == Radar->GetSnapshot().Axes[1].Id);
    const FNavigationReply Down = Radar->OnNavigation(FGeometry(), FNavigationEvent(FModifierKeysState(), 0, EUINavigation::Down, ENavigationGenesis::Keyboard));
    TestTrue(TEXT("Down leaves it"), Down.GetBoundaryRule() != EUINavigationRule::Custom);

    // Without a use it is only a picture, as in the drawer of starting backgrounds, and shows what it is given.
    PWRadar::FSnapshot Given = PWRadar::ReadSnapshot(*Model);
    Given.Axes[0].Points = 17;
    const TSharedRef<SPWTraitWindow> Shown = SNew(SPWTraitWindow, Model).Fixed(Given);
    TestFalse(TEXT("a picture takes no focus"), Shown->SupportsKeyboardFocus());
    TestTrue(TEXT("and is invisible to hit tests"), Shown->GetVisibility() == EVisibility::HitTestInvisible);
    Shown->Sync();
    TestEqual(TEXT("and does not follow the live points"), Shown->GetSnapshot().Axes[0].Points, 17);
    TestTrue(TEXT("a screen reader is told every domain and the points left"),
             Radar->GetSummaryText().ToString().Contains(TEXT("points remaining")) && Radar->GetSummaryText().ToString().Contains(TEXT("Physical")));

    // A preview carries the core's totals for each group, so the drawer's window is the core's answer too.
    const FPWAllocationPreview Preview = Scene.Creator->PreviewClearAllocation();
    TestEqual(TEXT("a preview has a total for each group"), Preview.GroupPoints.Num(), static_cast<int32>(PerfectWorld::TraitGroupCount));
    for (const int32 Points : Preview.GroupPoints) TestEqual(TEXT("cleared"), Points, 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPgRadarPageTest, "PerfectWorld.AttributeRadar.TheTraitsPageHostsTheWindowAtEverySize",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPgRadarPageTest::RunTest(const FString& Parameters)
{
    using namespace PWAttributeRadarTest;
    FPgScene Scene;
    if (!TestNotNull(TEXT("creator"), Scene.Creator)) return false;
    Scene.Creator->ApplyBalancedScholarPreset();
    for (const bool bNarrow : {false, true})
    {
        const TSharedRef<FPWCreationModel> Model = MakeShared<FPWCreationModel>(Scene.Creator);
        const TSharedRef<SPWTraitsPage> Page = SNew(SPWTraitsPage, Model).NarrowLayout(bNarrow);
        Page->SlatePrepass(1.0f);
        TestEqual(*FString::Printf(TEXT("narrow=%d: one window is on the page"), bNarrow ? 1 : 0), PgCountType(Page, TEXT("SPWTraitWindow")), 1);
        TestTrue(*FString::Printf(TEXT("narrow=%d: and there are rank selectors to focus"), bNarrow ? 1 : 0), PgCountType(Page, TEXT("SPWRankSelector")) > 0);
    }
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING
