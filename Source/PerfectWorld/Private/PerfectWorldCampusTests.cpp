#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "PerfectWorldCampusDevices.h"
#include "PerfectWorldPlaceLife.h"
#include "PerfectWorldPlaceMood.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCampusLiftTest, "PerfectWorld.Campus.LiftArrivesSoftly", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FPWCampusLiftTest::RunTest(const FString&)
{
    for (const double Step : {1.0 / 120.0, 1.0 / 60.0, 1.0 / 20.0})
    {
        for (const double Goal : {400.0, 3200.0, -2800.0})
        {
            double Z = 0.0, Velocity = 0.0, Fastest = 0.0, Hardest = 0.0;
            int32 Count = 0;
            for (; Z != Goal && Count < 4000; ++Count)
            {
                const double Before = Velocity, Was = Z;
                Z = PWCampus::Ride(Z, Goal, Velocity, Step);
                Fastest = FMath::Max(Fastest, FMath::Abs(Velocity));
                if (Z != Goal)
                {
                    Hardest = FMath::Max(Hardest, FMath::Abs(Velocity - Before) / Step);
                }
                TestTrue(TEXT("The disc never passes its floor"), (Goal - Z) * (Goal - Was) >= 0.0);
            }
            TestEqual(TEXT("It arrives exactly"), Z, Goal);
            TestTrue(TEXT("It takes less than half a minute"), Count * Step < 30.0);
            TestTrue(TEXT("It is no faster than four metres a second"), Fastest <= 400.0);
            TestTrue(TEXT("Nobody is thrown off his feet"), Hardest <= 700.0);
        }
    }
    const TArray<double> Stops = {30.0, 430.0, 830.0};
    TestEqual(TEXT("Nearest floor below"), PWCampus::NearestStop(Stops, -50.0), 0);
    TestEqual(TEXT("Nearest floor between"), PWCampus::NearestStop(Stops, 300.0), 1);
    TestEqual(TEXT("No floors, no stop"), PWCampus::NearestStop({}, 300.0), static_cast<int32>(INDEX_NONE));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCampusMoverTest, "PerfectWorld.Campus.MoversKeepToTheirPlace", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FPWCampusMoverTest::RunTest(const FString&)
{
    const FTransform Home(FRotator(0.0, 30.0, 0.0), FVector(1000.0, -500.0, 40.0), FVector(1.5));
    for (const TCHAR* const Name : {TEXT("spin"), TEXT("circle"), TEXT("line"), TEXT("bob")})
    {
        PWCampus::FMove Move;
        Move.Kind = PWCampus::KindOf(Name);
        Move.Radius = Move.Kind == PWCampus::EMove::Circle || Move.Kind == PWCampus::EMove::Line ? 340.0 : 0.0;
        Move.Speed = Move.Kind == PWCampus::EMove::Bob ? 5.0 : 115.0;
        Move.Lift = 14.0;
        Move.Phase = 0.3;
        for (int32 I = 0; I < 900; ++I)
        {
            const FTransform Now = PWCampus::PlaceAt(Home, Move, I * 0.37);
            TestTrue(FString::Printf(TEXT("%s stays within its way"), Name), FVector::Dist2D(Now.GetLocation(), Home.GetLocation()) <= Move.Radius + 0.1);
            TestTrue(FString::Printf(TEXT("%s rises no more than asked"), Name), FMath::Abs(Now.GetLocation().Z - Home.GetLocation().Z) <= Move.Lift + 0.01);
            TestTrue(FString::Printf(TEXT("%s keeps its size"), Name), Now.GetScale3D().Equals(Home.GetScale3D()));
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCampusPeopleTest, "PerfectWorld.Campus.PlanOfPeopleIsRead", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FPWCampusPeopleTest::RunTest(const FString&)
{
    PWPlaceLife::FPlan Plan;
    TestTrue(TEXT("A plan with kinds and floors is read"), PWPlaceLife::Read(TEXT("walk deck 0 0 0 300 0 0 300 400 0\nway deck 430 pupil\nstay guard stand 10 20 0 90\nstay pupil sit 5 6 430 -30\nstand 1 2 3"), Plan));
    TestEqual(TEXT("One way"), Plan.Walks.Num(), 1);
    if (Plan.Walks.Num() == 1)
    {
        TestEqual(TEXT("Its floor"), Plan.Walks[0].Z, 430.0);
        TestEqual(TEXT("Its people"), Plan.Walks[0].Kind, FString(TEXT("pupil")));
        TestEqual(TEXT("Its length"), Plan.Walks[0].Length(), 700.0);
    }
    TestEqual(TEXT("Three who stay"), Plan.Stays.Num(), 3);
    if (Plan.Stays.Num() == 3)
    {
        TestEqual(TEXT("The pupil sits"), Plan.Stays[1].Pose, FString(TEXT("sit")));
        TestEqual(TEXT("On the first floor"), Plan.Stays[1].At.Z, 430.0);
        TestTrue(TEXT("The old short line still works"), Plan.Stays[2].Kind.IsEmpty() && Plan.Stays[2].Yaw == 3.0);
    }
    PWPlaceLife::FPlan Hall;
    TestTrue(TEXT("A plan of a practice class is read"), PWPlaceLife::Read(TEXT("stay pupil train 100 200 20 45"), Hall));
    TestEqual(TEXT("One who trains"), Hall.Stays.Num(), 1);
    if (Hall.Stays.Num() == 1)
    {
        TestEqual(TEXT("On guard"), Hall.Stays[0].Pose, FString(TEXT("train")));
        TestEqual(TEXT("On the floor of the hall"), Hall.Stays[0].At.Z, 20.0);
    }
    PWPlaceLife::FPlan Wrong;
    TestFalse(TEXT("A floor for a way that is not there is refused"), PWPlaceLife::Read(TEXT("walk a 0 0 0 300 0 0\nway b 430 pupil"), Wrong));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCampusRoomsTest, "PerfectWorld.Campus.NearestRoomsStayDry", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FPWCampusRoomsTest::RunTest(const FString&)
{
    const TArray<FVector4> Rooms = {FVector4(0.0, 0.0, 100.0, 100.0), FVector4(1000.0, 0.0, 100.0, 100.0), FVector4(2000.0, 0.0, 900.0, 100.0), FVector4(9000.0, 0.0, 100.0, 100.0), FVector4(0.0, 5000.0, 100.0, 100.0)};
    const TArray<FVector4> Near = PWPlaceMood::NearestRooms(Rooms, 0.0, FVector(1060.0, 0.0, 0.0), 2);
    TestEqual(TEXT("As many as asked"), Near.Num(), 2);
    if (Near.Num() == 2)
    {
        TestEqual(TEXT("The room one stands in comes first"), Near[0].X, 1000.0);
        TestEqual(TEXT("Then the one with the nearest wall, not the nearest middle"), Near[1].X, 2000.0);
    }
    TestEqual(TEXT("Fewer rooms than asked"), PWPlaceMood::NearestRooms({Rooms[0]}, 0.0, FVector::ZeroVector, 4).Num(), 1);
    return true;
}

#endif
