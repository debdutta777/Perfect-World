#include "UI/PWStatusModel.h"

#include "AptitudeProjection.h"
#include "ConductLedger.h"
#include "LatentStats.h"
#include "Misc/Parse.h"

#include <algorithm>

#define LOCTEXT_NAMESPACE "PWStatusModel"

namespace PWStatus
{
namespace
{
using namespace PerfectWorld;

// The sample life, all invented. Days are whole days after 2 June 2042, 06:00.
constexpr std::int64_t StAwakeningDay = 739; // Friday 10 June 2044
constexpr std::int64_t StAutumnDay = 890;    // Tuesday 8 November 2044
constexpr std::uint64_t StSeed = 20440610;
constexpr std::int32_t StAutumnFloor = 16;
constexpr std::int32_t StAutumnLevel = 24;
constexpr const char* StSampleClass = "class.bastukar";
constexpr const char* StWish = "class.taalkar";

GameInstant StAt(const std::int64_t Day, const std::int64_t Hour) { return Day * MinutesPerDay + (Hour - CampaignStartHour) * MinutesPerHour; }

struct FStHabit
{
    const char* Skill;
    std::int32_t Xp;
};

/** The sample person's sixteen years and two school years. A quiet life leaves nothing on record. */
bool StLife(const ContentDb& Content, const bool bQuiet, AwakeningInput& Out)
{
    TraitRankArray Ranks{};
    if (!bQuiet)
    {
        Ranks.fill(1);
    }
    const LatentStatsResult Start = ComputeStartingStats(Content, Ranks);
    if (!Start.Ok())
    {
        return false;
    }
    Out.Stats = Start.Stats;
    Out.WorldSeed = StSeed;
    AptitudeLedger Aptitude;
    ConductLedger Dungeon;
    ConductLedger Year;
    if (bQuiet)
    {
        for (SkillLevel& Skill : Out.Stats.Skills)
        {
            Skill.LevelMilli = 0;
        }
    }
    else
    {
        const FStHabit Habits[] = {{"skill.practical_repair", 72}, {"skill.household_tasks", 48}, {"skill.academics", 30},
                                   {"skill.self_management", 34}, {"skill.creative", 26},        {"skill.communication", 18},
                                   {"skill.logistics", 22},        {"skill.fitness", 12}};
        for (SkillLevel& Skill : Out.Stats.Skills)
        {
            for (const FStHabit& Habit : Habits)
            {
                Skill.LevelMilli += Skill.SkillId == Habit.Skill ? Habit.Xp * MilliPerXp : 0;
            }
        }
        int32 Serial = 0;
        for (const AptitudeFacet Facet : {AptitudeFacet::HandsOn, AptitudeFacet::FaultFinding, AptitudeFacet::Steadiness, AptitudeFacet::Scheduling})
        {
            for (int32 Index = 0; Index < 3; ++Index)
            {
                const AptitudeEvidence Item{"sample." + std::to_string(Serial++), AptitudeSource::ActivityCompletion, Facet,
                                            "subject." + std::to_string(Index), AptitudeResult::Sound, false, 0};
                if (!AptitudeAddEvidence(Aptitude, Item).Ok())
                {
                    return false;
                }
            }
        }
        const auto Record = [](ConductLedger& Ledger, const std::string& Test, const ConductAction Action, const GameInstant When)
        {
            ConductRecord Entry;
            Entry.TestId = Test;
            Entry.ChoiceId = "choice_" + std::string(ConductActionName(Action));
            Entry.Action = Action;
            Entry.Stakes = 2;
            Entry.At = When;
            return RecordConduct(Ledger, Entry).Ok();
        };
        if (!Record(Dungeon, "dungeon_test_1", ConductAction::Hold, 0) || !Record(Dungeon, "dungeon_test_2", ConductAction::Improvise, 60) ||
            !Record(Dungeon, "dungeon_test_3", ConductAction::Hold, 120) || !Record(Year, "year_mark_1", ConductAction::Assist, 0) ||
            !Record(Year, "year_mark_2", ConductAction::Hold, 60) || !Record(Year, "year_mark_3", ConductAction::Observe, 120))
        {
            return false;
        }
    }
    Out.Projection = AptitudeProject(Aptitude);
    Out.Conduct = ShareClassConduct(SummariseConduct(Dungeon), SummariseClassYearConduct(Year));
    return true;
}
} // namespace

FText ToText(const std::string_view Utf8)
{
    const FUTF8ToTCHAR Converted(Utf8.data(), static_cast<int32>(Utf8.size()));
    return FText::FromString(FString(Converted.Length(), Converted.Get()));
}

bool IsDemoOnCommandLine(const TCHAR* CommandLine)
{
    return CommandLine != nullptr && FParse::Param(CommandLine, TEXT("PWStatusDemo"));
}

float TextScaleFromCommandLine(const TCHAR* CommandLine)
{
    int32 Percent = 100;
    if (CommandLine != nullptr)
    {
        FParse::Value(CommandLine, TEXT("PWStatusText="), Percent);
    }
    return Percent == 125 ? 1.25f : Percent == 150 ? 1.5f : 1.0f;
}

FText FamilyName(const ClassFamily Family)
{
    switch (Family)
    {
    case ClassFamily::Karigar: return LOCTEXT("Karigar", "Karigar");
    case ClassFamily::Rakshi: return LOCTEXT("Rakshi", "Rakshi");
    case ClassFamily::Arogya: return LOCTEXT("Arogya", "Arogya");
    case ClassFamily::Pathik: return LOCTEXT("Pathik", "Pathik");
    case ClassFamily::Vidya: return LOCTEXT("Vidya", "Vidya");
    case ClassFamily::Sabha: return LOCTEXT("Sabha", "Sabha");
    }
    return FText::GetEmpty();
}

FText FamilyPurpose(const ClassFamily Family)
{
    switch (Family)
    {
    case ClassFamily::Karigar: return LOCTEXT("KarigarFor", "those who make");
    case ClassFamily::Rakshi: return LOCTEXT("RakshiFor", "those who guard");
    case ClassFamily::Arogya: return LOCTEXT("ArogyaFor", "those who mend and grow");
    case ClassFamily::Pathik: return LOCTEXT("PathikFor", "those who go ahead");
    case ClassFamily::Vidya: return LOCTEXT("VidyaFor", "those who work it out");
    case ClassFamily::Sabha: return LOCTEXT("SabhaFor", "those who bring people together");
    }
    return FText::GetEmpty();
}

FText SignalReason(const AwakeningSignal Signal)
{
    switch (Signal)
    {
    case AwakeningSignal::Study: return LOCTEXT("WhyStudy", "You stayed with hard books until they made sense.");
    case AwakeningSignal::Craft: return LOCTEXT("WhyCraft", "Your hands know how things are put together.");
    case AwakeningSignal::Bodywork: return LOCTEXT("WhyBody", "You trust your body, and you have worked for that.");
    case AwakeningSignal::People: return LOCTEXT("WhyPeople", "People talk to you, and you listen.");
    case AwakeningSignal::Order: return LOCTEXT("WhyOrder", "You keep things in order, and others lean on it.");
    case AwakeningSignal::Making: return LOCTEXT("WhyMaking", "You make things that were not there before.");
    case AwakeningSignal::Resolve: return LOCTEXT("WhyResolve", "You go on when it is dull, and when it is hard.");
    case AwakeningSignal::Senses: return LOCTEXT("WhySenses", "You notice what other people walk past.");
    case AwakeningSignal::Care: return LOCTEXT("WhyCare", "When somebody needed you, you put them first.");
    case AwakeningSignal::Steadfastness: return LOCTEXT("WhySteadfast", "You stay where you said you would stay.");
    case AwakeningSignal::Restraint: return LOCTEXT("WhyRestraint", "You know when to hold back.");
    case AwakeningSignal::Resourcefulness: return LOCTEXT("WhyResource", "You find a way with what is at hand.");
    case AwakeningSignal::Attentiveness: return LOCTEXT("WhyAttentive", "You look first, and act after.");
    }
    return FText::GetEmpty();
}

FText NoReasonText(const bool bWish)
{
    return bWish ? LOCTEXT("NoReasonWish", "You wrote this name down yourself. That is reason enough.")
                 : LOCTEXT("NoReason", "Nothing on record points here, and nothing speaks against it. This is open ground, and you are welcome on it.");
}

FText RefusalText(const ClassRefusal Refusal)
{
    switch (Refusal)
    {
    case ClassRefusal::None: return FText::GetEmpty();
    case ClassRefusal::NoClass: return LOCTEXT("RefNoClass", "Choose a class first. There is no hurry.");
    case ClassRefusal::AlreadyChosen: return LOCTEXT("RefChosen", "You already have a class.");
    case ClassRefusal::NoPoints: return LOCTEXT("RefNoPoints", "No points are left for this. The next level brings more.");
    case ClassRefusal::PointsAsleep: return LOCTEXT("RefAsleep", "Some of your points are sleeping. Win a level back and they wake where they were.");
    case ClassRefusal::RankAtTop: return LOCTEXT("RefTop", "This is already at rank 10, the highest there is.");
    case ClassRefusal::MasteryTooLow: return LOCTEXT("RefMastery", "Your hands need more practice in this class first.");
    case ClassRefusal::RoadClosed: return LOCTEXT("RefRoad", "This road is not open yet.");
    case ClassRefusal::UnknownSkill: return LOCTEXT("RefSkill", "This cannot be raised yet.");
    default: return LOCTEXT("RefOther", "That cannot be done just now.");
    }
}

FText DimensionName(const PowerDimension Dimension)
{
    switch (Dimension)
    {
    case PowerDimension::Output: return LOCTEXT("Output", "Output");
    case PowerDimension::Precision: return LOCTEXT("Precision", "Precision");
    case PowerDimension::Range: return LOCTEXT("Range", "Range");
    case PowerDimension::Duration: return LOCTEXT("Duration", "Duration");
    case PowerDimension::Perception: return LOCTEXT("Perception", "Perception");
    case PowerDimension::Coordination: return LOCTEXT("Coordination", "Coordination");
    }
    return FText::GetEmpty();
}

namespace
{
FText StDimensionMeaning(const PowerDimension Dimension)
{
    switch (Dimension)
    {
    case PowerDimension::Output: return LOCTEXT("OutputIs", "How hard your work lands.");
    case PowerDimension::Precision: return LOCTEXT("PrecisionIs", "How much a weak point is worth to you.");
    case PowerDimension::Range: return LOCTEXT("RangeIs", "How far and how wide your skills reach.");
    case PowerDimension::Duration: return LOCTEXT("DurationIs", "How much you can take, and how long what you make will last.");
    case PowerDimension::Perception: return LOCTEXT("PerceptionIs", "How long you see an opening, and how early.");
    case PowerDimension::Coordination: return LOCTEXT("CoordinationIs", "How soon a skill is ready again, and how much you give to others.");
    }
    return FText::GetEmpty();
}

FText StMonth(const std::int32_t Month)
{
    static const TCHAR* Names[] = {TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"),
                                   TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December")};
    return Month >= 1 && Month <= 12 ? FText::FromString(Names[Month - 1]) : FText::GetEmpty();
}

FText StWeekday(const Weekday Day)
{
    static const TCHAR* Names[] = {TEXT("Sunday"), TEXT("Monday"), TEXT("Tuesday"), TEXT("Wednesday"), TEXT("Thursday"), TEXT("Friday"), TEXT("Saturday")};
    return FText::FromString(Names[FMath::Clamp(static_cast<int32>(Day), 0, 6)]);
}
} // namespace

FText DateText(const GameInstant At)
{
    const CalendarTime Time = GameClock::ToCalendar(At);
    return FText::Format(LOCTEXT("Date", "{0} {1} {2}"), FText::AsNumber(Time.Day), StMonth(Time.Month),
                         FText::FromString(FString::FromInt(Time.Year)));
}

FText DayAndTimeText(const GameInstant At)
{
    const CalendarTime Time = GameClock::ToCalendar(At);
    return FText::Format(LOCTEXT("DayTime", "{0} {1} {2}, {3}"), StWeekday(Time.DayOfWeek), FText::AsNumber(Time.Day), StMonth(Time.Month),
                         FText::FromString(FString::Printf(TEXT("%02d:%02d"), Time.Hour, Time.Minute)));
}

bool FModel::Load(const ContentDb* Content)
{
    bReady = false;
    Db = Content;
    if (Db == nullptr)
    {
        Error = LOCTEXT("NoContent", "The game's content could not be read, so there is nothing to show here.");
        return false;
    }
    AwakenedClassLoad Loaded = LoadAwakenedClasses(*Db);
    AbilityRecipeLoad Abilities = LoadAbilityRecipes(*Db);
    if (!Loaded.Ok() || !Abilities.Ok() || Loaded.Set.Find(StSampleClass) == nullptr || Loaded.Set.Find(StWish) == nullptr)
    {
        Error = LOCTEXT("NoClasses", "The classes could not be read, so there is nothing to show here.");
        return false;
    }
    Classes = MoveTemp(Loaded.Set);
    Recipes = MoveTemp(Abilities.Set);
    // The Bengali spelling is in the content but not in the core's class record; it is only ever shown.
    for (const AwakenedClassDef& Class : Classes.Classes)
    {
        const ContentRecord* Record = Db->Find(Class.Id);
        const JsonValue* Script = Record != nullptr ? Record->Data.Find("script") : nullptr;
        const JsonValue* Bengali = Script != nullptr && Script->IsObject() ? Script->Find("bn") : nullptr;
        if (Bengali != nullptr && Bengali->IsString())
        {
            Scripts.Add(UTF8_TO_TCHAR(Class.Id.c_str()), ToText(Bengali->String));
        }
        const JsonValue* Say = Script != nullptr && Script->IsObject() ? Script->Find("say") : nullptr;
        if (Say != nullptr && Say->IsString())
        {
            Sayings.Add(UTF8_TO_TCHAR(Class.Id.c_str()), FText::Format(LOCTEXT("SaidLike", "said {0}"), ToText(Say->String)));
        }
    }
    WishId = StWish;
    bReady = true;
    SetMoment(EMoment::Morning);
    return bReady;
}

FText FModel::ScriptOf(const std::string& ClassId) const
{
    const FText* Found = Scripts.Find(UTF8_TO_TCHAR(ClassId.c_str()));
    return Found != nullptr ? *Found : FText::GetEmpty();
}

FOfferCard FModel::MakeCard(const ClassOfferRow& Row) const
{
    FOfferCard Card;
    Card.ClassId = UTF8_TO_TCHAR(Row.ClassId.c_str());
    Card.Def = Classes.Find(Row.ClassId);
    if (Card.Def == nullptr)
    {
        return Card;
    }
    Card.Name = ToText(Card.Def->Name);
    Card.Script = ScriptOf(Row.ClassId);
    Card.Say = Sayings.FindRef(Card.ClassId);
    Card.Meaning = ToText(Card.Def->Meaning);
    Card.Family = FText::Format(LOCTEXT("FamilyLine", "{0}, {1}"), FamilyName(Card.Def->Family), FamilyPurpose(Card.Def->Family));
    Card.Band = Row.Band;
    Card.BandText = ToText(ClassFitBandText(Row.Band));
    Card.bWish = Row.ClassId == WishId;
    for (const AwakeningSignal Cause : Row.Causes)
    {
        Card.Reasons.Add(SignalReason(Cause));
    }
    Card.Why = Card.Reasons.IsEmpty() ? NoReasonText(Card.bWish) : FText::Join(FText::FromString(TEXT(" ")), Card.Reasons);
    const ClassHeadStart Head = ClassHeadStartFor(Row.Band);
    const FText First = ToText(Card.Def->Skills[0].Name);
    Card.HeadStart = Head.NewGround
        ? FText::Format(LOCTEXT("HeadNew", "{0} starts at rank 1, and you learn a little faster until level {1}."), First, FText::AsNumber(ClassNewGroundLevel))
        : FText::Format(LOCTEXT("HeadRank", "{0} starts at rank {1}."), First, FText::AsNumber(Head.FirstSkillRank));
    return Card;
}

void FModel::BuildOffer(const bool bQuiet)
{
    OfferCards.Reset();
    EveryClass.Reset();
    AwakeningInput Life;
    if (!StLife(*Db, bQuiet, Life))
    {
        bReady = false;
        Error = LOCTEXT("NoLife", "The sample person could not be made from the content.");
        return;
    }
    const AwakeningResult Result = ResolveAwakening(Life, Recipes);
    const std::optional<AwakenedProfile> Start = AwakenedStartingProfile(Result, StAwakeningDay);
    const ClassOffer Offer = Result.Ok() ? ResolveClassOffer(Classes, ClassOfferInputFrom(Result, StSeed, WishId)) : ClassOffer{Result.Error, {}, {}};
    if (!Offer.Ok() || !Start.has_value())
    {
        bReady = false;
        Error = LOCTEXT("NoOffer", "The sample person's offer could not be worked out.");
        return;
    }
    Profile = *Start;
    if (const AbilityRecipe* Recipe = Recipes.Find(Result.Ability.RecipeId))
    {
        AbilityName = ToText(Recipe->Name);
        AbilityWords = ToText(Recipe->Effect);
    }
    for (const ClassOfferRow& Row : Offer.Cards)
    {
        OfferCards.Add(MakeCard(Row));
    }
    for (const ClassOfferRow& Row : Offer.All)
    {
        EveryClass.Add(MakeCard(Row));
    }
}

void FModel::BuildAutumn()
{
    // Five months lived through the core's own rules, one act after another.
    const FString Sample = UTF8_TO_TCHAR(StSampleClass);
    const FOfferCard* Card = EveryClass.FindByPredicate([&Sample](const FOfferCard& Entry) { return Entry.ClassId == Sample; });
    const ClassHeadStart Head = Card != nullptr ? ClassHeadStartFor(Card->Band) : ClassHeadStart{};
    if (ChooseFirstClass(State, Classes, StSampleClass, Head) != ClassRefusal::None)
    {
        return;
    }
    State.TowerOpenedDay = StAwakeningDay + 11;
    const AwakenedClassDef* Class = Def();
    for (const ClassSkillDef& Skill : Class->Skills)
    {
        while (TrainClassSkill(State, Classes, Skill.Id) == ClassRefusal::None)
        {
        }
    }
    for (std::int32_t Floor = 1; Floor <= StAutumnFloor; ++Floor)
    {
        CreditTowerClear(State, {TowerClearKind::Boss, Floor, true, 4});
        TowerFloorBeaten(Falls, Floor);
    }
    for (std::int64_t Week = 0; State.Level < StAutumnLevel && Week < 200; ++Week)
    {
        CreditWorkBlock(State, Week, TowerWallFloor);
    }
    const std::int64_t Leave = ClassFreePointsPerLevel; // one level's points stay for the owner to place
    const PowerDimension Order[] = {PowerDimension::Coordination, PowerDimension::Duration, PowerDimension::Coordination, PowerDimension::Duration,
                                    PowerDimension::Perception, PowerDimension::Coordination};
    for (int32 Turn = 0; ClassPointsToPlace(State) > Leave && Turn < 400; ++Turn)
    {
        PlaceClassPoints(State, Order[Turn % UE_ARRAY_COUNT(Order)],
                         static_cast<std::int32_t>(std::min<std::int64_t>(4, ClassPointsToPlace(State) - Leave)));
    }
    ChooseClassBranch(State, Classes, 1, Class->Roads[0][1].Id, Falls.BestBossFloor);
    const std::string* Raise[] = {&Class->Skills[0].Id, &Class->Skills[0].Id, &Class->Skills[2].Id, &Class->Passive.Id, &Class->Passive.Id, &Class->Passive.Id};
    for (const std::string* Id : Raise)
    {
        RankClassSkill(State, Classes, *Id, Falls.BestBossFloor);
    }
    std::int64_t Day = StAwakeningDay;
    for (int32 Session = 0; Session < 120; ++Session, ++Day)
    {
        Practise(Profile, static_cast<PowerDimension>(Session % PowerDimensionCount), 60, Day, 100, true);
    }
    Profile.Grade = AwakenedGrade::E; // sample data: the assessment scene does not exist yet
    Now = StAt(StAutumnDay, 18);
}

void FModel::BuildFall()
{
    TowerDefeatInput Defeat;
    Defeat.Floor = StAutumnFloor + 1;
    Defeat.At = StAt(StAutumnDay, 20);
    Defeat.LifeSeed = StSeed;
    Defeat.Worn = {{TowerGearSlot::MainTool, "main", false}, {TowerGearSlot::Coat, "coat", false}, {TowerGearSlot::Boots, "boots", false}};
    ApplyTowerDefeat(State, Falls, Defeat);
    CreditWorkBlock(State, 300, TowerWallFloor); // the first of the blocks that win a level back
    Now = StAt(StAutumnDay + 2, 9);
}

void FModel::SetMoment(const EMoment InMoment)
{
    if (!bReady)
    {
        return;
    }
    Moment = InMoment;
    State = ClassState();
    Falls = TowerFallBook();
    History.clear();
    ActLine = FText::GetEmpty();
    Now = StAt(StAwakeningDay, 10);
    BuildOffer(Moment == EMoment::QuietMorning);
    bOfferOpen = bReady && (Moment == EMoment::Morning || Moment == EMoment::QuietMorning);
    if (bReady && !bOfferOpen)
    {
        BuildAutumn();
        if (Moment == EMoment::AfterFall)
        {
            BuildFall();
        }
    }
}

FText FModel::PersonName() const { return LOCTEXT("SampleName", "Ananya De"); }

FText FModel::AgeAndDate() const
{
    return FText::Format(LOCTEXT("AgeDate", "18 years old. {0}"), DateText(Now));
}

FText FModel::ClassName() const
{
    const AwakenedClassDef* Class = Def();
    return Class != nullptr ? ToText(Class->Name) : LOCTEXT("ClassOpen", "Class open");
}

int64 FModel::XpNeeded() const { return ClassXpNeeded(State.Level); }

float FModel::XpFraction() const
{
    return static_cast<float>(static_cast<double>(State.Xp) / static_cast<double>(FMath::Max<int64>(1, XpNeeded())));
}

TArray<FDimensionRow> FModel::Dimensions() const
{
    const std::array<ClassDimensionPoints, PowerDimensionCount> Points = ClassPoints(State, Classes);
    const std::array<std::int64_t, PowerDimensionCount> Rating = ClassRatingCentipoints(Profile, State, Classes);
    const std::array<std::int32_t, PowerDimensionCount> Shares = ClassDimensionShares(Rating);
    TArray<FDimensionRow> Rows;
    for (int32 Index = 0; Index < PowerDimensionCount; ++Index)
    {
        const std::size_t At = static_cast<std::size_t>(Index);
        FDimensionRow Row;
        Row.Dimension = static_cast<PowerDimension>(Index);
        Row.Name = DimensionName(Row.Dimension);
        Row.Meaning = StDimensionMeaning(Row.Dimension);
        Row.Practised = Profile.Rating[At] / CentipointsPerPoint;
        Row.FromClass = Points[At].Fixed + Points[At].Free;
        Row.Asleep = Points[At].Asleep;
        Row.Total = Rating[At] / CentipointsPerPoint;
        Row.Share = Shares[At];
        Rows.Add(Row);
    }
    return Rows;
}

int64 FModel::PointsToPlace() const { return HasClass() ? ClassPointsToPlace(State) : 0; }
int64 FModel::SkillPoints() const { return HasClass() ? ClassSkillPointsToSpend(State) : 0; }
FText FModel::GradeLetter() const { return ToText(AwakenedGradeName(Profile.Grade)); }

namespace
{
/** The certified scale reads practice and class together (CLASSES_AND_STATUS 4.4); the core's own readers do the rest. */
AwakenedProfile StWithClass(const AwakenedProfile& Profile, const ClassState& State, const AwakenedClassSet& Classes)
{
    AwakenedProfile Whole = Profile;
    const std::array<std::int64_t, PowerDimensionCount> Rating = ClassRatingCentipoints(Profile, State, Classes);
    for (std::size_t Index = 0; Index < Rating.size(); ++Index)
    {
        Whole.Rating[Index] = static_cast<std::int32_t>(std::min<std::int64_t>(Rating[Index], MaxRatingCentipoints));
    }
    return Whole;
}
} // namespace

int32 FModel::Stage() const { return StageWithinGrade(StWithClass(Profile, State, Classes)); }

FText FModel::GradeLine() const
{
    return FText::Format(LOCTEXT("GradeLine", "Grade {0}, stage {1} of 10"), GradeLetter(), FText::AsNumber(Stage()));
}

FText FModel::RatingLine() const
{
    const FText Rating = FText::AsNumber(ProfileRatingCentipoints(StWithClass(Profile, State, Classes)) / CentipointsPerPoint);
    const std::optional<AwakenedGrade> Next = NextGrade(Profile.Grade);
    return Next.has_value() ? FText::Format(LOCTEXT("RatingLine", "Rating {0}. Grade {1} asks for {2}."), Rating, ToText(AwakenedGradeName(*Next)),
                                            FText::AsNumber(RequirementFor(*Next).RatingPoints))
                            : FText::Format(LOCTEXT("RatingTop", "Rating {0}."), Rating);
}

TArray<FText> FModel::TowerLines() const
{
    TArray<FText> Lines;
    if (Moment == EMoment::Morning || Moment == EMoment::QuietMorning)
    {
        Lines.Add(LOCTEXT("TowerWaits", "Its door opens to you on 21 June, the morning after the examination."));
        return Lines;
    }
    Lines.Add(IsTowerOpen() ? LOCTEXT("TowerOpen", "Open to you today.")
                            : FText::Format(LOCTEXT("TowerShut", "Shut until {0}."), DayAndTimeText(Falls.ClosedUntil)));
    Lines.Add(FText::Format(LOCTEXT("BestFloor", "Best floor: {0}"), FText::AsNumber(Falls.BestBossFloor)));
    if (State.HighestLevel > State.Level)
    {
        Lines.Add(FText::Format(LOCTEXT("LevelsBack", "Level {0} today, {1} at your best. {2} to win back: one floor each, or {3} work blocks each."),
                                FText::AsNumber(State.Level), FText::AsNumber(State.HighestLevel), FText::AsNumber(State.HighestLevel - State.Level),
                                FText::AsNumber(ClassWorkBlocksForALevel)));
        Lines.Add(FText::Format(LOCTEXT("WorkDone", "Work done: {0} of {1}"), FText::AsNumber(State.WinBackBlocks), FText::AsNumber(ClassWorkBlocksForALevel)));
    }
    return Lines;
}

TArray<FSkillRow> FModel::Skills() const
{
    TArray<FSkillRow> Rows;
    const AwakenedClassDef* Class = Def();
    if (Class != nullptr)
    {
        const auto Fill = [this](FSkillRow& Row, const std::string& Id)
        {
            Row.Id = UTF8_TO_TCHAR(Id.c_str());
            Row.Rank = ClassSkillRank(State, Id);
            Row.NextCost = ClassRankCost(Row.Rank + 1);
            Row.Effect = ClassRankEffect(Row.Rank);
            Row.NextEffect = ClassRankEffect(Row.Rank + 1);
        };
        for (const ClassSkillDef& Skill : Class->Skills)
        {
            FSkillRow Row;
            Fill(Row, Skill.Id);
            Row.Name = ToText(Skill.Name);
            Row.Words = ToText(Skill.Text);
            Row.Key = FText::AsNumber(Skill.Slot);
            Row.Def = &Skill;
            Rows.Add(Row);
        }
        bool bFourth = false;
        const std::vector<std::string> Usable = ClassUsableSkills(State, Classes, Falls.BestBossFloor);
        for (std::size_t Index = ClassSignatureSkills + 1; Index < Usable.size(); ++Index)
        {
            FSkillRow Row;
            Fill(Row, Usable[Index]);
            for (const ClassBranchDef& Branch : Class->Roads[1])
            {
                if (Branch.AddsSkillId == Usable[Index])
                {
                    Row.Name = ToText(Branch.Name);
                    Row.Words = ToText(Branch.Text);
                }
            }
            for (const ClassSkillDef& Skill : Class->FourthSkills)
            {
                Row.Def = Skill.Id == Usable[Index] ? &Skill : Row.Def;
            }
            Row.Key = LOCTEXT("KeyFour", "4");
            Rows.Add(Row);
            bFourth = true;
        }
        if (!bFourth)
        {
            FSkillRow Row;
            Row.Id = TEXT("fourth");
            Row.Key = LOCTEXT("KeyFour", "4");
            Row.Name = LOCTEXT("Fourth", "A fourth skill");
            Row.Words = FText::Format(LOCTEXT("FourthWhen", "Your second road brings it: beat the boss of floor {0}, or reach level {1} in any way you like."),
                                      FText::AsNumber(ClassRoadGates[1].BossFloor), FText::AsNumber(ClassRoadGates[1].Level));
            Row.bClosed = true;
            Rows.Add(Row);
        }
        FSkillRow Passive;
        Fill(Passive, Class->Passive.Id);
        Passive.Name = ToText(Class->Passive.Name);
        Passive.Words = ToText(Class->Passive.Text);
        Passive.Key = LOCTEXT("KeyPassive", "P");
        Passive.bPassive = true;
        Rows.Add(Passive);
    }
    FSkillRow Gift;
    Gift.Id = TEXT("gift");
    Gift.Name = AbilityName;
    Gift.Words = AbilityWords;
    Gift.Key = LOCTEXT("KeyGift", "G");
    Gift.bGift = true;
    Rows.Add(Gift);
    return Rows;
}

TArray<FRoadRow> FModel::Roads() const
{
    TArray<FRoadRow> Rows;
    const AwakenedClassDef* Class = Def();
    const ClassSheet* Sheet = State.ActiveSheet();
    if (Class == nullptr || Sheet == nullptr)
    {
        return Rows;
    }
    for (std::size_t Index = 0; Index < ClassRoadCount; ++Index)
    {
        FRoadRow Row;
        Row.Road = static_cast<int32>(Index) + 1;
        Row.bOpen = ClassRoadOpen(State, Row.Road, Falls.BestBossFloor);
        Row.When = FText::Format(LOCTEXT("RoadWhen", "Boss of floor {0}, or level {1}"), FText::AsNumber(ClassRoadGates[Index].BossFloor),
                                 FText::AsNumber(ClassRoadGates[Index].Level));
        if (Index < ClassChosenRoads)
        {
            for (const ClassBranchDef& Branch : Class->Roads[Index])
            {
                Row.Choices.Add({UTF8_TO_TCHAR(Branch.Id.c_str()), ToText(Branch.Name), ToText(Branch.Text), Sheet->Roads[Index] == Branch.Id});
            }
        }
        Rows.Add(Row);
    }
    return Rows;
}

TArray<FGearRow> FModel::Gear() const
{
    TArray<FGearRow> Rows;
    const AwakenedClassDef* Class = Def();
    const bool bNew = Moment == EMoment::Morning || Moment == EMoment::QuietMorning;
    const auto Add = [&Rows](const TCHAR* Id, const FText& Slot, const FText& Name, const FText& Quality, const FText& Words, const FText& Compared)
    {
        FGearRow Row;
        Row.Id = Id;
        Row.Slot = Slot;
        Row.bEmpty = Name.IsEmpty();
        Row.Name = Row.bEmpty ? LOCTEXT("GearEmpty", "Empty") : Name;
        Row.Quality = Quality;
        Row.Words = Words;
        Row.Compared = Compared;
        Rows.Add(Row);
    };
    const FText Main = LOCTEXT("SlotMain", "Main tool");
    const FText Second = LOCTEXT("SlotSecond", "Second tool");
    const FText Coat = LOCTEXT("SlotCoat", "Coat");
    const FText Boots = LOCTEXT("SlotBoots", "Boots");
    const FText FitOne = LOCTEXT("SlotFitOne", "First fitting");
    const FText FitTwo = LOCTEXT("SlotFitTwo", "Second fitting");
    const FText Kit = LOCTEXT("SlotKit", "Field kit");
    if (bNew)
    {
        const FText Later = LOCTEXT("GearLater", "Nothing here yet. The first floors and the makers' shops will change that.");
        Add(TEXT("main"), Main, Class != nullptr ? LOCTEXT("FirstTool", "Your first tool") : FText::GetEmpty(),
            Class != nullptr ? LOCTEXT("QualityFirst", "Grade F") : FText::GetEmpty(),
            Class != nullptr ? FText::Format(LOCTEXT("FirstToolWords", "{0} Plain and yours. It never drops, and nobody can take it."), ToText(Class->ToolText))
                             : LOCTEXT("FirstToolOpen", "It comes with your class."),
            FText::GetEmpty());
        Add(TEXT("second"), Second, FText::GetEmpty(), FText::GetEmpty(), Later, FText::GetEmpty());
        Add(TEXT("coat"), Coat, LOCTEXT("OwnClothes", "Your own clothes"), FText::GetEmpty(), LOCTEXT("OwnClothesWords", "Ironed this morning by somebody at home."), FText::GetEmpty());
        Add(TEXT("boots"), Boots, LOCTEXT("SchoolShoes", "School shoes"), FText::GetEmpty(), LOCTEXT("SchoolShoesWords", "They know the way."), FText::GetEmpty());
        Add(TEXT("fit_one"), FitOne, FText::GetEmpty(), FText::GetEmpty(), Later, FText::GetEmpty());
        Add(TEXT("fit_two"), FitTwo, FText::GetEmpty(), FText::GetEmpty(), Later, FText::GetEmpty());
        Add(TEXT("kit"), Kit, FText::GetEmpty(), FText::GetEmpty(), Later, FText::GetEmpty());
        return Rows;
    }
    Add(TEXT("main"), Main, LOCTEXT("GearHammer", "Sounding Hammer"), LOCTEXT("QHammer", "Grade E, finish 3"),
        LOCTEXT("GearHammerWords", "It rings true on sound stone and dull on a crack."),
        LOCTEXT("GearHammerCompare", "In your bag: Yard Hammer, grade E, finish 5. Better finished, same reach, same weight. Made by Rehana, Ispatkar."));
    Add(TEXT("second"), Second, LOCTEXT("GearLine", "Marking Line"), LOCTEXT("QLine", "Grade F, finish 6"),
        LOCTEXT("GearLineWords", "Chalked cord on a brass reel."), LOCTEXT("NothingElse", "Nothing else in your bag fits here."));
    Add(TEXT("coat"), Coat, LOCTEXT("GearCoat", "Canvas Jacket"), LOCTEXT("QCoat", "Grade E, finish 5"),
        LOCTEXT("GearCoatWords", "Waxed canvas with padded elbows. Keeps kiln heat out for a while."), LOCTEXT("NothingElse", "Nothing else in your bag fits here."));
    Add(TEXT("boots"), Boots, LOCTEXT("GearBoots", "Grip Soles"), LOCTEXT("QBoots", "Grade F, finish 4"),
        LOCTEXT("GearBootsWords", "Tyre rubber, cut in ridges. Sure on wet brick."), LOCTEXT("NothingElse", "Nothing else in your bag fits here."));
    Add(TEXT("fit_one"), FitOne, LOCTEXT("GearSpindle", "Brass Spindle"), FText::GetEmpty(),
        LOCTEXT("GearSpindleWords", "A small change to one skill. The fittings are still being designed."), FText::GetEmpty());
    Add(TEXT("fit_two"), FitTwo, FText::GetEmpty(), FText::GetEmpty(), LOCTEXT("FittingFree", "A free place."), FText::GetEmpty());
    Add(TEXT("kit"), Kit, LOCTEXT("GearKit", "3 bandages, 2 lamps"), FText::GetEmpty(), LOCTEXT("GearKitWords", "What you carry onto a floor and may use up."), FText::GetEmpty());
    for (const TowerHangingPiece& Piece : Falls.Hanging)
    {
        const FName Id(UTF8_TO_TCHAR(Piece.GearId.c_str()));
        for (FGearRow& Row : Rows)
        {
            if (Row.Id == Id)
            {
                Row.Hangs = FText::Format(LOCTEXT("Hangs", "It hangs on floor {0}. Beat that boss and it is yours, or the net crew brings it down by {1}."),
                                          FText::AsNumber(Piece.Floor), DateText(Piece.CrewBringsAt));
            }
        }
    }
    return Rows;
}

FText FModel::TakeClass(const FString& ClassId)
{
    const std::string Id(TCHAR_TO_UTF8(*ClassId));
    const FOfferCard* Card = EveryClass.FindByPredicate([&ClassId](const FOfferCard& Entry) { return Entry.ClassId == ClassId; });
    if (Card == nullptr)
    {
        return RefusalText(ClassRefusal::UnknownClass);
    }
    const ClassRefusal Refusal = ChooseFirstClass(State, Classes, Id, ClassHeadStartFor(Card->Band));
    if (Refusal == ClassRefusal::None)
    {
        bOfferOpen = false;
        ActLine = Def() != nullptr ? ToText(Def()->FirstAct) : FText::GetEmpty();
    }
    return RefusalText(Refusal);
}

void FModel::DecideLater() { bOfferOpen = false; }

void FModel::Remember()
{
    constexpr std::size_t Most = 64;
    if (History.size() == Most)
    {
        History.erase(History.begin());
    }
    History.push_back(State);
}

FText FModel::PlacePoint(const PowerDimension Dimension)
{
    Remember();
    const ClassRefusal Refusal = PlaceClassPoints(State, Dimension, 1);
    if (Refusal != ClassRefusal::None)
    {
        History.pop_back();
    }
    return RefusalText(Refusal);
}

FText FModel::RaiseSkill(const FString& SkillId)
{
    Remember();
    const ClassRefusal Refusal = RankClassSkill(State, Classes, TCHAR_TO_UTF8(*SkillId), Falls.BestBossFloor);
    if (Refusal != ClassRefusal::None)
    {
        History.pop_back();
    }
    return RefusalText(Refusal);
}

FText FModel::ChooseRoad(const int32 Road, const FString& BranchId)
{
    Remember();
    const ClassRefusal Refusal = ChooseClassBranch(State, Classes, Road, TCHAR_TO_UTF8(*BranchId), Falls.BestBossFloor);
    if (Refusal != ClassRefusal::None)
    {
        History.pop_back();
    }
    return RefusalText(Refusal);
}

bool FModel::Undo()
{
    if (History.empty())
    {
        return false;
    }
    State = std::move(History.back());
    History.pop_back();
    return true;
}

FLevelUp FModel::ClearNextFloor()
{
    FLevelUp Up;
    if (!HasClass())
    {
        return Up;
    }
    History.clear();
    const std::array<ClassDimensionPoints, PowerDimensionCount> Before = ClassPoints(State, Classes);
    const auto OpenRoads = [this]()
    {
        int32 Open = 0;
        for (int32 Road = 1; Road <= static_cast<int32>(ClassRoadCount); ++Road)
        {
            Open += ClassRoadOpen(State, Road, Falls.BestBossFloor) ? 1 : 0;
        }
        return Open;
    };
    const int32 RoadsBefore = OpenRoads();
    Up.Floor = Falls.BestBossFloor + 1;
    const ClassCredit Credit = CreditTowerClear(State, {TowerClearKind::Boss, Up.Floor, true, 1});
    TowerFloorBeaten(Falls, Up.Floor);
    const std::array<ClassDimensionPoints, PowerDimensionCount> After = ClassPoints(State, Classes);
    for (int32 Index = 0; Index < PowerDimensionCount; ++Index)
    {
        Up.Gains[Index] = After[static_cast<std::size_t>(Index)].Fixed - Before[static_cast<std::size_t>(Index)].Fixed;
    }
    Up.Level = State.Level;
    Up.LevelsGained = Credit.LevelsGained + Credit.LevelsWonBack;
    Up.Xp = Credit.Xp;
    Up.PointsToPlace = PointsToPlace();
    Up.SkillPoints = SkillPoints();
    Up.bRoadOpened = OpenRoads() > RoadsBefore;
    Up.bShown = Up.LevelsGained > 0;
    return Up;
}
} // namespace PWStatus

#undef LOCTEXT_NAMESPACE
