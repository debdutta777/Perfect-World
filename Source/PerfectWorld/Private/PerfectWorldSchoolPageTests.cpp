// The school page of New Life, under "PerfectWorld.SchoolPage". The widgets are the real ones built without a window, and every
// expected answer is asked of the portable core again rather than written here.

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING

#include "CampusPlan.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldContentSubsystem.h"
#include "PerfectWorldPlayerCharacter.h"
#include "PerfectWorldSchoolSamples.h"
#include "SchoolAdmissions.h"
#include "UI/PWCreationModel.h"
#include "UI/PWDelegates.h"
#include "UI/PWQuestText.h"
#include "UI/PWSchoolWords.h"
#include "UI/SPWCampusPlan.h"
#include "UI/SPWCreationFlow.h"
#include "UI/SPWSchoolPage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SWidgetSwitcher.h"
#include "Widgets/Text/STextBlock.h"

namespace PWCreationPause
{
void SetCreationSpaceForTest(float Width, float Height);
}

namespace PWSchoolPageTest
{
const FName StNabapara(TEXT("institution.nabapara_vidyalaya"));
const FName StLalkuthi(TEXT("institution.lalkuthi_government"));
const FName StPurbasha(TEXT("institution.purbasha_sports"));
const FName StRajhansa(TEXT("institution.rajhansa_house"));
const FName StJonaki(TEXT("institution.jonaki_vidyapith"));

struct FStScene
{
    UWorld* World = nullptr;
    UGameInstance* Instance = nullptr;
    UPerfectWorldCharacterCreatorSubsystem* Creator = nullptr;

    FStScene()
    {
        World = UWorld::CreateWorld(EWorldType::Game, false);
        Instance = NewObject<UGameInstance>();
        Instance->AddToRoot();
        Instance->Init();
        World->SetGameInstance(Instance);
        Creator = Instance->GetSubsystem<UPerfectWorldCharacterCreatorSubsystem>();
        Creator->BeginNewCreation();
    }
    ~FStScene()
    {
        PWCreationPause::SetCreationSpaceForTest(0.0f, 0.0f);
        World->DestroyWorld(false);
        Instance->Shutdown();
        Instance->RemoveFromRoot();
    }
    FStScene(const FStScene&) = delete;
    const PerfectWorld::ContentDb* Content() const { return Instance->GetSubsystem<UPWContentSubsystem>()->GetDb(); }
};

void StWalk(const TSharedRef<SWidget>& Widget, const bool bShownAbove, const TFunctionRef<void(const TSharedRef<SWidget>&, bool)>& Visit)
{
    const bool bShown = bShownAbove && Widget->GetVisibility().IsVisible();
    Visit(Widget, bShown);
    if (Widget->GetTypeAsString() == TEXT("SWidgetSwitcher"))
    {
        if (const TSharedPtr<SWidget> Active = StaticCastSharedRef<SWidgetSwitcher>(Widget)->GetActiveWidget()) StWalk(Active.ToSharedRef(), bShown, Visit);
        return;
    }
    FChildren* Children = Widget->GetChildren();
    for (int32 Index = 0; Children != nullptr && Index < Children->Num(); ++Index) StWalk(Children->GetChildAt(Index), bShown, Visit);
}

TArray<FString> StTexts(const TSharedRef<SWidget>& Root)
{
    TArray<FString> Texts;
    StWalk(Root, true, [&Texts](const TSharedRef<SWidget>& Widget, const bool bShown)
    {
        if (!bShown || Widget->GetTypeAsString() != TEXT("STextBlock")) return;
        const FString Text = StaticCastSharedRef<STextBlock>(Widget)->GetText().ToString();
        if (!Text.IsEmpty()) Texts.Add(Text);
    });
    return Texts;
}

/** The shown button whose own first words are these. */
TSharedPtr<SButton> StButton(const TSharedRef<SWidget>& Root, const FString& Label)
{
    TSharedPtr<SButton> Found;
    StWalk(Root, true, [&Found, &Label](const TSharedRef<SWidget>& Widget, const bool bShown)
    {
        if (Found.IsValid() || !bShown || Widget->GetTypeAsString() != TEXT("SButton")) return;
        const TArray<FString> Own = StTexts(Widget);
        if (Own.Num() > 0 && Own[0] == Label) Found = StaticCastSharedRef<SButton>(Widget);
    });
    return Found;
}

bool StPress(const TSharedRef<SWidget>& Root, const FString& Label)
{
    const TSharedPtr<SButton> Button = StButton(Root, Label);
    if (!Button.IsValid() || !Button->IsEnabled()) return false;
    Button->SimulateClick();
    Root->SlatePrepass(1.0f);
    return true;
}

bool StSays(const TSharedRef<SWidget>& Root, const FString& Part)
{
    return StTexts(Root).ContainsByPredicate([&Part](const FString& Text) { return Text.Contains(Part); });
}

/** A flow standing on the school page for this character. */
TSharedRef<SPWCreationFlow> StFlow(const FStScene& Scene, const int32 Step = static_cast<int32>(PWUI::ECreationStep::School))
{
    const TSharedRef<SPWCreationFlow> Flow = SNew(SPWCreationFlow, Scene.Creator).InitialStep(Step);
    Flow->SlatePrepass(1.0f);
    return Flow;
}
} // namespace PWSchoolPageTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStAnswersTest, "PerfectWorld.SchoolPage.EveryAnswerIsTheCoresOwn", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FStAnswersTest::RunTest(const FString& Parameters)
{
    using namespace PWSchoolPageTest;
    FStScene Scene;
    if (!TestNotNull(TEXT("content"), Scene.Content())) return false;
    const PerfectWorld::SchoolCatalogueResult Schools = PerfectWorld::LoadSchoolCatalogue(*Scene.Content());
    if (!TestTrue(TEXT("the core reads the schools"), Schools.Ok())) return false;

    TArray<int32> OpenCounts;
    for (const PWSchoolSamples::FCharacter& Who : {PWSchoolSamples::CareHome(), PWSchoolSamples::Wealthy(), PWSchoolSamples::Scholar(), PWSchoolSamples::Athlete()})
    {
        const FString Name(Who.Name);
        if (!TestTrue(*(Name + TEXT(": spends exactly 1,000 points")), PWSchoolSamples::Become(*Scene.Creator, Who))) continue;
        const FPWSchoolChoiceView View = Scene.Creator->GetSchoolChoice();
        TestEqual(*(Name + TEXT(": twelve schools")), View.Schools.Num(), 12);
        PerfectWorld::SchoolApplicant Applicant;
        Applicant.HouseholdRank = View.HouseholdRank;
        Applicant.Marks = View.Marks.Value;
        Applicant.Physical = View.Physical.Value;
        Applicant.Technical = View.Technical.Value;
        Applicant.Creative = View.Creative.Value;
        int32 Sum = 0;
        for (const FPWSchoolFigurePart& Part : View.Marks.Parts) Sum += Part.Points;
        TestEqual(*(Name + TEXT(": the parts of the marks add up")), Sum, View.Marks.Value);
        int32 Open = 0;
        for (const FPWSchoolView& School : View.Schools)
        {
            const FString At = Name + TEXT(", ") + School.Name.ToString();
            const PerfectWorld::SchoolProfile* Profile = Schools.Catalogue.Find(TCHAR_TO_UTF8(*School.Id.ToString()));
            if (!TestTrue(*(At + TEXT(": is in the core's list")), Profile != nullptr)) continue;
            const PerfectWorld::SchoolAdmission Answer = PerfectWorld::AssessSchoolAdmission(Schools.Catalogue, *Profile, Applicant);
            TestEqual(*(At + TEXT(": the same decision")), static_cast<int32>(School.State), static_cast<int32>(Answer.Decision));
            TestTrue(*(At + TEXT(": the same reasons")), School.Missing.Num() == static_cast<int32>(Answer.Missing.size()) && (School.State == EPWSchoolState::Closed) == !School.Missing.IsEmpty());
            if (Answer.IsAdmitted()) TestEqual(*(At + TEXT(": the same cost")), School.MonthlyRupees, Answer.MonthlyRupees);
            Open += School.State != EPWSchoolState::Closed ? 1 : 0;
            for (const FText& Text : {School.TypeName, School.Area, School.Character, School.TravelBy, School.UniformText}) TestFalse(*(At + TEXT(": no empty words")), Text.IsEmpty());
            TestTrue(*(At + TEXT(": strengths, drawbacks and ways in")), School.Strengths.Num() >= 2 && School.Drawbacks.Num() >= 1 && School.Routes.Num() >= 1);
            const TSharedPtr<const PerfectWorld::CampusPlan> Plan = Scene.Creator->GetSchoolCampus(School.Id);
            if (TestTrue(*(At + TEXT(": a campus")), Plan.IsValid()))
                TestTrue(*(At + TEXT(": with its numbered places and its rooms")), PWCampus::Marks(*Plan).Num() >= 6 && PWSchoolWords::Facilities(*Plan).Num() >= 12);
        }
        TestTrue(*(Name + TEXT(": always at least three schools to choose from")), Open >= 3);
        OpenCounts.Add(Open);
    }
    AddInfo(FString::Printf(TEXT("open: care home %d, rich %d, scholar %d, athlete %d"), OpenCounts[0], OpenCounts[1], OpenCounts[2], OpenCounts[3]));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStPageTest, "PerfectWorld.SchoolPage.ShowsTwelveSchoolsAndOneInFullAtEverySize", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FStPageTest::RunTest(const FString& Parameters)
{
    using namespace PWSchoolPageTest;
    FStScene Scene;
    if (!TestTrue(TEXT("care home"), PWSchoolSamples::Become(*Scene.Creator, PWSchoolSamples::CareHome()))) return false;
    const FPWSchoolChoiceView View = Scene.Creator->GetSchoolChoice();
    for (const FVector2D& Size : {FVector2D(1920, 1080), FVector2D(1280, 720), FVector2D(1232, 688), FVector2D(853, 480)})
    {
        const FString Name = FString::Printf(TEXT("%.0fx%.0f"), Size.X, Size.Y);
        PWCreationPause::SetCreationSpaceForTest(static_cast<float>(Size.X), static_cast<float>(Size.Y));
        const TSharedRef<SPWCreationFlow> Flow = StFlow(Scene);
        for (const FPWSchoolView& School : View.Schools) TestTrue(*(Name + TEXT(": a card for ") + School.Name.ToString()), StButton(Flow, School.Name.ToString()).IsValid());
        TestTrue(*(Name + TEXT(": the marks and the money are on the page")), StSays(Flow, FString::FromInt(View.Marks.Value)) && StSays(Flow, TEXT("Class X marks")) && StSays(Flow, TEXT("None")));

        // The wide cards also say what each school is best known for, and how far it is.
        if (Size.X >= 1440.0)
            for (const FPWSchoolView& School : View.Schools)
                if (const TSharedPtr<SButton> Card = StButton(Flow, School.Name.ToString()))
                    TestTrue(*(Name + TEXT(": the card of ") + School.Name.ToString() + TEXT(" says more than its name")),
                             StSays(Card.ToSharedRef(), School.Strengths[0].ToString()) && StSays(Card.ToSharedRef(), PWSchoolWords::Minutes(School.TravelMinutes).ToString()));

        // A closed school is described with its reasons and offers nothing to press.
        const FPWSchoolView* Closed = View.Find(StLalkuthi);
        TestTrue(*(Name + TEXT(": Lalkuthi can be looked at")), Closed != nullptr && StPress(Flow, Closed->Name.ToString()));
        TestTrue(*(Name + TEXT(": it says why not")), StSays(Flow, PWSchoolWords::NeedText(Closed->Missing[0]).ToString()) && !StButton(Flow, TEXT("Choose this school")).IsValid());
        TestEqual(*(Name + TEXT(": looking changes nothing")), Scene.Creator->GetChosenSchoolId(), StNabapara);
        TestTrue(*(Name + TEXT(": strengths, day, campus, uniform")), StSays(Flow, Closed->Strengths[0].ToString()) && StSays(Flow, Closed->Drawbacks[0].ToString())
                 && StSays(Flow, TEXT("of homework")) && StSays(Flow, TEXT("hectares")) && StSays(Flow, Closed->UniformText.ToString()));
        TestTrue(*(Name + TEXT(": and says where school days are played for now")), StSays(Flow, PWSchoolWords::SiteNote(*Closed).ToString()) && StSays(Flow, TEXT("Nabapara campus")));
        for (const FPWSchoolView& School : View.Schools)
            if (!School.bOwnCampus && !School.bCanVisit)
                TestTrue(*(School.Name.ToString() + TEXT(" is said not to be built")), PWSchoolWords::SiteNote(School).ToString().Contains(TEXT("not built in the game yet")));

        // The filters keep what they say.
        int32 Open = 0;
        for (const FPWSchoolView& School : View.Schools) Open += School.State != EPWSchoolState::Closed ? 1 : 0;
        TestTrue(*(Name + TEXT(": the filter")), StPress(Flow, TEXT("Open to you")));
        int32 Cards = 0;
        for (const FPWSchoolView& School : View.Schools) Cards += StButton(Flow, School.Name.ToString()).IsValid() ? 1 : 0;
        TestEqual(*(Name + TEXT(": only the open schools are left")), Cards, Open);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStChoiceTest, "PerfectWorld.SchoolPage.AChoiceIsKeptAndSaysSoWhenItCloses", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FStChoiceTest::RunTest(const FString& Parameters)
{
    using namespace PWSchoolPageTest;
    FStScene Scene;
    PWCreationPause::SetCreationSpaceForTest(1920.0f, 1080.0f);
    TestEqual(TEXT("a new life belongs to Nabapara Vidyalaya"), Scene.Creator->GetChosenSchoolId(), StNabapara);
    TestTrue(TEXT("rich"), PWSchoolSamples::Become(*Scene.Creator, PWSchoolSamples::Wealthy()));
    const FString Rajhansa = Scene.Creator->GetSchoolChoice().Find(StRajhansa)->Name.ToString();
    const TSharedRef<SPWCreationFlow> Flow = StFlow(Scene);
    TestTrue(TEXT("one press on an open school's card chooses it"), StPress(Flow, Rajhansa) && Scene.Creator->GetChosenSchoolId() == StRajhansa);
    TestTrue(TEXT("and the page says it is yours"), StSays(Flow, TEXT("Your school: ") + Rajhansa));
    TestTrue(TEXT("the summary is ready with its name"), Scene.Creator->GetCreationSummary().bReadyToStart && Scene.Creator->GetCreationSummary().SchoolName.ToString() == Rajhansa);
    TestTrue(TEXT("the identity card carries it"), StPress(Flow, TEXT("Next: Identity")) && StSays(Flow, Rajhansa));

    // The traits change later: the choice stays, every page says it, and the life cannot begin until it is settled.
    TestTrue(TEXT("care home"), PWSchoolSamples::Become(*Scene.Creator, PWSchoolSamples::CareHome()));
    const FPWCreationSummary Lost = Scene.Creator->GetCreationSummary();
    TestEqual(TEXT("the choice is not changed for the player"), Scene.Creator->GetChosenSchoolId(), StRajhansa);
    const FPWSchoolChoiceView Now = Scene.Creator->GetSchoolChoice();
    if (!TestTrue(TEXT("the core has a reason"), !Now.Find(StRajhansa)->Missing.IsEmpty())) return false;
    TestTrue(TEXT("the problem names the school and every reason"), Lost.SchoolProblem.ToString().Contains(Rajhansa));
    for (const FPWSchoolNeedView& Gap : Now.Find(StRajhansa)->Missing) TestTrue(TEXT("a reason"), Lost.SchoolProblem.ToString().Contains(PWSchoolWords::NeedText(Gap).ToString()));
    TestTrue(TEXT("the life cannot start"), !Lost.bReadyToStart && Lost.BlockingMessage.EqualTo(Lost.SchoolProblem) && !Scene.Creator->StartLife() && !Scene.Creator->HasLifeStarted());
    TestTrue(TEXT("the footer says so on the next page"), StPress(Flow, TEXT("Next: Stream")) && StSays(Flow, TEXT("no longer open to you")));
    StPress(Flow, TEXT("Next: Review"));
    const TSharedPtr<SButton> Start = StButton(Flow, TEXT("Start Life"));
    TestTrue(TEXT("Start Life is off on the review, which says why"), Start.IsValid() && !Start->IsEnabled() && StSays(Flow, TEXT("no longer open to you")));

    const TSharedRef<SPWCreationFlow> Again = StFlow(Scene);
    TestTrue(TEXT("the school page says it at the top"), StSays(Again, TEXT("no longer open to you")) && StSays(Again, TEXT("Your choice until now")));
    TestTrue(TEXT("and shows the open ones on request"), StPress(Again, TEXT("Show schools open to you")) && !StButton(Again, Rajhansa).IsValid());
    const FString Jonaki = Scene.Creator->GetSchoolChoice().Find(StJonaki)->Name.ToString();
    TestTrue(TEXT("another school settles it"), StPress(Again, Jonaki) && Scene.Creator->GetCreationSummary().bReadyToStart && !StSays(Again, TEXT("no longer open to you")));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStWalkTest, "PerfectWorld.SchoolPage.CardsAndTheirButtonFollowTheScreen", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FStWalkTest::RunTest(const FString& Parameters)
{
    using namespace PWSchoolPageTest;
    FStScene Scene;
    TestTrue(TEXT("athlete"), PWSchoolSamples::Become(*Scene.Creator, PWSchoolSamples::Athlete()));
    const TSharedRef<FPWCreationModel> Model = MakeShared<FPWCreationModel>(Scene.Creator);
    for (const double Width : {1920.0, 1280.0, 853.0})
    {
        const FString Name = FString::Printf(TEXT("%.0f wide"), Width);
        const TSharedRef<SPWSchoolPage> Page = SNew(SPWSchoolPage, Model).FlowSize(FVector2D(Width, 700.0));
        Page->LookAt(StPurbasha);
        Page->SlatePrepass(1.0f);
        TArray<FString> Order;
        StWalk(Page, true, [&Order](const TSharedRef<SWidget>& Widget, const bool bShown)
        {
            if (bShown && Widget->GetTypeAsString() == TEXT("SButton") && Widget->IsEnabled() && Widget->SupportsKeyboardFocus()) Order.Add(StTexts(Widget)[0]);
        });
        TArray<FString> Wanted = {TEXT("All schools"), TEXT("Open to you"), TEXT("With a scholarship"), TEXT("Government"), TEXT("Private")};
        for (const FPWSchoolView& School : Model->SchoolChoice.Schools) Wanted.Add(School.Name.ToString());
        Wanted.Add(TEXT("Choose this school"));
        TestTrue(*(Name + TEXT(": filters, then the schools in order, then the school's button")), Order == Wanted);
        TestTrue(*(Name + TEXT(": the button chooses")), StPress(Page, TEXT("Choose this school")) && Scene.Creator->GetChosenSchoolId() == StPurbasha && !StButton(Page, TEXT("Choose this school")).IsValid());
        const FPWSchoolView* Chosen = Model->SchoolChoice.Selected();
        TestTrue(*(Name + TEXT(": a screen reader hears that it is selected")), Chosen != nullptr && PWSchoolWords::Narration(*Chosen).ToString().EndsWith(TEXT("Your school, selected")));
        TestTrue(TEXT("back to the first school"), Scene.Creator->ChooseSchool(StNabapara));
        Model->Refresh();
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStLifeTest, "PerfectWorld.SchoolPage.TheLifeItsNameAndUniformFollowTheSchool", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FStLifeTest::RunTest(const FString& Parameters)
{
    using namespace PWSchoolPageTest;
    FStScene Scene;
    TestTrue(TEXT("athlete"), PWSchoolSamples::Become(*Scene.Creator, PWSchoolSamples::Athlete()));
    TestFalse(TEXT("a school that is not in the list is refused"), Scene.Creator->ChooseSchool(FName(TEXT("institution.nowhere"))));
    TestFalse(TEXT("so is one that does not admit the character"), Scene.Creator->ChooseSchool(StLalkuthi));
    TestTrue(TEXT("with a reason"), Scene.Creator->GetLastError() == EPWCreationError::SchoolNotAdmitted && !Scene.Creator->GetLastErrorMessage().IsEmpty());
    TestTrue(TEXT("Purbasha"), Scene.Creator->ChooseSchool(StPurbasha));
    TestTrue(TEXT("the life starts there"), Scene.Creator->StartLife() && Scene.Creator->HasLifeStarted());
    FPWSchoolView School;
    if (!TestTrue(TEXT("and belongs there"), Scene.Creator->GetChosenSchool(School) && School.Id == StPurbasha)) return false;
    TestTrue(TEXT("the stream page's sample day names it"), Scene.Creator->GetSchoolStreams()[0].SampleDayCaption.ToString().Contains(School.Name.ToString()));
    TestTrue(TEXT("every school has its own two colours of cloth"), School.UniformMain != School.UniformSecond);

    // The quest window names the player's school where it named the neighbourhood's.
    const FPWQuestModel Quests = PWQuest::ReadModel(Scene.World);
    bool bNamed = false;
    for (const FPWQuestSectionModel& Section : Quests.Sections)
        for (const FPWQuestRow& Row : Section.Rows)
        {
            TestFalse(*(TEXT("no row sends a Purbasha pupil to another school: ") + Row.Id), Row.Where.ToString() == TEXT("Nabapara Vidyalaya"));
            bNamed |= Row.Where.ToString().StartsWith(School.Name.ToString());
        }
    TestTrue(TEXT("the first day's school row names it"), !Quests.bAvailable || bNamed);
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING
