#include "CombatBots.h"

#include <chrono>
#include <iostream>
#include <limits>
#include <new>
#include <utility>

using namespace PerfectWorld;
using namespace CombatBots;

// A tick that starts using the heap aborts at the place where it does.
static bool InCombatStep = false;
void* operator new(std::size_t n)
{
    if (InCombatStep) std::abort();
    if (void* p = std::malloc(n == 0 ? 1 : n)) return p;
    std::abort();
}
void* operator new[](std::size_t n) { return ::operator new(n); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }

namespace
{
constexpr std::uint64_t Seeds = 200;
constexpr std::int32_t ShortestTell = 24;
std::uint64_t Checks = 0;
constexpr std::array<std::string_view, 7> Ids{{
    "encounter.club.bout_easy", "encounter.club.bout_fair", "encounter.club.bout_sharp",
    "encounter.tower.ridge_sentinel", "encounter.tower.ridge_pair", "encounter.tower.weir_pylon", "encounter.tower.weir_pair"}};
const EncounterDef& Def(std::size_t i) { return *FindEncounter(Ids[i]); }

void Check(bool condition, const char* message)
{
    ++Checks;
    if (!condition) { std::cerr << "FAIL: " << message << '\n'; std::exit(1); }
}
std::size_t Count(const CombatEventList& out, CombatEventKind kind)
{
    std::size_t n = 0;
    for (std::size_t i = 0; i < out.Count; ++i) n += out.Items[i].Kind == kind ? 1u : 0u;
    return n;
}
bool Has(const CombatEventList& out, CombatEventKind kind) { return Count(out, kind) != 0; }
bool Helpless(const CombatFight& f)
{
    const auto& p = f.Fighters[0];
    return p.Phase == CombatPhase::Stagger || f.PushTicksLeft > 0 ||
        (p.Phase == CombatPhase::Idle && p.PhaseTick < p.PhaseLength - 1);
}
void Mix(std::uint64_t& h, std::uint64_t n) { h ^= n + 0x9e3779b97f4a7c15ull + (h << 6) + (h >> 2); }

/** Watches a whole fight and fails on anything illegal or unfair, whoever is playing. */
struct Referee
{
    std::uint32_t Now = 0; // never goes back, unlike the fight's own tick
    std::array<std::uint32_t, CombatFighterLimit> TellAt{};
    std::array<std::array<std::string_view, 2>, CombatFighterLimit> Last{};
    std::uint32_t FreeSince = 0, LastContact = 0, HelplessRun = 0;
    std::uint32_t ShortestTellSeen = 9999, ShortestFree = 9999, ShortestGap = 9999, LongestHelpless = 0;
    std::uint64_t Digest = 0;
    std::array<std::array<std::uint32_t, CombatFighterLimit>, CombatFighterLimit> MetAt{}; // this swing, by attacker and target
    std::size_t LastTeller = 0;

    void Step(CombatFight& f, const CombatInput& in, CombatEventList& out)
    {
        const auto resets = f.Resets;
        const auto helpless = Helpless(f);
        InCombatStep = true; StepCombat(f, in, out); InCombatStep = false;
        ++Now;
        Check(Now < 20000, "a test fight goes nowhere");
        Check(IsCombatValid(f), "every tick leaves legal, bounded state with one attacker at most");
        Check(!out.Overflow, "the event list never overflows");
        Check(out.HitPauseMs == 0 || (out.HitPauseMs >= 60 && out.HitPauseMs <= 90), "a hit pause is 60 to 90 ms");
        if (helpless) FreeSince = Now + 1;
        HelplessRun = helpless ? HelplessRun + 1 : 0;
        LongestHelpless = std::max(LongestHelpless, HelplessRun);
        // Drifting out of the ring while staggered starts the touch pause on top; both sides wait it out.
        if (Has(out, CombatEventKind::RingOut)) HelplessRun = 0;
        for (std::size_t i = 0; i < out.Count; ++i)
        {
            const auto& e = out.Items[i];
            Check((e.Tick == f.Tick || f.Resets != resets) && e.Who <= f.Definition.OpponentCount &&
                e.Target <= f.Definition.OpponentCount, "events carry their tick and legal fighters");
            Mix(Digest, e.Tick); Mix(Digest, static_cast<std::uint64_t>(e.Kind)); Mix(Digest, e.Who * 8 + e.Target);
            Mix(Digest, static_cast<std::uint64_t>(e.AmountMilli)); Mix(Digest, static_cast<std::uint64_t>(e.Where.XMm));
            Mix(Digest, static_cast<std::uint64_t>(e.Where.YMm));
            if (e.Kind == CombatEventKind::TellStarted) MetAt[e.Who] = {};
            const auto answered = e.Kind == CombatEventKind::Guarded || e.Kind == CombatEventKind::Parried || e.Kind == CombatEventKind::Dodged;
            if (answered || e.Kind == CombatEventKind::Hit)
            {
                auto& met = answered ? MetAt[e.Target][e.Who] : MetAt[e.Who][e.Target];
                Check(met == 0 || met == Now, "one swing meets one target once");
                met = Now;
            }
            if (e.Who != 0 && e.Kind == CombatEventKind::TellStarted)
            {
                Check(f.Definition.OpponentCount == 1 || e.Who != LastTeller || f.Fighters[3 - e.Who].Phase == CombatPhase::Standby,
                    "two opponents take turns");
                LastTeller = e.Who;
                TellAt[e.Who] = Now;
                const auto& p = f.Fighters[0];
                bool guardable = true;
                for (const auto& m : f.Definition.Moves) if (m.Id == e.MoveId) guardable = m.Guardable;
                // A guard already up cannot parry in time, so its owner must have the breath of a dodge.
                Check(p.StaminaMilli >= (guardable && !p.Guarding ? CombatGuardCostMilli : CombatDodgeCostMilli),
                    "no tell begins that the player cannot pay to answer");
                Check(p.Phase != CombatPhase::Dodge || p.PhaseTick >= 2, "no tell begins in the first two ticks of a dodge");
                auto& last = Last[e.Who];
                Check(f.Definition.MoveCount == 1 || e.MoveId != last[0] || e.MoveId != last[1], "no move comes three times running");
                last = {e.MoveId, last[0]};
            }
            if (e.Who != 0 && e.Kind == CombatEventKind::ActiveStarted)
            {
                ShortestTellSeen = std::min(ShortestTellSeen, Now - TellAt[e.Who]);
                Check(Now - TellAt[e.Who] >= ShortestTell, "every strike follows a whole tell of 24 ticks or more");
            }
            const auto contact = (e.Kind == CombatEventKind::Hit && e.Who != 0) || (e.Kind == CombatEventKind::Guarded && e.Who == 0);
            if (contact && LastContact != Now)
            {
                ShortestFree = std::min(ShortestFree, Now - FreeSince);
                Check(Now - FreeSince >= ShortestTell, "no stun lock: 24 free ticks before anything lands");
                if (LastContact != 0) ShortestGap = std::min(ShortestGap, Now - LastContact);
                LastContact = Now;
            }
        }
        if (f.Resets != resets) { Last = {}; FreeSince = Now; LastTeller = 0; }
    }
    void Merge(const Referee& o)
    {
        ShortestTellSeen = std::min(ShortestTellSeen, o.ShortestTellSeen); ShortestFree = std::min(ShortestFree, o.ShortestFree);
        ShortestGap = std::min(ShortestGap, o.ShortestGap); LongestHelpless = std::max(LongestHelpless, o.LongestHelpless);
    }
};
Referee Season; // the worst of everything seen in the bot fights

CombatInput At(CombatPoint p, std::int32_t facing = 0)
{
    CombatInput in; in.XMm = p.XMm; in.YMm = p.YMm; in.FacingDeci = facing; return in;
}
/** One opponent with one move, that starts its tell on the first tick. */
EncounterDef OneMove(EncounterDef d, const CombatMoveDef& m, CombatPoint opponent, CombatPoint player)
{
    d.Moves[0] = m; d.MoveCount = 1; d.OpponentCount = 1; d.IdleTicks = 1;
    d.Spawn[0] = opponent; d.PlayerStart = player;
    return d;
}
/** A bare fight for exact numbers: no exit, no plating, no push, a fixed opponent 1000 mm ahead. */
EncounterDef Plain(const CombatMoveDef& m)
{
    auto d = OneMove(Def(3), m, {1000, 0}, {0, 0});
    d.HasExit = d.CoversNarrows = false; d.HitPushMm = 0; d.PlatePermille = 1000; d.FixedInPlace = true;
    return d;
}
void TestDefinitionsAndGeometry()
{
    Check(FindEncounter("missing") == nullptr, "an unknown encounter is null");
    for (std::size_t i = 0; i < Ids.size(); ++i)
    {
        Check(IsEncounterValid(Def(i)), "every built-in is valid");
        for (std::size_t m = 0; m < Def(i).MoveCount; ++m) Check(Def(i).Moves[m].TellTicks >= ShortestTell, "no tell under 24 ticks");
    }
    const std::array<std::array<int, 5>, 4> table{{{10, 4, 14, 14000, 9000}, {10, 4, 16, 15000, 9000}, {10, 5, 22, 22000, 9000}, {22, 5, 28, 38000, 24000}}};
    for (std::size_t i = 0; i < 4; ++i)
    {
        const auto& m = PlayerCombatMove(i);
        Check(m.TellTicks == table[i][0] && m.ActiveTicks == table[i][1] && m.RecoveryTicks == table[i][2] &&
            m.DamageMilli == table[i][3] && m.StaminaMilli == table[i][4] && m.ReachMm == 1500 &&
            m.SweepEndDeci - m.SweepStartDeci == 1000 && m.BreaksGuard == (i == 3), "player strikes carry the plan's numbers");
    }
    const auto refuse = [](auto change, const char* why)
    {
        auto d = Def(3); change(d);
        Check(!IsEncounterValid(d), why);
        auto f = StartCombat(d, {}, 1); const auto before = f; CombatEventList out;
        Check(!f.ValidDefinition && f.Outcome == CombatOutcome::Lost, "an invalid definition fails closed");
        StepCombat(f, {}, out);
        Check(f == before && out.Count == 0, "an invalid fight is inert");
    };
    refuse([](EncounterDef& d) { d.Moves[1].TellTicks = 23; }, "a tell of 23 ticks is refused");
    refuse([](EncounterDef& d) { d.MoveCount = 5; }, "too many moves are refused");
    refuse([](EncounterDef& d) { d.OpponentCount = 3; }, "too many opponents are refused");
    refuse([](EncounterDef& d) { d.PlatePermille = 0; }, "an opponent that cannot be hurt is refused");
    refuse([](EncounterDef& d) { d.PlayerStart = {9000, 0}; }, "a start outside the walls is refused");
    refuse([](EncounterDef& d) { d.Moves[1].Id = d.Moves[0].Id; }, "a doubled move id is refused");

    Check(CombatDirection(0) == CombatPoint{10000, 0} && CombatDirection(900) == CombatPoint{0, 10000} &&
        CombatDirection(1800) == CombatPoint{-10000, 0} && CombatDirection(-900) == CombatPoint{0, -10000}, "the four axes are exact");
    for (int angle = 0; angle < 3600; ++angle)
    {
        const auto p = Along({}, angle, 5000);
        Check(std::abs(Signed(CombatFacing({}, p) - angle)) <= 2, "facing inverts direction to a fifth of a degree");
        Check(CombatInArc({}, p, angle, 100, 5001) && !CombatInArc({}, p, angle + 1800, 1400, 5001), "arcs work round the wrap");
    }
    Check(CombatInArc({}, {0, 1000}, 0, 1800, 1000) && !CombatInArc({}, {1501, 0}, 0, 1000, 1500), "arc edges are inclusive, reach is exact");
    constexpr auto Low = std::numeric_limits<std::int32_t>::min(), High = std::numeric_limits<std::int32_t>::max();
    Check(!CombatInArc({Low, 0}, {High, 0}, Low, 3600, 1500), "extreme points cannot overflow");
}
// --- Bots over seeds -------------------------------------------------------------------------------
template <typename Bot>
CombatFight Play(const EncounterDef& d, std::uint64_t seed, Bot bot, Referee& ref, std::uint32_t limit, const CombatEnvelope& e = {})
{
    auto f = StartCombat(d, e, seed);
    CombatEventList out;
    while (f.Outcome == CombatOutcome::Running && ref.Now < limit) ref.Step(f, InputFor(f, bot(f)), out);
    return f;
}
Wish Still(const CombatFight&) { return {}; }
/** Walks in and presses attack. No defence at all. */
Wish Attacker(const CombatFight& f)
{
    Wish w;
    const auto target = f.NextOpponent;
    w.Facing = w.Heading = CombatFacing(f.Fighters[0].Position, f.Fighters[target].Position);
    if (!Near(f.Fighters[0].Position, f.Fighters[target].Position, 1300)) w.PaceMm = RunMm;
    w.Light = true;
    return w;
}

void TestBotsOverSeeds()
{
    for (std::size_t i = 0; i < Ids.size(); ++i)
    {
        std::uint64_t swung = 0, swungHits = 0, swungTicks = 0;
        std::uint64_t won = 0, untouched = 0, lost = 0, passed = 0, ticks = 0, idleTicks = 0;
        std::uint32_t slowest = 0;
        for (std::uint64_t seed = 0; seed < Seeds; ++seed)
        {
            Referee ref, again, idle, pass, swing;
            const auto s = Play(Def(i), seed, Attacker, swing, 9000); // reported, not judged: tuning
            swung += s.Outcome == CombatOutcome::Won; swungHits += static_cast<std::uint64_t>(s.Metrics.HitsTaken); swungTicks += swing.Now;
            const auto f = Play(Def(i), seed, Careful, ref, 9000);
            const auto g = Play(Def(i), seed, Careful, again, 9000);
            Check(f == g && ref.Digest == again.Digest && ResultOf(f) == ResultOf(g), "the same fight twice is the same in every field and event");
            const auto clean = f.Metrics.HitsTaken == 0 && f.Metrics.DamageTakenMilli == 0 && f.Fighters[1].Touches == 0;
            won += f.Outcome == CombatOutcome::Won; untouched += clean; ticks += f.Tick; slowest = std::max(slowest, f.Tick);
            const auto n = Play(Def(i), seed, Still, idle, 9000);
            lost += n.Outcome == CombatOutcome::Lost && n.Resets == 0; idleTicks += n.Tick;
            if (f.Outcome != CombatOutcome::Won || !clean)
                std::cerr << Ids[i] << " seed " << seed << " outcome " << static_cast<int>(f.Outcome) << " tick " << f.Tick << " hits "
                    << f.Metrics.HitsTaken << " blocks " << f.Metrics.Blocks << " touches " << f.Fighters[0].Touches << ':' << f.Fighters[1].Touches << '\n';
            if (Def(i).HasExit)
            {
                const auto p = Play(Def(i), seed, Passer, pass, 9000);
                Check(p.Metrics.DamageDealtMilli == 0 && p.Metrics.HitsLanded == 0, "the passer never strikes");
                passed += p.Outcome == CombatOutcome::Passed;
                if (p.Outcome != CombatOutcome::Passed)
                    std::cerr << Ids[i] << " seed " << seed << " not passed, hits " << p.Metrics.HitsTaken << " blocks " << p.Metrics.Blocks << '\n';
            }
            for (const auto& r : {ref, idle, pass}) Season.Merge(r);
        }
        std::cout << Ids[i] << ": careful won " << won << '/' << Seeds << " (untouched " << untouched << ", mean "
            << ticks / Seeds << " ticks, slowest " << slowest << "); idle lost " << lost << '/' << Seeds << " (mean " << idleTicks / Seeds << ')';
        if (Def(i).HasExit) std::cout << "; passed " << passed << '/' << Seeds;
        std::cout << "; attack only won " << swung << '/' << Seeds << " (mean " << swungTicks / Seeds << " ticks, " << swungHits / Seeds << " hits taken)";
        std::cout << std::endl;
        Check(won == Seeds, "the careful bot wins every seed without preparation");
        Check(untouched == Seeds, "and is never hit, blocked through or touched");
        Check(lost == Seeds, "the idle bot loses every seed before the reset");
        Check(!Def(i).HasExit || passed == Seeds, "every exit can be reached without a strike");
    }
}
// --- Fairness --------------------------------------------------------------------------------------
enum class Start { Fresh, Spent, InLight, InHeavy };
constexpr std::array<std::int32_t, 9> Breaths{{0, 2999, 3000, 6000, 14399, 19999, 20000, 23000, 100000}};
struct Plan { int Kind = 0; std::int32_t At = 0, Deci = 0; }; // 0 dodge, 1 guard, 2 run; ticks since the tell began
/** Plays one answer to one strike. True when it is over and nothing was even blocked. */
bool Answers(const EncounterDef& d, Start start, const Plan& plan)
{
    auto f = StartCombat(d, {}, 1);
    // The least breath with which this move may begin at all.
    if (start == Start::Spent) f.Fighters[0].StaminaMilli = d.Moves[0].Guardable ? CombatGuardCostMilli : CombatDodgeCostMilli;
    CombatEventList out;
    for (std::int32_t tick = 0; tick < 400; ++tick)
    {
        Wish w;
        w.Facing = CombatFacing(f.Fighters[0].Position, f.Fighters[1].Position);
        w.Light = tick == 0 && start == Start::InLight; w.Heavy = tick == 0 && start == Start::InHeavy;
        if (plan.Kind == 0 && tick == plan.At) { w.Dodge = true; w.DodgeDeci = CombatAngle(w.Facing + plan.Deci); }
        if (plan.Kind == 1) w.Guard = tick >= plan.At;
        if (plan.Kind == 2 && tick >= plan.At) { w.PaceMm = RunMm; w.Heading = w.Facing + plan.Deci; }
        StepCombat(f, InputFor(f, w), out);
        if (tick == 0) Check(f.Fighters[1].Phase == CombatPhase::Tell, "the tell begins on the first tick");
        if (f.Metrics.HitsTaken != 0 || f.Metrics.Blocks != 0) return false;
        if (f.Fighters[1].Phase == CombatPhase::Recovery || f.Fighters[1].Phase == CombatPhase::Stagger) return true;
    }
    return false;
}
bool AnyAnswer(const EncounterDef& d, Start start, int kind, std::int32_t first)
{
    const auto last = d.Moves[0].TellTicks + d.Moves[0].ActiveTicks;
    if (kind == 2)
    {
        for (int turn = 0; turn < 3600; turn += 300) if (Answers(d, start, {kind, first, turn})) return true;
        return false;
    }
    for (auto at = first; at < last; at += 2) // finer than the 14 safe ticks of a dodge and the 8 of a parry
        for (int turn = 0; turn < (kind == 0 ? 3600 : 1); turn += 900) if (Answers(d, start, {kind, at, 1800 + turn})) return true;
    return false;
}
/** What a player was doing when the opponent became ready to strike. */
struct Busy { bool Guard = false, Dodge = false; std::int32_t DodgeTurn = 0, Breath = CombatMeterMax; };
/** The fight up to the first tick of the tell. The opponent chooses when that is. */
CombatFight UntilTell(EncounterDef d, const Busy& busy)
{
    constexpr std::uint32_t Ready = 40;
    d.IdleTicks = Ready; d.WalkMmPerSecond = 0;
    auto f = StartCombat(d, {}, 1); Referee ref; CombatEventList out;
    f.Fighters[0].StaminaMilli = busy.Breath;
    while (f.Fighters[1].Phase != CombatPhase::Tell)
    {
        Wish w; w.Facing = CombatFacing(f.Fighters[0].Position, f.Fighters[1].Position);
        w.Guard = busy.Guard;
        w.Dodge = busy.Dodge && f.Tick + 1 == Ready; w.DodgeDeci = CombatAngle(w.Facing + busy.DodgeTurn);
        ref.Step(f, InputFor(f, w), out);
        if (busy.Dodge && ref.Now > Ready + CombatDodgeTicks) break; // it dodged out of reach
        Check(ref.Now < 400, "a tired player who holds the guard button does not stall the fight");
    }
    return f;
}
/** From the first tick of a tell: a held guard button stays down until the player reacts. */
bool AnswersFrom(CombatFight f, bool held, const Plan& plan, std::int32_t reaction)
{
    CombatEventList out;
    for (std::int32_t tick = 1; tick < 200; ++tick)
    {
        Wish w; w.Facing = CombatFacing(f.Fighters[0].Position, f.Fighters[1].Position);
        w.Guard = held && tick < reaction;
        if (plan.Kind == 0 && tick == plan.At) { w.Dodge = true; w.DodgeDeci = CombatAngle(w.Facing + plan.Deci); }
        if (plan.Kind == 1 && tick >= plan.At) w.Guard = true;
        if (plan.Kind == 2 && tick >= plan.At) { w.PaceMm = RunMm; w.Heading = w.Facing + plan.Deci; }
        StepCombat(f, InputFor(f, w), out);
        if (f.Metrics.HitsTaken != 0 || f.Metrics.Blocks != 0) return false;
        if (f.Fighters[1].Phase == CombatPhase::Recovery || f.Fighters[1].Phase == CombatPhase::Stagger) return true;
    }
    return false;
}
bool AnyAnswerFrom(const CombatFight& f, bool held, std::int32_t reaction)
{
    const auto& m = f.Definition.Moves[0];
    for (int turn = 0; turn < 3600; turn += 300) if (AnswersFrom(f, held, {2, reaction, turn}, reaction)) return true;
    for (auto at = reaction + 1; at <= m.TellTicks + m.ActiveTicks; ++at)
    {
        if (m.Guardable && AnswersFrom(f, held, {1, at, 0}, reaction)) return true;
        for (int turn = 0; turn < 3600; turn += 900) if (AnswersFrom(f, held, {0, at, turn}, reaction)) return true;
    }
    return false;
}
/** The player is already holding the guard button, with any breath, or has just begun a dodge. */
void TestBusyPlayers()
{
    constexpr std::int32_t Reaction = 12;
    std::array<int, Breaths.size()> guard{};
    int places = 0, dodging = 0, dodges = 0;
    for (std::size_t i = 0; i < Ids.size(); ++i) for (std::size_t j = 0; j < Def(i).MoveCount; ++j)
    {
        const auto& m = Def(i).Moves[j];
        if (m.Feint) continue;
        const auto centre = Def(i).FixedInPlace ? Def(i).Spawn[0] : CombatPoint{};
        for (const auto distance : {700, 1000, 1500, 2100}) for (int bearing = 0; bearing < 3600; bearing += 900)
        {
            const auto player = Along(centre, bearing, distance);
            auto d = OneMove(Def(i), m, centre, player);
            if (!IsEncounterValid(d) || !Near(centre, player, m.ReachMm + CombatBodyMm)) continue;
            // A lone move that cannot be guarded is always begun; two make the opponent wait for breath.
            if (!m.Guardable) { d.Moves[1] = m; d.Moves[1].Id = "move.test.again"; d.MoveCount = 2; }
            ++places;
            for (std::size_t b = 0; b < Breaths.size(); ++b)
            {
                Busy busy; busy.Guard = true; busy.Breath = Breaths[b];
                const auto found = AnyAnswerFrom(UntilTell(d, busy), true, Reaction);
                guard[b] += found;
            }
            for (const auto breath : {23000, CombatMeterMax}) for (int turn = 0; turn < 3600; turn += 900)
            {
                Busy busy; busy.Dodge = true; busy.DodgeTurn = turn; busy.Breath = breath;
                const auto f = UntilTell(d, busy);
                if (f.Fighters[0].Phase != CombatPhase::Dodge) continue; // out of reach, or out of breath for this move
                ++dodges; dodging += AnyAnswerFrom(f, false, Reaction);
            }
        }
    }
    std::cout << "Busy players: guard button held in " << places << " places, answered with breath";
    for (std::size_t b = 0; b < Breaths.size(); ++b) std::cout << ' ' << Breaths[b] << ": " << guard[b];
    std::cout << "; dodge begun just before the tell " << dodging << '/' << dodges << std::endl;
    for (const auto n : guard) Check(n == places, "a held guard always leaves an answer, whatever the breath");
    Check(places > 60 && dodges > 100 && dodging == dodges, "so does a dodge begun as the opponent makes ready");
}
/** Every move of every encounter from a ring of places, answered only after 12 ticks (0.24 s) of tell. */
void TestNothingIsUnavoidable()
{
    constexpr std::int32_t Reaction = 12;
    std::array<int, 4> open{}, places{};
    int cases = 0, dodged = 0, other = 0;
    for (std::size_t i = 0; i < Ids.size(); ++i) for (std::size_t j = 0; j < Def(i).MoveCount; ++j)
    {
        const auto& m = Def(i).Moves[j];
        if (m.Feint) continue;
        const auto centre = Def(i).FixedInPlace ? Def(i).Spawn[0] : CombatPoint{};
        for (const auto distance : {700, 1000, 1500, 2100, 2700}) for (int bearing = 0; bearing < 3600; bearing += 450)
        {
            const auto player = Along(centre, bearing, distance);
            const auto d = OneMove(Def(i), m, centre, player);
            const auto anywhere = d.CoversNarrows && m.OpensWeakPoint;
            if (!IsEncounterValid(d) || (!anywhere && !Near(centre, player, m.ReachMm + m.LungeMm + CombatBodyMm))) continue;
            ++cases;
            const auto dodge = AnyAnswer(d, Start::Fresh, 0, Reaction);
            const auto second = (m.Guardable && AnyAnswer(d, Start::Fresh, 1, Reaction)) || AnyAnswer(d, Start::Fresh, 2, Reaction);
            dodged += dodge; other += second;
            if (!dodge || !second) std::cerr << m.Id << " at " << distance << " bearing " << bearing << " dodge " << dodge << " other " << second << '\n';
            for (const auto start : {Start::Spent, Start::InLight, Start::InHeavy})
            {
                bool found = false;
                for (int kind = 0; kind < 3 && !found; ++kind) found = AnyAnswer(d, start, kind, Reaction);
                ++places[static_cast<std::size_t>(start)];
                open[static_cast<std::size_t>(start)] += found;
            }
        }
    }
    std::cout << "Fairness: " << cases << " move/place cases; dodged " << dodged << ", parried or run from " << other
        << "; with the least breath a move may begin at " << open[1] << '/' << places[1] << "; caught in a light " << open[2] << '/' << places[2]
        << "; caught in a heavy " << open[3] << '/' << places[3] << std::endl;
    Check(cases > 300 && dodged == cases, "every opponent move can be dodged from everywhere it can start");
    Check(other == cases, "and can also be parried or run from");
    Check(open[1] == places[1], "with the least breath there is still an answer");
    Check(open[2] == places[2], "a light started with the tell never dooms the player");
}
/** With its back in a corner and the least breath, a player still has an answer to every ridge move. */
void TestCorners()
{
    int cases = 0, answered = 0;
    for (std::size_t j = 0; j < Def(3).MoveCount; ++j)
        for (const auto player : {CombatPoint{-4500, -1800}, CombatPoint{-4500, 1800}, CombatPoint{3480, -1800}, CombatPoint{3480, 1800}})
            for (const auto distance : {700, 1000, 1400}) for (const auto bearing : {100, 450, 800})
            {
                const auto x = player.XMm < 0 ? distance : -distance, y = player.YMm < 0 ? distance : -distance;
                const auto d = OneMove(Def(3), Def(3).Moves[j], {player.XMm + CombatDirection(bearing).XMm * x / 10000,
                    player.YMm + CombatDirection(bearing).YMm * y / 10000}, player);
                Check(IsEncounterValid(d), "the corner is inside the walls");
                ++cases;
                bool found = false;
                for (int kind = 0; kind < 3 && !found; ++kind) found = AnyAnswer(d, Start::Spent, kind, 12);
                answered += found;
            }
    std::cout << "Corners: " << answered << '/' << cases << " answered with the least breath" << std::endl;
    Check(answered == cases, "a corner is no death trap");
}
void TestAssistance()
{
    CombatEnvelope e; e.TellPermille = 1500; e.ParryTicks = 16; e.IncomingDamagePermille = 500; e.FrozenReserve = 10;
    for (std::size_t i = 0; i < Ids.size(); ++i) for (std::uint64_t seed = 0; seed < 20; ++seed)
    {
        Referee ref;
        const auto f = Play(Def(i), seed, Careful, ref, 9000, e);
        Check(f.Outcome == CombatOutcome::Won && f.Metrics.HitsTaken == 0 && ref.ShortestTellSeen >= 36, "assistance keeps every fight winnable, with longer tells");
    }
}
/** Helpless players, to look for stun locks: one that never lets go of its guard, one that raises it
 * far too early for every blow until it breaks, one that swings. */
void TestNoStunLock()
{
    Referee worst;
    std::uint64_t broken = 0;
    for (std::size_t i = 0; i < Ids.size(); ++i) for (std::uint64_t seed = 0; seed < Seeds; ++seed)
    {
        const auto face = [](const CombatFight& f)
        {
            Wish w; w.Facing = CombatFacing(f.Fighters[0].Position, f.Fighters[f.NextOpponent].Position); return w;
        };
        const auto turtle = [&](const CombatFight& f)
        {
            auto w = face(f); w.Guard = true; return w;
        };
        const auto flincher = [&](const CombatFight& f)
        {
            broken += f.Fighters[0].Phase == CombatPhase::Stagger && f.Fighters[0].PhaseTick == 0;
            // It wastes its breath on dodges between blows, then hides behind the guard for the whole tell.
            auto w = face(f); w.Guard = Threat(f) != 0; w.Dodge = !w.Guard; w.DodgeDeci = f.Tick % 2 * 1800; return w;
        };
        const auto masher = [&](const CombatFight& f) { auto w = face(f); w.Light = f.Tick % 5 == 0; w.Heavy = f.Tick % 170 < 2; return w; };
        Referee a, b, c;
        const auto held = Play(Def(i), seed, turtle, a, 9000);
        Check(held.Outcome == CombatOutcome::Lost && held.Resets == 0, "holding the guard for ever loses; it does not stall");
        Play(Def(i), seed, flincher, c, 1500); worst.Merge(c);
        Play(Def(i), seed, masher, b, 1500);
        worst.Merge(a); worst.Merge(b);
    }
    worst.Merge(Season);
    std::cout << "Fair fight over " << Seeds << " seeds: shortest tell " << worst.ShortestTellSeen << " ticks, fewest free ticks before a blow "
        << worst.ShortestFree << ", least time between blows " << worst.ShortestGap << ", longest time unable to act "
        << worst.LongestHelpless << ", guards broken " << broken << std::endl;
    Check(broken > 100, "the search did break guards");
    Check(worst.LongestHelpless <= CombatPlayerStaggerTicks, "nobody is held longer than one guard break");
}
// --- Exact rules -----------------------------------------------------------------------------------
void TestPlayerTiming()
{
    auto d = Plain(Def(3).Moves[1]); d.Spawn[0] = {4000, 0}; // out of reach: nothing disturbs the player
    d.FixedInPlace = false; d.WalkMmPerSecond = 0;
    Referee ref; CombatEventList out;
    auto f = StartCombat(d, {}, 1);
    auto& p = f.Fighters[0];
    auto in = At({});
    in.Light = true; ref.Step(f, in, out); in.Light = false;
    Check(p.Phase == CombatPhase::Tell && p.StaminaMilli == 91000, "a light starts at once and costs 9000");
    for (int i = 0; i < 9; ++i) ref.Step(f, in, out);
    Check(p.Phase == CombatPhase::Tell, "nine more ticks of startup");
    in.Dodge = true; in.DodgeDeci = 900; ref.Step(f, in, out); in.Dodge = false;
    Check(p.Phase == CombatPhase::Active, "it strikes on tick ten, and a dodge cannot cancel it");
    for (int i = 0; i < 4; ++i) ref.Step(f, in, out);
    Check(p.Phase == CombatPhase::Dodge && p.StaminaMilli == 71000, "the remembered dodge starts in recovery and costs 20000");
    CombatPoint pushed;
    for (int i = 0; i < 25; ++i) { pushed.XMm += f.Motion.PushMm.XMm; pushed.YMm += f.Motion.PushMm.YMm; ref.Step(f, in, out); }
    pushed.XMm += f.Motion.PushMm.XMm; pushed.YMm += f.Motion.PushMm.YMm;
    Check(p.Phase == CombatPhase::Dodge && pushed == CombatPoint{0, 2600}, "a dodge asks for exactly 2600 mm");
    ref.Step(f, in, out);
    Check(p.Phase == CombatPhase::Idle, "and is over after 26 ticks");
    for (int i = 0; i < CombatRegenDelayTicks - 1; ++i) ref.Step(f, in, out);
    Check(p.StaminaMilli == 71000, "nothing returns for forty idle ticks");
    ref.Step(f, in, out);
    Check(p.StaminaMilli == 71500, "then 500 a tick");

    for (const int late : {12, 13}) // a press is remembered for 12 ticks
    {
        f = StartCombat(d, {}, 1); in = At({});
        in.Light = true; ref.Step(f, in, out); in.Light = false;
        while (f.Tick < static_cast<std::uint32_t>(29 - late - 1)) ref.Step(f, in, out);
        in.Light = true; ref.Step(f, in, out); in.Light = false;
        while (f.Tick < 29) ref.Step(f, in, out);
        Check((p.Phase == CombatPhase::Tell && p.MoveIndex == 1) == (late == 12), "a light pressed 12 ticks early chains, 13 is forgotten");
    }
    f = StartCombat(d, {}, 1); in = At({}); in.Light = true;
    std::array<int, 3> seen{};
    for (int i = 0; i < 95; ++i) { ref.Step(f, in, out); if (Has(out, CombatEventKind::TellStarted) && p.PhaseTick == 0) ++seen[static_cast<std::size_t>(p.MoveIndex)]; }
    Check(seen == std::array<int, 3>{1, 1, 1} && f.Metrics.StaminaSpentMilli == 27000, "the light chain is three strikes in 95 ticks");
    f = StartCombat(d, {}, 1); in = At({}); in.Light = true; ref.Step(f, in, out); in.Light = false;
    while (p.Phase != CombatPhase::Idle) ref.Step(f, in, out);
    in.Heavy = true; ref.Step(f, in, out); in.Heavy = false; in.Light = true;
    while (p.MoveIndex == 3) ref.Step(f, in, out);
    ref.Step(f, in, out);
    Check(p.MoveIndex == 0, "a heavy ends the chain");
    f = StartCombat(d, {}, 1); in = At({}); in.Heavy = true; ref.Step(f, in, out); in.Heavy = false; in.Guard = in.Dodge = true;
    for (int i = 0; i < 26; ++i) { ref.Step(f, in, out); Check(p.MoveIndex == 3 && !p.Guarding, "a heavy is committed for 22 and 5 ticks"); }
    ref.Step(f, in, out);
    Check(p.Phase == CombatPhase::Dodge, "until its recovery");

    f = StartCombat(d, {}, 1); in = At({}); in.Guard = true; ref.Step(f, in, out);
    Check(p.Guarding && p.StaminaMilli == 97000 && f.ParryArmed, "raising the guard costs 3000");
    for (int i = 0; i < 200; ++i) ref.Step(f, in, out);
    Check(p.StaminaMilli == 97000, "a held guard costs no more and lets nothing return");
    for (const int down : {19, 20})
    {
        in.Guard = false; for (int i = 0; i < down; ++i) ref.Step(f, in, out);
        in.Guard = true; ref.Step(f, in, out);
        Check(f.ParryArmed == (down == 20), "a parry needs the guard down for 20 ticks");
    }
    p.StaminaMilli = 2999; in.Guard = false; ref.Step(f, in, out); in.Guard = true; ref.Step(f, in, out);
    Check(!p.Guarding, "a guard that cannot be paid for does not rise");
}
/** Between strikes a guard needs the breath of a dodge behind it. With a strike coming, 3000 is enough. */
void TestGuardWithoutBreath()
{
    auto d = Plain(Def(3).Moves[1]); d.IdleTicks = 400;
    for (const auto breath : {22999, 23000})
    {
        auto f = StartCombat(d, {}, 1); auto& p = f.Fighters[0]; Referee ref; CombatEventList out;
        p.StaminaMilli = breath; auto in = At({}); in.Guard = true; ref.Step(f, in, out);
        Check(p.Guarding == (breath == 23000) && p.StaminaMilli == (breath == 23000 ? 20000 : 22999),
            "between strikes a guard rises only if a dodge's breath is left after it, and a refusal is free");
        if (breath == 23000) { p.StaminaMilli = 19999; ref.Step(f, in, out); Check(!p.Guarding, "and sinks when it is not"); }
        for (int i = 0; i < 60; ++i) { ref.Step(f, in, out); Check(!p.Guarding, "holding the button does not raise it again"); }
        Check(p.StaminaMilli > 23000, "stamina returns under a held button");
        in.Guard = false; ref.Step(f, in, out); in.Guard = true; ref.Step(f, in, out);
        Check(p.Guarding && f.ParryArmed, "a new press does");
    }
    d.IdleTicks = 1; // the tell is under way, so the last breath may be spent on a parry
    auto f = StartCombat(d, {}, 1); Referee ref; CombatEventList out;
    f.Fighters[0].StaminaMilli = 3000;
    while (f.Metrics.Parries + f.Metrics.HitsTaken + f.Metrics.Blocks == 0)
    {
        auto in = At({}); in.Guard = f.Tick >= 26; ref.Step(f, in, out);
    }
    Check(f.Metrics.Parries == 1 && f.Fighters[0].StaminaMilli == 0, "the last 3000 buys a parry");
    auto in = At({}); in.Guard = true; ref.Step(f, in, out);
    Check(!f.Fighters[0].Guarding, "and the guard sinks once the strike has been met");
}
/** Runs a plain fight, with guard pressed `held` ticks before the strike meets the player. */
CombatFight Struck(const EncounterDef& d, const CombatEnvelope& e, int held, CombatEventList& out, std::int32_t facing = 0, std::int32_t stamina = -1)
{
    auto f = StartCombat(d, e, 1); Referee ref;
    if (stamina >= 0) f.Fighters[0].StaminaMilli = stamina;
    auto in = At({}, facing);
    const auto contact = static_cast<std::uint32_t>((d.Moves[0].TellTicks * e.TellPermille + 999) / 1000 + 1);
    while (f.Tick < contact) { in.Guard = held >= 0 && static_cast<int>(contact - f.Tick) - 1 <= held; ref.Step(f, in, out); }
    return f;
}
void TestGuardParryBalance()
{
    const auto thrust = Def(3).Moves[1];
    const auto d = Plain(thrust);
    CombatEventList out;
    Check(Struck(d, {}, -1, out).Metrics.DamageTakenMilli == 18000, "an unanswered thrust does its whole damage");
    for (const int window : {8, 12, 16}) for (const int held : {0, window, window + 1})
    {
        CombatEnvelope e; e.ParryTicks = window;
        const auto f = Struck(d, e, held, out);
        Check((f.Metrics.Parries == 1) == (held <= window), "a parry is a guard pressed at most 8, 12 or 16 ticks before");
        if (held <= window) Check(f.Metrics.DamageTakenMilli == 0 && f.Fighters[1].BalanceMilli == 20000, "it takes nothing, and 20000 of balance");
        else Check(f.Metrics.DamageTakenMilli == 3600 && f.Fighters[0].StaminaMilli == 97000 - 14400, "a late guard takes 20%, stamina the rest");
    }
    Check(Struck(d, {}, 0, out, 700).Metrics.Parries == 1 && Struck(d, {}, 0, out, 701).Metrics.HitsTaken == 1, "the guard covers 140 degrees in front");
    auto f = Struck(d, {}, 20, out, 0, 15000);
    Check(Has(out, CombatEventKind::GuardBroken) && f.Fighters[0].Phase == CombatPhase::Stagger && f.Fighters[0].PhaseLength == 45 &&
        f.Fighters[0].StaminaMilli == 0, "empty stamina breaks the guard for 45 ticks");
    auto hard = thrust; hard.BreaksGuard = true;
    Struck(Plain(hard), {}, 20, out);
    Check(Has(out, CombatEventKind::GuardBroken), "a guard-breaking move breaks a full guard");
    hard = thrust; hard.Guardable = false;
    Check(Struck(Plain(hard), {}, 0, out).Metrics.HitsTaken == 1, "what cannot be guarded cannot be parried");
    CombatEnvelope soft; soft.IncomingDamagePermille = 500;
    f = Struck(d, soft, -1, out);
    Check(f.Metrics.DamageTakenMilli == 9000 && ResultOf(f).Assistance.IncomingDamagePermille == 500, "assistance lowers damage and is recorded");

    auto weak = d; weak.OpponentBalanceMilli = 20000;
    f = Struck(weak, {}, 0, out); Referee ref;
    Check(f.Fighters[1].Phase == CombatPhase::Stagger, "no balance left staggers the opponent");
    for (int i = 0; i < 59; ++i) ref.Step(f, At({}), out);
    Check(f.Fighters[1].Phase == CombatPhase::Stagger, "for 60 ticks");
    ref.Step(f, At({}), out);
    Check(f.Fighters[1].Phase != CombatPhase::Stagger && f.Fighters[1].BalanceMilli == 20000, "then its balance is full again");

    for (const int early : {2, 3, 16, 17}) // untouchable from tick 3 to tick 16 of a dodge
    {
        f = StartCombat(d, {}, 1); const auto contact = static_cast<std::uint32_t>(thrust.TellTicks + 1);
        while (f.Tick < contact)
        {
            auto in = At({}); in.Dodge = static_cast<int>(contact - f.Tick) - 1 == early; ref.Step(f, in, out);
        }
        Check((f.Metrics.HitsTaken == 0) == (early == 3 || early == 16), "the safe ticks of a dodge are exactly 3 to 16");
        Check(f.Metrics.Dodges == (f.Metrics.HitsTaken == 0 ? 1 : 0), "a strike slipped is counted");
    }
}
/** Damage of one strike by the player on an opponent in a given state. */
CombatFight Strike(const EncounterDef& d, int press, CombatEventList& all, void (*prepare)(CombatFight&) = nullptr)
{
    auto f = StartCombat(d, {}, 1); Referee ref; CombatEventList out;
    auto in = At(d.PlayerStart, CombatFacing(d.PlayerStart, d.Spawn[0]));
    in.Light = press == 0; in.Heavy = press == 3;
    ref.Step(f, in, out); in.Light = in.Heavy = false;
    if (prepare != nullptr) prepare(f);
    do ref.Step(f, in, all); while (f.Metrics.HitsLanded == 0 && !Has(all, CombatEventKind::Guarded) && f.Tick < 40);
    return f;
}
void TestStrikesOnOpponents()
{
    auto slow = Def(3).Moves[1]; slow.TellTicks = 300;
    auto d = Plain(slow);
    CombatEventList out;
    Check(Strike(d, 0, out).Metrics.DamageDealtMilli == 14000 && Strike(d, 3, out).Metrics.DamageDealtMilli == 38000, "whole damage without plating");
    d.PlatePermille = 250;
    Check(Strike(d, 0, out).Metrics.DamageDealtMilli == 3500, "plating passes its share");
    const auto stagger = [](CombatFight& f)
    { auto& a = f.Fighters[1]; a.Phase = CombatPhase::Stagger; a.PhaseTick = 0; a.PhaseLength = 60; };
    Check(Strike(d, 0, out, stagger).Metrics.DamageDealtMilli == 21000, "a stagger opens the plating and adds half");
    d.PlatePermille = 1000; d.HoldsGuard = true;
    auto f = Strike(d, 0, out);
    Check(f.Metrics.DamageDealtMilli == 2800 && f.Metrics.HitsLanded == 0, "a guarded light does a fifth");
    f = Strike(d, 3, out);
    Check(Has(out, CombatEventKind::GuardBroken) && f.Fighters[1].Phase == CombatPhase::Stagger, "a heavy breaks the guard");
    d.HoldsGuard = false; d.LinkedBarrier = true; d.OpponentCount = 2; d.Spawn[1] = {4000, 1000};
    Check(Strike(d, 0, out).Metrics.DamageDealtMilli == 7000, "a linked barrier halves damage");
    Check(Strike(d, 0, out, [](CombatFight& g) { g.BarrierDownTicks = 100; }).Metrics.DamageDealtMilli == 14000, "until it is down");
    d.OpponentResolveMilli = 7000;
    Check(Strike(d, 0, out).Outcome == CombatOutcome::Won, "one of a linked pair in standby wins");
    d.LinkedBarrier = false;
    f = Strike(d, 3, out);
    Check(f.Outcome == CombatOutcome::Running && f.Fighters[1].Phase == CombatPhase::Standby && f.NextOpponent == 2, "without a link both must fall");
}
void TestBarrierComesBack()
{
    auto d = Plain(Def(3).Moves[1]); d.LinkedBarrier = true; d.OpponentCount = 2; d.Spawn[1] = {4000, 1000};
    CombatEventList out;
    auto f = Struck(d, {}, 0, out); Referee ref;
    Check(Has(out, CombatEventKind::BarrierDown) && f.BarrierDownTicks == 250, "a parry drops the barrier for 250 ticks");
    for (int i = 0; i < 249; ++i) ref.Step(f, At({-4000, 0}), out);
    Check(f.BarrierDownTicks == 1, "all 250 of them");
    ref.Step(f, At({-4000, 0}), out);
    Check(f.BarrierDownTicks == 0, "then it is back");
}
void TestWeakPoints()
{
    // The sentinel's right shoulder opens after a chime. The player dodges the chime at its side.
    auto d = Plain(Def(3).Moves[0]); d.Moves[0].LungeMm = 0; d.PlatePermille = 500;
    CombatEventList out; Referee ref;
    auto f = StartCombat(d, {}, 1);
    const CombatPoint side = Along(d.Spawn[0], 900, 900); // the opponent faces -X, its right is +Y
    while (f.Fighters[1].Phase != CombatPhase::Recovery)
    {
        auto in = At(f.Fighters[1].Phase == CombatPhase::Active ? CombatPoint{-4000, 0} : CombatPoint{}); ref.Step(f, in, out);
    }
    Check(Has(out, CombatEventKind::WeakPointOpened) && f.Fighters[1].WeakTicksLeft == 60, "a finished chime opens the shoulder for 60 ticks");
    auto front = f;
    auto in = At(side, 2700); in.Light = true;
    for (int i = 0; i < 58; ++i) ref.Step(f, in, out);
    Check(f.Fighters[1].Latches == 1 && f.Fighters[1].WeakTicksLeft == 0, "two strikes in one opening are one latch");
    Check(f.Metrics.DamageDealtMilli == 14000 + 7500, "the first passes the plating whole, the second does not");
    in = At({0, 0}); in.Light = true;
    for (int i = 0; i < 20; ++i) ref.Step(front, in, out);
    Check(front.Metrics.HitsLanded == 1 && front.Fighters[1].Latches == 0, "a strike from the front is no latch");
}
void TestTouchBout()
{
    CombatEventList out; Referee ref;
    auto quick = Def(0).Moves[2]; quick.TellTicks = 24; quick.LungeMm = 0;
    auto d = OneMove(Def(0), quick, {1000, 0}, {0, 0}); d.FixedInPlace = true;
    auto f = StartCombat(d, {}, 1);
    auto in = At({});
    while (f.Metrics.HitsTaken == 0) ref.Step(f, in, out);
    Check(f.Fighters[1].Touches == 1 && Has(out, CombatEventKind::Touch) && f.Metrics.DamageTakenMilli == 0, "a clean jab is a touch and costs no resolve");
    // The next blow leaves a whole tell after the pause, and presses inside the pause wait.
    const auto touched = f.Tick;
    std::uint32_t acted = 0;
    while (f.Fighters[1].Phase != CombatPhase::Tell)
    {
        in.Light = f.Tick == touched + 35; ref.Step(f, in, out);
        if (acted == 0 && f.Fighters[0].Phase == CombatPhase::Tell) acted = f.Tick;
    }
    Check(acted == touched + CombatTouchPauseTicks + 1, "the player cannot act for 40 ticks after a touch");
    Check(f.Tick > touched + CombatTouchPauseTicks, "and the coach tells nothing before that");

    // Both strikes land on the same tick: nobody scores.
    f = StartCombat(d, {}, 1); in = At({});
    while (f.Metrics.HitsTaken == 0) { in.Light = f.Tick == 14; ref.Step(f, in, out); }
    Check(f.Metrics.DoubleTouches == 1 && f.Fighters[0].Touches == 0 && f.Fighters[1].Touches == 0 && !Has(out, CombatEventKind::Touch),
        "two touches in one tick count for nobody");
    // A waiting coach is guarded; a heavy opens it and the next light counts.
    d.IdleTicks = 400; f = StartCombat(d, {}, 1); in = At({}); in.Light = true; ref.Step(f, in, out); in.Light = false;
    for (int i = 0; i < 40; ++i) ref.Step(f, in, out);
    Check(f.Fighters[0].Touches == 0, "a guarded strike is never a touch");
    in.Heavy = true; ref.Step(f, in, out); in.Heavy = false;
    while (f.Fighters[1].Phase != CombatPhase::Stagger) ref.Step(f, in, out);
    Check(f.Fighters[0].Touches == 0, "nor is the blow that breaks the guard");
    in.Light = true; while (f.Fighters[1].Phase == CombatPhase::Stagger) ref.Step(f, in, out);
    Check(f.Fighters[0].Touches == 1, "the one after it counts");

    d = Def(0); d.OpponentCount = 1; d.IdleTicks = 400; f = StartCombat(d, {}, 1); in = At({-3001, 0});
    for (int i = 0; i < 99; ++i) ref.Step(f, in, out);
    Check(f.Fighters[1].Touches == 0, "99 ticks outside the ring are free");
    ref.Step(f, in, out);
    Check(f.Fighters[1].Touches == 1 && Has(out, CombatEventKind::RingOut), "the hundredth costs a touch");
}
void TestWaitingAndReset()
{
    CombatEventList out;
    auto f = StartCombat(Def(5), {}, 3); Referee ref;
    const auto start = f;
    while (f.Resets == 0 && ref.Now < 9001) ref.Step(f, At({-11000, 0}), out);
    Check(ref.Now == 9000 && Has(out, CombatEventKind::Reset) && f.Outcome == CombatOutcome::Running, "waiting out of reach wins nothing: reset after 9000 ticks");
    auto fresh = f; fresh.Resets = 0; fresh.InputDigest = start.InputDigest;
    Check(fresh == start && f.InputDigest != start.InputDigest && ResultOf(f).Resets == 1, "everything starts again except the digest and the count");
}
void TestPassingRules()
{
    // At the weir the shutter opens after one three-bell sweep.
    auto d = Def(5); d.PlayerStart = {3000, 1400};
    for (const bool clean : {true, false})
    {
        auto f = StartCombat(d, {}, 1); Referee ref; CombatEventList out;
        auto in = At(d.PlayerStart, CombatFacing(d.PlayerStart, d.Spawn[0]));
        in.XMm = 3600; ref.Step(f, in, out);
        Check(f.Outcome == CombatOutcome::Running, "a closed exit lets nobody through");
        in.XMm = 3000;
        while (f.BlindTicksLeft == 0)
        {
            in.Guard = clean ? Threat(f) != 0 && TicksToContact(f, 1) <= 4 : false; ref.Step(f, in, out);
        }
        in.Guard = false;
        Check((f.Metrics.HitsTaken == 0) == clean && IsCombatExitOpen(f) == clean, "a blow taken keeps the exit shut, a parry does not");
        in.XMm = 3499; ref.Step(f, in, out); in.XMm = 3500; ref.Step(f, in, out);
        Check((f.Outcome == CombatOutcome::Passed) == clean, "crossing it unbroken passes");
        if (clean) continue;
        in.XMm = 3000; while (f.BlindTicksLeft > 0) ref.Step(f, in, out);
        Check(!f.PassBroken, "when the arc closes the next cycle starts clean");
    }
}
void TestEndingsAndExtremes()
{
    CombatEventList out;
    auto slow = Def(3).Moves[1];
    auto d = Plain(slow); d.OpponentResolveMilli = 1000;
    for (const int resolve : {1000, 100000}) // both strikes land on tick 31
    {
        auto f = StartCombat(d, {}, 1); f.Fighters[0].ResolveMilli = resolve; Referee ref;
        auto in = At({});
        while (f.Outcome == CombatOutcome::Running) { in.Light = f.Tick == 20; ref.Step(f, in, out); }
        Check(f.Tick == 31 && f.Metrics.HitsLanded == 1 && f.Metrics.HitsTaken == 1, "both strikes land in one tick");
        Check(f.Outcome == (resolve == 1000 ? CombatOutcome::Lost : CombatOutcome::Won), "player down comes before opponent finished");
        const auto over = f; StepCombat(f, in, out);
        Check(f == over && out.Count == 0, "a finished fight never changes again");
    }
    constexpr auto Low = std::numeric_limits<std::int32_t>::min(), High = std::numeric_limits<std::int32_t>::max();
    auto f = StartCombat(Def(4), {}, 1); Referee ref;
    CombatInput in; in.XMm = Low; in.YMm = High; in.FacingDeci = Low; in.DodgeDeci = High; in.Dodge = true;
    ref.Step(f, in, out);
    Check(f.Fighters[0].Position == CombatPoint{-CombatArenaMm, CombatArenaMm}, "wild samples are clamped");
    CombatEnvelope e; e.FrozenReserve = High; e.TellPermille = High; e.ParryTicks = Low; e.IncomingDamagePermille = Low;
    f = StartCombat(Def(0), e, 1);
    Check(f.StaminaMaxMilli == 115000 && f.Envelope.TellPermille == 1500 && f.Envelope.ParryTicks == 8 &&
        f.Envelope.IncomingDamagePermille == 250, "the envelope is clamped to what the plan allows");
    e = {}; e.TellPermille = 1500; f = StartCombat(Def(2), e, 1);
    while (f.Fighters[1].Phase != CombatPhase::Tell) ref.Step(f, At({-1000, 0}), out);
    Check(f.Fighters[1].PhaseLength >= 36, "assistance lengthens every tell");
}
void TestSweptContactsAndBlockers()
{
    // A body that runs clean through a thrust line between two samples is still met by it.
    auto d = Plain(Def(3).Moves[1]); CombatEventList out; Referee ref;
    auto f = StartCombat(d, {}, 1);
    while (f.Tick < 30) ref.Step(f, At({0, -900}), out);
    // The aim locked on y=-900; cross its line from one side to the other in a single tick.
    const auto line = CombatFacing(d.Spawn[0], {0, -900});
    ref.Step(f, At(Along(Along(d.Spawn[0], line, 1000), line + 900, 900)), out);
    Check(f.Metrics.HitsTaken == 1, "a fast body cannot step through a strike");

    for (const auto shape : {CombatBlockerShape::Round, CombatBlockerShape::Square})
    {
        d = Def(3); d.Moves[0].Id = "move.test.far"; d.MoveCount = 1; d.CoversNarrows = false; d.Moves[0].ReachMm = 100; d.Moves[0].LungeMm = 0;
        d.Spawn[0] = {2500, 0}; d.PlayerStart = {-2500, 0};
        d.Blockers[0] = {{0, 0}, 500, shape}; d.BlockerCount = 1;
        Check(IsEncounterValid(d), "a blocker is legal");
        f = StartCombat(d, {}, 1);
        for (int i = 0; i < 400; ++i)
        {
            ref.Step(f, At(d.PlayerStart), out);
            Check(!Near(f.Fighters[1].Position, {0, 0}, 500 + CombatBodyMm), "an opponent never walks into a blocker");
        }
        Check(Near(f.Fighters[1].Position, d.PlayerStart, 1000), "it walks round it");
    }
}
void TestOpponentMovement()
{
    CombatEventList out;
    auto d = Def(0); d.IdleTicks = 400; d.Spawn[0] = {2800, 0}; d.PlayerStart = {-2800, 0};
    auto f = StartCombat(d, {}, 1); Referee ref;
    for (int i = 0; i < 50; ++i) ref.Step(f, At(d.PlayerStart), out);
    Check(f.Fighters[1].Position == CombatPoint{1100, 0}, "the coach walks 1700 mm in a second");
    d.Spawn[0] = {1000, 0}; f = StartCombat(d, {}, 1); Referee back;
    auto at = CombatPoint{0, 0};
    for (int i = 0; i < 100; ++i) { at.XMm -= WalkMm; back.Step(f, At(at), out); }
    Check(Near(f.Fighters[1].Position, at, 950), "and closes in on a player who backs away");

    for (const std::size_t i : {0u, 1u, 2u, 3u}) for (std::size_t j = 0; j < Def(i).MoveCount; ++j)
    {
        // The player steps from one side to the other, so the aim always has somewhere to go.
        const auto one = OneMove(Def(i), Def(i).Moves[j], {1000, 0}, {-100, 0});
        f = StartCombat(one, {}, 1); Referee r;
        const auto& a = f.Fighters[1];
        std::int32_t locked = -1; int turned = 0;
        while (a.Phase != CombatPhase::Recovery && f.Metrics.HitsTaken == 0)
        {
            const auto facing = a.FacingDeci;
            r.Step(f, At({-100, a.PhaseLength - a.PhaseTick > 18 ? -900 : 900}), out);
            const auto moved = std::abs(Signed(a.FacingDeci - facing));
            Check(moved <= one.TurnDeciPerTick, "an opponent turns no faster than its rate");
            if (a.Phase == CombatPhase::Tell && a.PhaseLength - a.PhaseTick > CombatAimLockTicks) { turned += moved > 0; continue; }
            if (locked < 0) locked = facing;
            Check(a.FacingDeci == locked, "and not at all from 6 ticks before its strike to the end of it");
        }
        Check(turned > 5, "it does follow before that");
    }

    auto jab = Def(0).Moves[2];
    d = OneMove(Def(0), jab, {2000, 0}, {-1500, 0}); d.WalkMmPerSecond = 0;
    f = StartCombat(d, {}, 1); Referee lunge;
    while (f.Fighters[1].Phase != CombatPhase::Recovery && f.Metrics.HitsTaken == 0) lunge.Step(f, At(d.PlayerStart), out);
    Check(f.Fighters[1].Position == CombatPoint{500, 0}, "the jab advances exactly 1500 mm");
    d.PlayerStart = {1000, 0}; d.TouchBout = false; f = StartCombat(d, {}, 1); Referee stop;
    while (f.Fighters[1].Phase != CombatPhase::Recovery) stop.Step(f, At(d.PlayerStart), out);
    Check(!Near(f.Fighters[1].Position, d.PlayerStart, 2 * CombatBodyMm) && f.Fighters[1].Position.XMm < 2000, "but stops at a body in the way");
}
void TestRidgeNarrows()
{
    CombatEventList out;
    int struck = 0, spared = 0, far = 0;
    for (const bool blind : {false, true}) for (int x = -4200; x <= 3400; x += 400) for (int y = -1800; y <= 1800; y += 200)
    {
        const CombatPoint at{x, y};
        auto d = OneMove(Def(3), Def(3).Moves[0], {0, 0}, at); d.WalkMmPerSecond = 0; // the reach alone, not the pursuit
        if (Near(at, d.Spawn[0], 2 * CombatBodyMm)) continue;
        auto f = StartCombat(d, {}, 1); Referee ref;
        f.Fighters[1].FacingDeci = 1800;
        if (blind) f.BlindTicksLeft = d.BlindTicks;
        CombatPoint push;
        for (int i = 0; i < 80; ++i)
        {
            ref.Step(f, At(at), out);
            push.XMm += f.Motion.PushMm.XMm; push.YMm += f.Motion.PushMm.YMm;
        }
        const auto strip = blind && y >= d.ExitMinYMm && y <= d.ExitMaxYMm;
        const auto hit = f.Metrics.HitsTaken == 1;
        if (strip) { Check(!hit, "the leeward strip is safe while the arc is blind"); ++spared; }
        else if (x >= d.NarrowsMinXMm) { Check(hit, "otherwise the chime reaches the whole narrows"); ++struck; }
        else if (!hit) ++far;
        if (hit) Check(push == CombatPoint{-1000, 0}, "a hit asks for a push of 1000 mm back down the ridge");
        else Check(push == CombatPoint{}, "no hit, no push");
    }
    // The strip shelters from the chime alone.
    for (const std::size_t move : {1u, 2u}) for (const int ticks : {0, 125})
    {
        auto open = OneMove(Def(3), Def(3).Moves[move], {0, 1400}, {-900, 1400}); open.WalkMmPerSecond = 0;
        auto g = StartCombat(open, {}, 1); g.BlindTicksLeft = ticks; Referee r;
        for (int i = 0; i < 40; ++i) r.Step(g, At(open.PlayerStart), out);
        Check(g.Metrics.HitsTaken == 1, "a thrust or a shove lands in the leeward strip, blind arc or not");
    }
    // Slipping behind the sentinel once its aim is locked is no shelter either.
    auto d = OneMove(Def(3), Def(3).Moves[0], {0, 0}, {-1200, 0}); d.WalkMmPerSecond = 0;
    auto f = StartCombat(d, {}, 1); Referee ref;
    while (f.Fighters[1].Phase != CombatPhase::Recovery)
    {
        const auto& a = f.Fighters[1];
        const auto late = a.Phase == CombatPhase::Active || (a.Phase == CombatPhase::Tell && a.PhaseLength - a.PhaseTick <= CombatAimLockTicks);
        Check(f.Metrics.HitsTaken == 0 || a.PhaseTick == a.PhaseLength - 1, "behind it, the gust arrives with the last tick");
        ref.Step(f, At(late ? CombatPoint{2500, 0} : d.PlayerStart), out);
    }
    Check(f.Metrics.HitsTaken == 1, "but it does arrive");
    std::cout << "Narrows: struck " << struck << ", spared in the strip " << spared << ", out of reach " << far << std::endl;
    Check(struck > 300 && spared > 50 && far > 50, "all three kinds of place were tried");
}
void TestFinishedBeforePassed()
{
    for (const int resolve : {1000, 100000})
    {
        auto d = Plain(Def(3).Moves[1]); d.OpponentResolveMilli = resolve;
        d.HasExit = true; d.ExitXMm = 200; d.ExitMinYMm = -500; d.ExitMaxYMm = 500;
        auto f = StartCombat(d, {}, 1); f.BlindTicksLeft = d.BlindTicks; Referee ref; CombatEventList out;
        auto in = At({}); in.Light = true;
        while (f.Tick < 10) { ref.Step(f, in, out); in.Light = false; }
        in.XMm = 200; ref.Step(f, in, out);
        Check(f.Metrics.HitsLanded == 1 && f.Outcome == (resolve == 1000 ? CombatOutcome::Won : CombatOutcome::Passed),
            "a strike that finishes the fight comes before the crossing in the same tick");
    }
}
// --- Frame rate ------------------------------------------------------------------------------------
/** Plays through the sampler the way the presenter does, with frames of the given lengths. */
template <typename Lengths>
CombatFight Present(const EncounterDef& d, std::uint64_t seed, Lengths length, Referee& ref)
{
    auto f = StartCombat(d, {}, seed);
    CombatSampler s; CombatEventList out;
    Wish w;
    bool tap = false;
    std::uint32_t seen = 9999;
    for (std::uint32_t frame = 0; f.Outcome == CombatOutcome::Running && ref.Now < 9000; ++frame)
    {
        if (seen != ref.Now) // the picture has moved on, so the player thinks again
        {
            seen = ref.Now; w = Careful(f);
            tap = w.Light && !tap; // down for one picture and up for the next: a tap, so a light
        }
        QueueCombatFrame(s, length(frame), {tap, w.Guard, w.Dodge, w.DodgeDeci});
        CombatInput in;
        while (f.Outcome == CombatOutcome::Running && TakeCombatTick(s, in))
        {
            const auto body = MoveBody(f, w);
            in.XMm = body.XMm; in.YMm = body.YMm; in.FacingDeci = CombatAngle(w.Facing);
            ref.Step(f, in, out);
            PauseCombat(s, out.HitPauseMs);
        }
    }
    return f;
}
void TestFrameRate()
{
    // Up to one tick a frame, a bot that reads the screen every frame plays the very same fight.
    std::uint64_t compared = 0, slowWon = 0, slow = 0;
    for (std::size_t i = 0; i < Ids.size(); ++i) for (std::uint64_t seed = 0; seed < 20; ++seed)
    {
        Referee base;
        const auto want = Present(Def(i), seed, [](std::uint32_t) { return 20u; }, base);
        Check(want.Outcome == CombatOutcome::Won, "the bot also wins through the sampler");
        for (int rate = 0; rate < 5; ++rate)
        {
            Referee ref;
            const auto got = Present(Def(i), seed, [=](std::uint32_t n)
                { return rate == 0 ? 4u : rate == 1 ? 7u : rate == 2 ? 10u : rate == 3 ? 16u + n % 2 : 1u + n * 7919 % 20; }, ref);
            Check(got == want && ref.Digest == base.Digest, "240, 144, 100, 60 and uneven frames per second give one identical fight");
            ++compared;
        }
        // Slower than a tick the picture itself is late, so presses are too; the rules still hold.
        for (const auto ms : {25u, 33u, 50u})
        {
            Referee ref;
            slowWon += Present(Def(i), seed, [=](std::uint32_t) { return ms; }, ref).Outcome == CombatOutcome::Won; ++slow;
        }
    }
    // The same tick inputs cut into any frames, up to the five-tick cap, are the same fight.
    for (const auto ms : {5u, 20u, 50u, 100u})
    {
        CombatSampler s; std::uint32_t ticks = 0, light = 0, heavy = 0, guard = 0;
        for (std::uint32_t t = 0; t < 6000; t += ms)
        {
            const auto block = t / 100 % 10; // the buttons change every 100 ms only
            QueueCombatFrame(s, ms, {block == 1 || (block >= 4 && block <= 7), block == 9, false, 0});
            CombatInput in;
            while (TakeCombatTick(s, in)) { ++ticks; light += in.Light; heavy += in.Heavy; guard += in.Guard; }
        }
        Check(ticks == 300 && light == 6 && heavy == 6 && guard == 30, "taps, holds and guards are counted in ticks, not frames");
    }
    CombatSampler s; CombatInput in;
    QueueCombatFrame(s, 5000, {}); int ticks = 0; while (TakeCombatTick(s, in)) ++ticks;
    Check(ticks == 5, "a long frame gives five ticks and drops the rest");
    QueueCombatFrame(s, 7, {false, true, true, 450}); Check(!TakeCombatTick(s, in), "no tick is due yet");
    QueueCombatFrame(s, 13, {});
    Check(TakeCombatTick(s, in) && in.Guard && in.Dodge && in.DodgeDeci == 450, "presses between ticks are held for the next one");
    QueueCombatFrame(s, 20, {}); Check(TakeCombatTick(s, in) && !in.Guard && !in.Dodge, "and taken once");
    PauseCombat(s, 60); PauseCombat(s, 80);
    QueueCombatFrame(s, 79, {true, false, false, 0}); Check(!TakeCombatTick(s, in), "a hit pause stops the rules");
    QueueCombatFrame(s, 21, {}); Check(TakeCombatTick(s, in) && in.Light, "a press during the pause is kept");
    std::cout << "Frame rate: " << compared << " fights identical at 240, 144, 100, 60 and uneven fps; at 40, 30 and 20 fps the bot still won "
        << slowWon << '/' << slow << std::endl;
}
// --- Random and pinned -----------------------------------------------------------------------------
std::uint64_t Random(std::uint64_t& x) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return x; }
void TestRandomFights()
{
    std::uint64_t rng = 0x51a9b04d, ticks = 0;
    std::array<int, 4> outcomes{};
    int resets = 0;
    for (int trial = 0; trial < 10000; ++trial)
    {
        auto d = Def(static_cast<std::size_t>(trial) % Ids.size());
        if (trial % 10 == 9) d.MaxTicks = 200;
        CombatEnvelope e; e.FrozenReserve = static_cast<int>(Random(rng) % 7) + 4;
        auto f = StartCombat(d, e, Random(rng));
        Referee ref; CombatEventList out; Wish w;
        const bool jumps = trial % 4 == 3; // some presenters lie about where the body is
        while (f.Outcome == CombatOutcome::Running && ref.Now < 1000)
        {
            const auto r = Random(rng);
            if (r % 16 == 0) { w.Heading = static_cast<int>(r >> 8) % 3600; w.PaceMm = (r >> 40) % 3 == 0 ? 0 : RunMm; }
            w.Facing = (r >> 20) % 4 == 0 ? static_cast<int>(r >> 24) % 7200 : CombatFacing(f.Fighters[0].Position, f.Fighters[1].Position);
            w.Light = (r >> 32) % 8 == 0; w.Heavy = (r >> 35) % 32 == 0; w.Dodge = (r >> 41) % 32 == 0;
            if ((r >> 47) % 12 == 0) w.Guard = !w.Guard;
            w.DodgeDeci = static_cast<int>(r >> 50) - 8000;
            auto in = InputFor(f, w);
            if (jumps && r % 50 == 1) { in.XMm = static_cast<int>(Random(rng) % 30000) - 15000; in.YMm = static_cast<int>(Random(rng) % 30000) - 15000; }
            ref.Step(f, in, out);
        }
        ++outcomes[static_cast<std::size_t>(f.Outcome)]; resets += f.Resets != 0; ticks += ref.Now;
    }
    std::cout << "Random fights: 10000, " << ticks << " ticks; won " << outcomes[1] << ", lost " << outcomes[2] << ", passed " << outcomes[3]
        << ", still going at 1000 ticks " << outcomes[0] << ", with a reset " << resets << std::endl;
    Check(outcomes[1] > 0 && outcomes[2] > 0 && resets > 0, "random play reaches wins, losses and resets");
}
/** SP-3 and ET-1 must leave these as they are. Only a wanted change of rule, number or bot may move them. */
void TestPinnedDigests()
{
    struct Pin { std::uint64_t Input, Events; };
    constexpr std::array<Pin, 7> pins{{
        {0x4f607f7180dc7ee4ull, 0x758f3194548d6005ull}, {0x601b9e7b81f231f0ull, 0xcd62c6715a725b7full},
        {0x6014ea9b892c0f2eull, 0x00496932f3b30e83ull}, {0x4cfc8bcd696dbf20ull, 0xca8df95d5be331f7ull},
        {0x7698c01e318f295cull, 0xd4b4cbdae57f6434ull}, {0xa14587f9ffee239dull, 0xd21fdc66fa334ca3ull},
        {0x0bc9610efa5e789cull, 0xe583ec7f506b0ca9ull}}};
    bool same = true;
    for (std::size_t i = 0; i < Ids.size(); ++i)
    {
        Referee ref;
        const auto f = Play(Def(i), 7, Careful, ref, 9000);
        same = same && f.InputDigest == pins[i].Input && ref.Digest == pins[i].Events;
        if (f.InputDigest != pins[i].Input || ref.Digest != pins[i].Events)
            std::cerr << std::hex << "{0x" << f.InputDigest << "ull, 0x" << ref.Digest << "ull}," << std::dec << ' ' << Ids[i] << '\n';
    }
    Check(same, "the seven encounters give their pinned digests");
    auto f = StartCombat(Def(0), {}, 7), g = StartCombat(Def(0), {}, 8);
    Check(f.InputDigest != g.InputDigest, "the digest knows the seed");
    g = f; CombatEventList out; auto in = At({}); StepCombat(f, in, out); in.Guard = true; StepCombat(g, in, out);
    Check(f.InputDigest != g.InputDigest, "and every button");
}
} // namespace

int main()
{
    using Test = void (*)();
    constexpr std::array<std::pair<const char*, Test>, 24> tests{{
        {"DefinitionsAndGeometry", TestDefinitionsAndGeometry},
        {"PlayerTiming", TestPlayerTiming},
        {"GuardWithoutBreath", TestGuardWithoutBreath},
        {"GuardParryBalance", TestGuardParryBalance},
        {"StrikesOnOpponents", TestStrikesOnOpponents},
        {"BarrierComesBack", TestBarrierComesBack},
        {"WeakPoints", TestWeakPoints},
        {"TouchBout", TestTouchBout},
        {"WaitingAndReset", TestWaitingAndReset},
        {"PassingRules", TestPassingRules},
        {"EndingsAndExtremes", TestEndingsAndExtremes},
        {"SweptContactsAndBlockers", TestSweptContactsAndBlockers},
        {"OpponentMovement", TestOpponentMovement},
        {"RidgeNarrows", TestRidgeNarrows},
        {"FinishedBeforePassed", TestFinishedBeforePassed},
        {"BotsOverSeeds", TestBotsOverSeeds},
        {"NothingIsUnavoidable", TestNothingIsUnavoidable},
        {"BusyPlayers", TestBusyPlayers},
        {"Corners", TestCorners},
        {"Assistance", TestAssistance},
        {"NoStunLock", TestNoStunLock},
        {"FrameRate", TestFrameRate},
        {"RandomFights", TestRandomFights},
        {"PinnedDigests", TestPinnedDigests}}};
    for (const auto& [name, test] : tests)
    {
        const auto start = std::chrono::steady_clock::now();
        test();
        std::cout << name << ": passed, " << std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count() << " ms" << std::endl;
    }
    std::cout << "CombatRulesTests passed (" << Checks << " checks)" << std::endl;
}
