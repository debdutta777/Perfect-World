#include "PerfectWorldAcceptanceSubsystem.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "PerfectWorldDoorActor.h"
#include "PerfectWorldInteractionComponent.h"
#include "PerfectWorldLaneHomeDress.h"
#include "PerfectWorldLaneHomeFurniture.h"

// home_rooms: every room a player can enter in the two opening homes. The real pawn walks from its bed through each room, opens the
// doors with the interact call, goes out of the front door and comes back in the evening; every stop is photographed. The four
// household ranks of the family home are shown at the end by the picture-only override pw.Home.Tier. Start as home_look.
namespace PWAcceptance
{
FStepDef MakeSwitchOriginStep(); // PerfectWorldAcceptanceOrigins.cpp
}

namespace
{
using PWAcceptance::FStepDef;
using PWAcceptance::FStepOutcome;
using PWAcceptance::FStepRuntime;

APWDoorActor* HrDoor(UWorld* World, const FName Id)
{
    if (World != nullptr)
    {
        for (TActorIterator<APWDoorActor> It(World); It; ++It)
        {
            if (It->GetDoorId() == Id) { return *It; }
        }
    }
    return nullptr;
}

/** Writes the walk of one home in its own U, V. */
struct FHrWalk
{
    TArray<FStepDef>& Out;
    bool bCare;
    int32 Point = 0;

    PWLane::FLaneFrame Frame() const { return bCare ? PWLane::CareHomeFrame() : PWLane::FamilyHomeFrame(); }

    void Go(const double U, const double V, const double Tolerance = 22.0)
    {
        const FVector To = PWLane::HomeWorldPoint(Frame(), U, V, 0.0);
        Out.Add(PWAcceptance::MakeWalkStep(FString::Printf(TEXT("%s_go_%d"), bCare ? TEXT("care") : TEXT("family"), ++Point),
            [To](UPWAcceptanceSubsystem&, FVector& Target, FString&) { Target = To; return true; }, Tolerance, 20.0));
    }

    void Open(const TCHAR* DoorId)
    {
        const FName Id(DoorId);
        Out.Add(PWAcceptance::MakeInteractStep(FString::Printf(TEXT("open_%s_%d"), DoorId, ++Point),
            [Id](UPWAcceptanceSubsystem& Sub) -> AActor* { return HrDoor(Sub.GetPlayWorld(), Id); },
            [Id](UPWAcceptanceSubsystem& Sub, FString& Detail)
            {
                const APWDoorActor* const Door = HrDoor(Sub.GetPlayWorld(), Id);
                Detail = TEXT("the door stands open");
                return Door != nullptr && Door->IsOpen() && !Door->IsMoving();
            },
            [Id](UPWAcceptanceSubsystem& Sub)
            {
                const APWDoorActor* const Door = HrDoor(Sub.GetPlayWorld(), Id);
                return Door != nullptr && Door->IsOpen();
            }, 12.0));
    }

    void See(const TCHAR* Name, const double U, const double V, const double LookU, const double LookV, const double LookH)
    {
        PWAcceptance::AppendHomeLookView(Out, Name, U, V, LookU, LookV, LookH, bCare);
    }
};

/** Shows the family home as a household of this rank keeps it; 0 gives the picture back to the life's own rank. */
FStepDef HrTier(const FString& Name, const int32 Tier)
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = 12.0;
    Def.Run = [Tier](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        IConsoleVariable* const Var = IConsoleManager::Get().FindConsoleVariable(TEXT("pw.Home.Tier"));
        if (Var == nullptr) { return FStepOutcome::Pass(TEXT("this build has no household dressing")); }
        Var->Set(Tier);
        return Rt.Elapsed < 5.0 ? FStepOutcome::Wait() : FStepOutcome::Pass(FString::Printf(TEXT("rank %d"), Tier));
    };
    return Def;
}

void HrFamily(TArray<FStepDef>& Out)
{
    FHrWalk W{Out, false};
    W.Go(108.0, 500.0);
    W.Open(TEXT("door.nabapara.home_bedroom"));
    W.Go(196.0, 500.0);
    W.Go(198.0, 300.0);
    W.See(TEXT("family_living_1_table"), 170.0, 335.0, 440.0, 60.0, 95.0);
    W.See(TEXT("family_living_2_divan"), 440.0, 372.0, 120.0, 120.0, 80.0);
    W.See(TEXT("family_living_3_doors"), 235.0, 215.0, 520.0, 431.0, 120.0);
    Out.Add(PWAcceptance::MakeHomeFramesStep(TEXT("family_living_frame_time")));
    W.Go(440.0, 372.0);
    W.Open(TEXT("door.nabapara.home_kitchen"));
    W.Go(498.0, 372.0);
    W.Go(498.0, 520.0);
    W.See(TEXT("family_kitchen_1_counter"), 500.0, 560.0, 700.0, 760.0, 100.0);
    W.See(TEXT("family_kitchen_2_back"), 600.0, 820.0, 480.0, 480.0, 110.0);
    W.See(TEXT("family_kitchen_3_shelf_close"), 575.0, 720.0, 733.0, 690.0, 135.0);
    Out.Add(PWAcceptance::MakeHomeFramesStep(TEXT("family_kitchen_frame_time")));
    W.Go(560.0, 600.0);
    W.Go(498.0, 540.0);
    W.Go(498.0, 385.0);
    W.Go(560.0, 375.0);
    W.Go(630.0, 365.0);
    W.See(TEXT("family_entry_1_front_door"), 745.0, 345.0, 700.0, 25.0, 115.0);
    W.See(TEXT("family_entry_2_stair_corner"), 690.0, 330.0, 900.0, 100.0, 90.0);
    W.See(TEXT("family_entry_3_shoes_bag"), 780.0, 100.0, 640.0, 230.0, 85.0);
    W.Go(850.0, 345.0);
    W.Open(TEXT("door.nabapara.home_washroom"));
    W.Go(860.0, 375.0);
    W.Go(858.0, 520.0);
    W.See(TEXT("family_washroom_1"), 800.0, 560.0, 930.0, 800.0, 80.0);
    W.See(TEXT("family_washroom_2_basin"), 805.0, 720.0, 975.0, 555.0, 105.0);
    W.Go(858.0, 540.0);
    W.Go(860.0, 375.0);
    W.Go(745.0, 300.0);
    W.Go(712.0, 150.0);
    W.Open(TEXT("door.nabapara.home_front"));
    W.Go(690.0, 80.0);
    W.Go(690.0, -90.0);
    W.See(TEXT("family_outside_1_front"), 560.0, -330.0, 720.0, 0.0, 135.0);
    W.See(TEXT("family_outside_2_door_close"), 640.0, -170.0, 705.0, 60.0, 120.0);
    Out.Add(PWAcceptance::MakeHomeHoldStep(TEXT("family_evening"), 153, 1230.0f));
    Out.Add(PWAcceptance::MakeHomeWaitStep(TEXT("family_evening_settles"), 12.0));
    W.See(TEXT("family_night_outside"), 560.0, -330.0, 720.0, 0.0, 135.0);
    W.Go(690.0, -90.0);
    W.Go(690.0, 90.0);
    W.See(TEXT("family_night_entry"), 740.0, 150.0, 800.0, 431.0, 100.0);
    W.Go(745.0, 300.0);
    W.Go(630.0, 365.0);
    W.See(TEXT("family_night_living"), 440.0, 372.0, 120.0, 120.0, 80.0);
    W.Go(498.0, 385.0);
    W.Go(498.0, 520.0);
    W.See(TEXT("family_night_kitchen"), 500.0, 560.0, 700.0, 760.0, 100.0);
    W.Go(498.0, 385.0);
    Out.Add(PWAcceptance::MakeHomeHoldStep(TEXT("family_morning"), 0, 0.0f));
    for (const int32 Tier : {2, 3, 4})
    {
        static const TCHAR* const Names[][2] = {{TEXT("rank2_living"), TEXT("rank2_table")}, {TEXT("rank3_living"), TEXT("rank3_table")}, {TEXT("rank4_living"), TEXT("rank4_table")}};
        Out.Add(HrTier(FString::Printf(TEXT("rank_%d"), Tier), Tier));
        W.See(Names[Tier - 2][0], 440.0, 372.0, 120.0, 120.0, 80.0);
        W.See(Names[Tier - 2][1], 170.0, 335.0, 440.0, 60.0, 95.0);
    }
    W.Go(198.0, 300.0);
    W.Go(198.0, 480.0);
    W.See(TEXT("rank4_bedroom"), 212.0, 560.0, 215.0, 875.0, 110.0);
    Out.Add(HrTier(TEXT("rank_3_again"), 3));
    W.See(TEXT("rank3_bedroom"), 212.0, 560.0, 215.0, 875.0, 110.0);
    Out.Add(HrTier(TEXT("rank_2_again"), 2));
    W.See(TEXT("rank2_bedroom"), 212.0, 560.0, 215.0, 875.0, 110.0);
    Out.Add(HrTier(TEXT("rank_own"), 0));
}

void HrCare(TArray<FStepDef>& Out)
{
    FHrWalk W{Out, true};
    W.Go(200.0, 580.0);
    W.Go(185.0, 560.0);
    W.Open(TEXT("door.nabapara.care_dormitory"));
    W.Go(122.0, 560.0);
    W.Go(122.0, 440.0);
    W.See(TEXT("care_entry_1_desk"), 420.0, 420.0, 60.0, 200.0, 100.0);
    W.See(TEXT("care_entry_2_front_door"), 240.0, 380.0, 225.0, 25.0, 115.0);
    W.See(TEXT("care_entry_3_desk_close"), 175.0, 215.0, 28.0, 300.0, 95.0);
    W.Go(300.0, 440.0);
    W.Go(440.0, 435.0);
    W.Go(570.0, 440.0);
    W.See(TEXT("care_common_1_dining"), 660.0, 440.0, 960.0, 200.0, 80.0);
    W.See(TEXT("care_common_2_study"), 720.0, 330.0, 620.0, 40.0, 95.0);
    W.See(TEXT("care_common_3_shelf"), 740.0, 210.0, 525.0, 200.0, 85.0);
    W.See(TEXT("care_common_4_cubbies"), 760.0, 400.0, 1070.0, 260.0, 100.0);
    Out.Add(PWAcceptance::MakeHomeFramesStep(TEXT("care_common_frame_time")));
    W.Go(948.0, 432.0);
    W.Open(TEXT("door.nabapara.care_washroom"));
    W.Go(948.0, 430.0);
    W.Go(948.0, 590.0);
    W.See(TEXT("care_washroom_1"), 900.0, 590.0, 1040.0, 790.0, 85.0);
    W.See(TEXT("care_washroom_2_towels"), 1000.0, 740.0, 828.0, 650.0, 120.0);
    W.Go(948.0, 600.0);
    W.Go(948.0, 430.0);
    W.Go(660.0, 440.0);
    W.Go(440.0, 435.0);
    W.Go(255.0, 260.0);
    W.Go(247.0, 150.0);
    W.Open(TEXT("door.nabapara.care_front"));
    W.Go(225.0, 80.0);
    W.Go(225.0, -90.0);
    W.See(TEXT("care_outside_1_front"), 120.0, -330.0, 260.0, 0.0, 145.0);
    Out.Add(PWAcceptance::MakeHomeHoldStep(TEXT("care_evening"), 153, 1230.0f));
    Out.Add(PWAcceptance::MakeHomeWaitStep(TEXT("care_evening_settles"), 12.0));
    W.See(TEXT("care_night_outside"), 120.0, -330.0, 260.0, 0.0, 145.0);
    W.Go(225.0, -90.0);
    W.Go(225.0, 90.0);
    W.See(TEXT("care_night_entry"), 280.0, 390.0, 60.0, 200.0, 100.0);
    W.Go(440.0, 435.0);
    W.Go(570.0, 440.0);
    W.See(TEXT("care_night_common"), 660.0, 440.0, 960.0, 200.0, 80.0);
    Out.Add(PWAcceptance::MakeHomeHoldStep(TEXT("care_morning"), 0, 0.0f));
}
} // namespace

namespace PWAcceptance
{
void AppendHomeRoomsSteps(TArray<FStepDef>& OutSteps)
{
    OutSteps.Add(MakeWorldReadyStep());
    OutSteps.Add(MakeEnterWorldStep(true));
    OutSteps.Add(MakeHomeWaitStep(TEXT("family_settle"), 15.0));
    HrFamily(OutSteps);
    OutSteps.Add(MakeSwitchOriginStep());
    OutSteps.Add(MakeHomeWaitStep(TEXT("care_settle"), 12.0));
    HrCare(OutSteps);
}
} // namespace PWAcceptance
