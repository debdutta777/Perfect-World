#pragma once

#include "CoreMinimal.h"

#include "Awakening.h"
#include "ClassOffer.h"
#include "ClassProgress.h"
#include "ContentRegistry.h"
#include "GameClock.h"
#include "TowerDefeat.h"

/**
 * What the status windows show (order SP-7a, the windows only; Docs/CLASSES_AND_STATUS.md section 6).
 *
 * TEST VIEW. The person is invented and nothing here is saved or read from a life. The model holds plain core values and
 * asks the core for every number: ResolveAwakening, ResolveClassOffer, ChooseFirstClass, CreditTowerClear, PlaceClassPoints,
 * RankClassSkill, ChooseClassBranch, ApplyTowerDefeat and the readers beside them. It adds words, never a rule.
 *
 * The one exception is gear: the core has no gear rules yet, so FGearRow is fixed sample text and says so on the page.
 */
namespace PWStatus
{
/** The four situations of the test view. */
enum class EMoment : uint8
{
    /** 10 June 2044, a full life behind the person: every card names its reasons. */
    Morning,
    /** The same morning after a life of which nothing is recorded: no card has a reason to give. */
    QuietMorning,
    /** Autumn 2044, level 24. */
    Autumn,
    /** The same autumn, the morning after a defeat on floor 17. */
    AfterFall,
    Count
};
constexpr int32 MomentCount = static_cast<int32>(EMoment::Count);

/** The order starts with the switch -PWStatusDemo. */
bool IsDemoOnCommandLine(const TCHAR* CommandLine);
/** -PWStatusText=100|125|150; anything else is 100. */
float TextScaleFromCommandLine(const TCHAR* CommandLine);

struct FDimensionRow
{
    PerfectWorld::PowerDimension Dimension = PerfectWorld::PowerDimension::Output;
    FText Name;
    FText Meaning;
    /** Whole points as the ledger prints them. */
    int64 Practised = 0;
    int64 FromClass = 0;
    int64 Total = 0;
    int64 Asleep = 0;
    /** Share of the whole, 700..1300, from the core. */
    int32 Share = 1000;
};

struct FSkillRow
{
    FString Id;
    FText Name;
    FText Words;
    /** "1", "2", "3", "4", "P" or "G" (first gift). */
    FText Key;
    const PerfectWorld::ClassSkillDef* Def = nullptr;
    bool bPassive = false;
    bool bGift = false;
    /** A place that opens later: Words says when. */
    bool bClosed = false;
    int32 Rank = 0;
    /** Skill points the next rank costs; 0 at the top. */
    int32 NextCost = 0;
    /** Thousandths of the written effect, today and at the next rank. */
    int32 Effect = 1000;
    int32 NextEffect = 1000;
};

struct FRoadRow
{
    int32 Road = 0;
    bool bOpen = false;
    FText When;
    struct FChoice
    {
        FString Id;
        FText Name;
        FText Words;
        bool bTaken = false;
    };
    /** Two for roads 1 to 3. Empty for roads 4 and 5, which open what was not taken. */
    TArray<FChoice> Choices;
};

struct FGearRow
{
    FName Id;
    FText Slot;
    FText Name;
    /** "E, finish 5"; empty for an empty place. */
    FText Quality;
    FText Words;
    /** Compared with what lies in the bag, in plain words. */
    FText Compared;
    bool bEmpty = false;
    /** It hangs in the Tower: where, and when the net crew brings it. */
    FText Hangs;
};

struct FOfferCard
{
    FString ClassId;
    const PerfectWorld::AwakenedClassDef* Def = nullptr;
    FText Name;
    /** The Bengali spelling; empty for a class whose name is an English word. */
    FText Script;
    /** How the name is said, with its stress; an English word says so. */
    FText Say;
    FText Meaning;
    FText Family;
    PerfectWorld::ClassFitBand Band = PerfectWorld::ClassFitBand::NewGround;
    FText BandText;
    bool bWish = false;
    /** One line for each cause the core named; empty when it named none. */
    TArray<FText> Reasons;
    /** Always something to read: the causes, or a kind sentence when there are none. */
    FText Why;
    FText HeadStart;
};

struct FLevelUp
{
    bool bShown = false;
    int32 Level = 0;
    int32 LevelsGained = 0;
    int64 Xp = 0;
    int32 Floor = 0;
    int64 PointsToPlace = 0;
    int64 SkillPoints = 0;
    /** Points the class itself brought, in dimension order. */
    int64 Gains[6] = {};
    /** True when a new road opened at the same time. */
    bool bRoadOpened = false;
};

FText FamilyName(PerfectWorld::ClassFamily Family);
FText FamilyPurpose(PerfectWorld::ClassFamily Family);
/** One sentence for something the life showed. Speaks of a leaning, never of an event it cannot know. */
FText SignalReason(PerfectWorld::AwakeningSignal Signal);
/** The card's text when the core gave no reason. Never an apology and never an invented cause. */
FText NoReasonText(bool bWish);
FText RefusalText(PerfectWorld::ClassRefusal Refusal);
FText DimensionName(PerfectWorld::PowerDimension Dimension);
FText DateText(PerfectWorld::GameInstant At);
FText DayAndTimeText(PerfectWorld::GameInstant At);
FText ToText(std::string_view Utf8);

class FModel
{
public:
    /** Reads the classes and builds the sample person. False with a sentence in Error when the content cannot be used. */
    bool Load(const PerfectWorld::ContentDb* Content);
    bool IsReady() const { return bReady; }
    const FText& GetError() const { return Error; }

    void SetMoment(EMoment Moment);
    EMoment GetMoment() const { return Moment; }
    bool HasClass() const { return !State.ActiveId.empty(); }
    /** The offer waits for an answer: a morning on which nothing was chosen or put off. */
    bool IsOfferOpen() const { return bOfferOpen; }

    // ---- What a page reads ----
    FText PersonName() const;
    FText AgeAndDate() const;
    const PerfectWorld::AwakenedClassDef* Def() const { return Classes.Find(State.ActiveId); }
    FText ClassName() const;
    FText ClassScript() const { return ScriptOf(State.ActiveId); }
    FText ScriptOf(const std::string& ClassId) const;
    int32 Level() const { return State.Level; }
    int32 HighestLevel() const { return State.HighestLevel; }
    int64 Xp() const { return State.Xp; }
    int64 XpNeeded() const;
    float XpFraction() const;
    TArray<FDimensionRow> Dimensions() const;
    int64 PointsToPlace() const;
    int64 SkillPoints() const;
    int32 GradeIndex() const { return static_cast<int32>(Profile.Grade); }
    FText GradeLetter() const;
    int32 Stage() const;
    FText GradeLine() const;
    FText RatingLine() const;
    FText GiftName() const { return AbilityName; }
    FText GiftWords() const { return AbilityWords; }
    int32 BestFloor() const { return Falls.BestBossFloor; }
    bool IsTowerOpen() const { return Falls.OpenAt(Now); }
    /** What the Tower is to this person today, one line each. */
    TArray<FText> TowerLines() const;
    TArray<FSkillRow> Skills() const;
    TArray<FRoadRow> Roads() const;
    TArray<FGearRow> Gear() const;
    const TArray<FOfferCard>& Cards() const { return OfferCards; }
    const TArray<FOfferCard>& AllClasses() const { return EveryClass; }
    FText FirstAct() const { return ActLine; }
    const PerfectWorld::ClassState& GetState() const { return State; }
    const PerfectWorld::AwakenedClassSet& GetClasses() const { return Classes; }

    // ---- What a person can do. An empty text means it was done; otherwise it says why not. ----
    FText TakeClass(const FString& ClassId);
    void DecideLater();
    /** The offer never runs out: a person without a class may look at it again on any day. */
    void LookAtOfferAgain() { bOfferOpen = bReady && !HasClass(); }
    FText PlacePoint(PerfectWorld::PowerDimension Dimension);
    FText RaiseSkill(const FString& SkillId);
    FText ChooseRoad(int32 Road, const FString& BranchId);
    bool CanUndo() const { return !History.empty(); }
    /** Goes back to the copy kept before the last placed point, rank or road. */
    bool Undo();
    /** Clears the next boss floor by the core's rules (a sample act for the level-up notice). */
    FLevelUp ClearNextFloor();

private:
    void BuildOffer(bool bQuiet);
    void BuildAutumn();
    void BuildFall();
    void Remember();
    FOfferCard MakeCard(const PerfectWorld::ClassOfferRow& Row) const;

    const PerfectWorld::ContentDb* Db = nullptr;
    PerfectWorld::AwakenedClassSet Classes;
    PerfectWorld::AbilityRecipeSet Recipes;
    TMap<FString, FText> Scripts;
    TMap<FString, FText> Sayings;
    PerfectWorld::ClassState State;
    PerfectWorld::AwakenedProfile Profile;
    PerfectWorld::TowerFallBook Falls;
    PerfectWorld::GameInstant Now = 0;
    std::string WishId;
    TArray<FOfferCard> OfferCards;
    TArray<FOfferCard> EveryClass;
    /** Whole copies: going back never has to work anything out. */
    std::vector<PerfectWorld::ClassState> History;
    FText AbilityName;
    FText AbilityWords;
    FText ActLine;
    FText Error;
    EMoment Moment = EMoment::Morning;
    bool bReady = false;
    bool bOfferOpen = false;
};
} // namespace PWStatus
