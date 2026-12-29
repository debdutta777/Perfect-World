#include "PerfectWorldInteractionComponent.h"
#include "PerfectWorldBuyPresenter.h"
#include "PerfectWorldSchoolPresenter.h" // S03 // R88: buy overlay owns movement, targeting and world input

#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "PerfectWorldConversationPresenter.h"
#include "PerfectWorldFrontEndHUD.h"
#include "PerfectWorldInteractable.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWInteractionPrompt.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SWeakWidget.h"

#define LOCTEXT_NAMESPACE "PerfectWorldInteractionComponent"

namespace
{
/** Below the front end (100) and the conversation panel (110): the prompt is hidden whenever either is up. */
constexpr int32 PromptZOrder = 40;
constexpr int32 NoticeZOrder = 41;
constexpr float NoticeBottomMargin = 215.0f; // just above the prompt (its margin is 150)
constexpr double LooseNearZoneBonusCm = 20.0;

/** What the player's body gives the targeting rules, computed once per evaluation. */
struct FReachFrame
{
    FVector Eye = FVector::ZeroVector;
    FVector AxisBottom = FVector::ZeroVector;
    FVector AxisTop = FVector::ZeroVector;
    FVector2D Forward2D = FVector2D(1.0, 0.0);
};

FReachFrame MakeFrame(const APawn& Pawn)
{
    FReachFrame Frame;
    Frame.Eye = Pawn.GetPawnViewLocation(); // the capsule's eye point, not any camera
    Frame.AxisBottom = Pawn.GetActorLocation();
    Frame.AxisTop = Pawn.GetActorLocation();
    if (const ACharacter* Character = Cast<ACharacter>(&Pawn))
    {
        if (const UCapsuleComponent* Capsule = Character->GetCapsuleComponent())
        {
            const double Half = FMath::Max(0.0, static_cast<double>(Capsule->GetScaledCapsuleHalfHeight() - Capsule->GetScaledCapsuleRadius()));
            Frame.AxisBottom = Capsule->GetComponentLocation() - FVector(0.0, 0.0, Half);
            Frame.AxisTop = Capsule->GetComponentLocation() + FVector(0.0, 0.0, Half);
        }
    }
    const double YawRadians = FMath::DegreesToRadians(static_cast<double>(Pawn.GetControlRotation().Yaw));
    Frame.Forward2D = FVector2D(FMath::Cos(YawRadians), FMath::Sin(YawRadians));
    return Frame;
}

struct FMeasure
{
    double ReachCm = 0.0;      // from the capsule axis
    double GroundCm = 0.0;     // from the eye, on the ground plane
    double AngleDegrees = 0.0; // from the facing, on the ground plane
};

FMeasure Measure(const FReachFrame& Frame, const FVector& Point)
{
    FMeasure Result;
    Result.ReachCm = FVector::Dist(FMath::ClosestPointOnSegment(Point, Frame.AxisBottom, Frame.AxisTop), Point);
    const FVector2D ToPoint(Point.X - Frame.Eye.X, Point.Y - Frame.Eye.Y);
    Result.GroundCm = ToPoint.Size();
    if (Result.GroundCm > 1.0)
    {
        const double Cosine = FMath::Clamp(FVector2D::DotProduct(Frame.Forward2D, ToPoint / Result.GroundCm), -1.0, 1.0);
        Result.AngleDegrees = FMath::RadiansToDegrees(FMath::Acos(Cosine));
    }
    return Result;
}

/** Strict bounds admit a new target; loose bounds (a little larger) let the current target stay. */
bool InBounds(const FMeasure& Measured, const bool bLoose)
{
    const double Reach = PWInteraction::ReachCm + (bLoose ? PWInteraction::ReachHysteresisCm : 0.0);
    const double Cone = PWInteraction::ConeHalfAngleDegrees + (bLoose ? PWInteraction::ConeHysteresisDegrees : 0.0);
    const double Near = PWInteraction::NearZoneCm + (bLoose ? LooseNearZoneBonusCm : 0.0);
    return Measured.ReachCm <= Reach && (Measured.GroundCm <= Near || Measured.AngleDegrees <= Cone);
}

/**
 * A door or a bell to the side or behind, admitted only by the near zone. It ranks after everything else: without this a bell on
 * the opposite wall of a narrow passage (priority 12) took the prompt from the door being faced (10). Seats, people and shop
 * counters are not affected: a customer beside a counter's Buy point still gets Buy before Talk.
 */
bool IsBesideOrBehind(const int32 Priority, const FMeasure& Measured)
{
    return Priority < PWInteraction::FacingMattersBelowPriority && Measured.AngleDegrees > PWInteraction::FrontHalfAngleDegrees;
}

/**
 * 0 is dead centre and touching; about 1 is the edge of the reach and cone. Lower is better. It is only compared between equal priorities.
 * Among doors and bells the one looked at wins, however far: the handle of a door standing open is a leaf's width away, and by distance the
 * street door's open leaf beside the visitor kept the prompt from the flat's door being faced (both say "Close"). The angle is not capped
 * there, so that turning away from the wrong door always beats SwitchMargin (10 degrees).
 */
double Score(const int32 Priority, const FMeasure& Measured)
{
    if (Priority < PWInteraction::FacingMattersBelowPriority)
    {
        return Measured.AngleDegrees / PWInteraction::ConeHalfAngleDegrees;
    }
    const double Angle = FMath::Min(Measured.AngleDegrees, PWInteraction::ConeHalfAngleDegrees);
    return 0.5 * (Measured.ReachCm / PWInteraction::ReachCm) + 0.5 * (Angle / PWInteraction::ConeHalfAngleDegrees);
}

bool IsOccluded(const UWorld& World, const APawn& Pawn, const AActor& TargetActor, const FVector& Eye, const FVector& Point)
{
    FCollisionQueryParams Params(SCENE_QUERY_STAT(PWInteractionSight), false, &Pawn);
    Params.AddIgnoredActor(&TargetActor); // its own collision (a door leaf, a person's capsule) is not in the way
    FHitResult Hit;
    if (!World.LineTraceSingleByChannel(Hit, Eye, Point, ECC_Visibility, Params))
    {
        return false;
    }
    return static_cast<double>(Hit.Distance) < FVector::Dist(Eye, Point) - PWInteraction::SightSlackCm;
}

struct FCandidate
{
    AActor* Actor = nullptr;
    bool bBesideOrBehind = false;
    int32 Priority = 0;
    double Score = 0.0;
    FText Verb;
};
} // namespace

UPWInteractionComponent::UPWInteractionComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickInterval = PWInteraction::EvaluationIntervalSeconds;
}

bool UPWInteractionComponent::IsWorldInputBlocked(const APawn* Pawn)
{
    if (UPWBuyPresenter::IsOpenIn(Pawn)) return true; // R88
    if (UPWSchoolPresenter::IsOpenIn(Pawn)) return true; // S03: a school panel owns the input
    if (Pawn == nullptr)
    {
        return true;
    }
    if (const UPWConversationPresenter* Presenter = UPWConversationPresenter::Get(Pawn))
    {
        if (Presenter->IsOpen())
        {
            return true;
        }
    }
    const APlayerController* PlayerController = Cast<APlayerController>(Pawn->GetController());
    const APerfectWorldFrontEndHUD* Hud = PlayerController != nullptr ? Cast<APerfectWorldFrontEndHUD>(PlayerController->GetHUD()) : nullptr;
    return Hud != nullptr && Hud->IsMenuOpen();
}

bool UPWInteractionComponent::IsPromptVisible() const
{
    return Target.IsValid() && !PromptVerb.IsEmpty() && !IsWorldInputBlocked(GetOwner<APawn>());
}

FText UPWInteractionComponent::GetCycleHint() const
{
    return CandidateCount > 1 ? LOCTEXT("CycleHint", "Tab / RB for the next") : FText::GetEmpty();
}

void UPWInteractionComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    RemovePrompt();
    Super::EndPlay(EndPlayReason);
}

void UPWInteractionComponent::TickComponent(const float DeltaTime, const ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    EnsurePrompt();
    EnsureNotice();

    SecondsToActorRefresh -= DeltaTime;
    if (SecondsToActorRefresh <= 0.0f)
    {
        RefreshActorList();
        SecondsToActorRefresh = PWInteraction::CandidateRefreshSeconds;
    }
    Evaluate();
}

void UPWInteractionComponent::RefreshActorList()
{
    Interactables.Reset();
    TArray<AActor*> Found;
    UGameplayStatics::GetAllActorsWithInterface(this, UPWInteractable::StaticClass(), Found);
    for (AActor* Actor : Found)
    {
        Interactables.Add(Actor);
    }
}

void UPWInteractionComponent::SetTarget(AActor* NewTarget, const FText& Verb, const bool bPinnedByPlayer)
{
    if (Target.Get() != NewTarget)
    {
        OccludedCount = 0;
    }
    Target = NewTarget;
    PromptVerb = NewTarget != nullptr ? Verb : FText::GetEmpty();
    bPinned = NewTarget != nullptr && bPinnedByPlayer;
}

namespace
{
/** Every interactable that qualifies under the strict bounds, best first: higher priority, then lower score; doors and bells that are not faced come last. */
void CollectCandidates(const UWorld& World, const APawn& Pawn, const FReachFrame& Frame,
                       const TArray<TWeakObjectPtr<AActor>>& Interactables, TArray<FCandidate>& Out)
{
    for (const TWeakObjectPtr<AActor>& Weak : Interactables)
    {
        AActor* Actor = Weak.Get();
        IPWInteractable* Interactable = Actor != nullptr && Actor != &Pawn ? Cast<IPWInteractable>(Actor) : nullptr;
        if (Interactable == nullptr)
        {
            continue;
        }
        const FText Verb = Interactable->GetInteractionVerb(&Pawn);
        if (Verb.IsEmpty())
        {
            continue;
        }
        const FVector Point = Interactable->GetInteractionPoint();
        const FMeasure Measured = Measure(Frame, Point);
        if (!InBounds(Measured, false) || IsOccluded(World, Pawn, *Actor, Frame.Eye, Point))
        {
            continue;
        }
        FCandidate Candidate;
        Candidate.Actor = Actor;
        Candidate.Priority = Interactable->GetInteractionPriority();
        Candidate.bBesideOrBehind = IsBesideOrBehind(Candidate.Priority, Measured);
        Candidate.Score = Score(Candidate.Priority, Measured);
        Candidate.Verb = Verb;
        Out.Add(Candidate);
    }
    Out.Sort([](const FCandidate& A, const FCandidate& B)
    {
        if (A.bBesideOrBehind != B.bBesideOrBehind)
        {
            return B.bBesideOrBehind;
        }
        return A.Priority != B.Priority ? A.Priority > B.Priority : A.Score < B.Score;
    });
}
} // namespace

void UPWInteractionComponent::Evaluate()
{
    const APawn* Pawn = GetOwner<APawn>();
    const UWorld* World = GetWorld();
    if (Pawn == nullptr || World == nullptr || IsWorldInputBlocked(Pawn))
    {
        SetTarget(nullptr, FText::GetEmpty(), false);
        CandidateCount = 0;
        return;
    }

    const FReachFrame Frame = MakeFrame(*Pawn);
    TArray<FCandidate> Candidates;
    CollectCandidates(*World, *Pawn, Frame, Interactables, Candidates);
    CandidateCount = Candidates.Num();

    // Does the current target still hold? It is judged by the larger bounds, and a brief occlusion is forgiven.
    AActor* Current = Target.Get();
    bool bKeepCurrent = false;
    bool bCurrentBesideOrBehind = false;
    int32 CurrentPriority = 0;
    double CurrentScore = 0.0;
    FText CurrentVerb;
    if (Current != nullptr)
    {
        if (IPWInteractable* Interactable = Cast<IPWInteractable>(Current))
        {
            CurrentVerb = Interactable->GetInteractionVerb(Pawn);
            const FVector Point = Interactable->GetInteractionPoint();
            const FMeasure Measured = Measure(Frame, Point);
            if (!CurrentVerb.IsEmpty() && InBounds(Measured, true))
            {
                OccludedCount = IsOccluded(*World, *Pawn, *Current, Frame.Eye, Point) ? OccludedCount + 1 : 0;
                bKeepCurrent = OccludedCount < PWInteraction::OccludedEvaluationsToDrop;
                CurrentPriority = Interactable->GetInteractionPriority();
                CurrentScore = Score(CurrentPriority, Measured);
                bCurrentBesideOrBehind = IsBesideOrBehind(CurrentPriority, Measured);
            }
        }
    }

    if (!bKeepCurrent)
    {
        if (Candidates.IsEmpty())
        {
            SetTarget(nullptr, FText::GetEmpty(), false);
        }
        else
        {
            SetTarget(Candidates[0].Actor, Candidates[0].Verb, false);
        }
        return;
    }

    // Keep it, unless the player did not choose it and something clearly better has appeared.
    if (!bPinned && !Candidates.IsEmpty() && Candidates[0].Actor != Current)
    {
        const FCandidate& Best = Candidates[0];
        const bool bFacedInstead = !Best.bBesideOrBehind && bCurrentBesideOrBehind;
        const bool bSameSide = Best.bBesideOrBehind == bCurrentBesideOrBehind;
        const bool bHigherPriority = bSameSide && Best.Priority > CurrentPriority;
        const bool bClearlyBetter = bSameSide && Best.Priority == CurrentPriority && Best.Score + PWInteraction::SwitchMargin < CurrentScore;
        if (bFacedInstead || bHigherPriority || bClearlyBetter)
        {
            SetTarget(Best.Actor, Best.Verb, false);
            return;
        }
    }
    PromptVerb = CurrentVerb; // a verb can change under the same target ("Open" becomes "Close")
}

bool UPWInteractionComponent::TryInteract()
{
    APawn* Pawn = GetOwner<APawn>();
    AActor* Current = Target.Get();
    if (Pawn == nullptr || Current == nullptr || IsWorldInputBlocked(Pawn))
    {
        return false;
    }
    IPWInteractable* Interactable = Cast<IPWInteractable>(Current);
    if (Interactable == nullptr || Interactable->GetInteractionVerb(Pawn).IsEmpty())
    {
        return false;
    }
    // The target was chosen up to 0.1 s ago; make sure it is still within reach before acting on it.
    if (!InBounds(Measure(MakeFrame(*Pawn), Interactable->GetInteractionPoint()), true))
    {
        return false;
    }
    Interactable->Interact(Pawn);
    if (Target.IsValid())
    {
        PromptVerb = Interactable->GetInteractionVerb(Pawn);
    }
    return true;
}

void UPWInteractionComponent::CycleTarget()
{
    const APawn* Pawn = GetOwner<APawn>();
    const UWorld* World = GetWorld();
    if (Pawn == nullptr || World == nullptr || IsWorldInputBlocked(Pawn))
    {
        return;
    }
    TArray<FCandidate> Candidates;
    CollectCandidates(*World, *Pawn, MakeFrame(*Pawn), Interactables, Candidates);
    CandidateCount = Candidates.Num();
    if (Candidates.Num() < 2)
    {
        return; // nothing to cycle to
    }
    const AActor* Current = Target.Get();
    int32 CurrentIndex = INDEX_NONE;
    for (int32 Index = 0; Index < Candidates.Num(); ++Index)
    {
        if (Candidates[Index].Actor == Current)
        {
            CurrentIndex = Index;
            break;
        }
    }
    const FCandidate& Next = Candidates[(CurrentIndex + 1) % Candidates.Num()];
    SetTarget(Next.Actor, Next.Verb, true);
}

void UPWInteractionComponent::EnsurePrompt()
{
    if (PromptHolder.IsValid() || GEngine == nullptr || GEngine->GameViewport == nullptr)
    {
        return;
    }
    const APawn* Pawn = GetOwner<APawn>();
    if (Pawn == nullptr || !Pawn->IsLocallyControlled())
    {
        return;
    }
    // The widget reads this component through a weak pointer only; it never keeps the component or a widget alive.
    const TWeakObjectPtr<UPWInteractionComponent> Weak(this);
    Prompt = SNew(SPWInteractionPrompt)
        .ShowPrompt(TAttribute<bool>::CreateLambda([Weak]() { return Weak.IsValid() && Weak->IsPromptVisible(); }))
        .Verb(TAttribute<FText>::CreateLambda([Weak]() { return Weak.IsValid() ? Weak->GetPromptVerb() : FText::GetEmpty(); }))
        .CycleHint(TAttribute<FText>::CreateLambda([Weak]() { return Weak.IsValid() ? Weak->GetCycleHint() : FText::GetEmpty(); }));
    PromptHolder = SNew(SWeakWidget).PossiblyNullContent(Prompt);
    GEngine->GameViewport->AddViewportWidgetContent(PromptHolder.ToSharedRef(), PromptZOrder);
}

void UPWInteractionComponent::RemovePrompt()
{
    if (GEngine != nullptr && GEngine->GameViewport != nullptr)
    {
        if (PromptHolder.IsValid())
        {
            GEngine->GameViewport->RemoveViewportWidgetContent(PromptHolder.ToSharedRef());
        }
        if (NoticeHolder.IsValid())
        {
            GEngine->GameViewport->RemoveViewportWidgetContent(NoticeHolder.ToSharedRef());
        }
    }
    PromptHolder.Reset();
    Prompt.Reset();
    NoticeHolder.Reset();
    NoticeContent.Reset();
}

void UPWInteractionComponent::ShowNotice(const FText& Message, const float Seconds)
{
    const UWorld* World = GetWorld();
    if (World == nullptr || Message.IsEmpty())
    {
        return;
    }
    Notice = Message;
    NoticeUntilSeconds = World->GetTimeSeconds() + static_cast<double>(FMath::Max(0.5f, Seconds));
}

bool UPWInteractionComponent::IsNoticeVisible() const
{
    const UWorld* World = GetWorld();
    return World != nullptr && !Notice.IsEmpty() && World->GetTimeSeconds() < NoticeUntilSeconds && !IsWorldInputBlocked(GetOwner<APawn>());
}

void UPWInteractionComponent::EnsureNotice()
{
    if (NoticeHolder.IsValid() || GEngine == nullptr || GEngine->GameViewport == nullptr)
    {
        return;
    }
    const APawn* Pawn = GetOwner<APawn>();
    if (Pawn == nullptr || !Pawn->IsLocallyControlled())
    {
        return;
    }
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    // Read through a weak pointer only, like the prompt: the widget never keeps the component (or any widget) alive.
    const TWeakObjectPtr<UPWInteractionComponent> Weak(this);
    const TSharedRef<SWidget> Content =
        SNew(SBox)
        .HAlign(HAlign_Center)
        .VAlign(VAlign_Bottom)
        .Padding(FMargin(0.0f, 0.0f, 0.0f, NoticeBottomMargin))
        .Visibility_Lambda([Weak]() { return Weak.IsValid() && Weak->IsNoticeVisible() ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })
        [
            SNew(SBorder)
            .BorderImage(&Style.BrushToast)
            .Padding(FMargin(20.0f, 8.0f))
            [
                PWUI::MakeText(TAttribute<FText>::CreateLambda([Weak]() { return Weak.IsValid() ? Weak->GetNotice() : FText::GetEmpty(); }),
                               18, Style.TextPrimary)
            ]
        ];
    NoticeContent = Content;
    NoticeHolder = SNew(SWeakWidget).PossiblyNullContent(Content);
    NoticeHolder->SetVisibility(EVisibility::HitTestInvisible);
    GEngine->GameViewport->AddViewportWidgetContent(NoticeHolder.ToSharedRef(), NoticeZOrder);
}

#undef LOCTEXT_NAMESPACE
