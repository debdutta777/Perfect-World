#include "HallBots.h"

#include <chrono>
#include <iostream>
#include <new>
#include <utility>

using namespace PerfectWorld;
using namespace HallBots;

// A tick that starts using the heap aborts at the place where it does.
static bool InHallStep = false;
void* operator new(std::size_t n)
{
    if (InHallStep) std::abort();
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

void Check(bool condition, const char* message)
{
    ++Checks;
    if (!condition) { std::cerr << "FAIL: " << message << '\n'; std::exit(1); }
}
bool Has(const CombatEventList& out, CombatEventKind kind)
{
    for (std::size_t i = 0; i < out.Count; ++i) if (out.Items[i].Kind == kind) return true;
    return false;
}
const EncounterDef& Def(HallStage stage) { return *FindEncounter(HallEncounterId(stage)); }

/** Watches a run and fails on anything illegal or unfair, whoever is playing. */
struct Referee
{
    std::uint32_t Now = 0, FreeSince = 0;
    std::array<std::uint32_t, CombatFighterLimit> TellAt{};
    std::array<std::uint32_t, HallStageCount> StageTicks{};
    std::uint32_t ShortestTellSeen = 9999, ShortestFree = 9999, Lashes = 0, Charges = 0, Crashes = 0, Wedges = 0, Blinded = 0, Slipped = 0, Parries = 0;
    std::array<std::int32_t, HallStageCount> StageHits{};
    std::uint32_t Waiting = 0, LongestWait = 0; // the only opponent of a fight stands idle

    void Step(HallRun& run, const HallInput& in, HallEvents& out)
    {
        const auto stage = static_cast<std::size_t>(run.Stage);
        const auto fighting = IsHallFighting(run);
        const auto before = run;
        const auto& was = before.Fight.Fighters[0];
        const auto helpless = fighting && (was.Phase == CombatPhase::Stagger || before.Fight.PushTicksLeft > 0);
        InHallStep = true; StepHall(run, in, out); InHallStep = false;
        ++Now;
        Check(IsHallValid(run), "every tick leaves a legal run with one attacker at most");
        Check(!out.Combat.Overflow, "the event list never overflows");
        if (out.StageBegan) FreeSince = Now;
        if (!fighting) return;
        ++StageTicks[stage];
        StageHits[stage] += run.HitsTaken - before.HitsTaken;
        if (helpless) FreeSince = Now + 1;
        const auto& f = run.Fight;
        Waiting = f.Definition.OpponentCount == 1 && f.Fighters[1].Phase == CombatPhase::Idle ? Waiting + 1 : 0;
        LongestWait = std::max(LongestWait, Waiting);
        for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
        {
            const auto& a = f.Fighters[i];
            const auto& b = before.Fight.Fighters[i];
            if (a.Phase == CombatPhase::Active && b.Phase == CombatPhase::Active)
                Check(a.FacingDeci == b.FacingDeci, "nothing turns once it has started to strike");
            if (CombatBodyOf(f, i) == 0) continue;
            const auto inset = CombatBodyOf(f, i) - CombatBodyMm;
            Check(a.Position.XMm >= f.Definition.ArenaMin.XMm + inset && a.Position.XMm <= f.Definition.ArenaMax.XMm - inset &&
                a.Position.YMm >= f.Definition.ArenaMin.YMm + inset && a.Position.YMm <= f.Definition.ArenaMax.YMm - inset,
                "a whole body stays inside the walls, not only its middle");
        }
        for (std::size_t i = 0; i < out.Combat.Count; ++i)
        {
            const auto& e = out.Combat.Items[i];
            Crashes += e.Kind == CombatEventKind::Crashed; Wedges += e.Kind == CombatEventKind::Wedged;
            Blinded += e.Kind == CombatEventKind::Blinded; Slipped += e.Kind == CombatEventKind::Dodged; Parries += e.Kind == CombatEventKind::Parried;
            if (e.Who != 0 && e.Kind == CombatEventKind::TellStarted)
            {
                TellAt[e.Who] = Now; Lashes += e.MoveId == "move.roller.tail_lash"; Charges += e.MoveId == "move.roller.charge";
            }
            if (e.Who != 0 && e.Kind == CombatEventKind::ActiveStarted)
            {
                ShortestTellSeen = std::min(ShortestTellSeen, Now - TellAt[e.Who]);
                Check(Now - TellAt[e.Who] >= ShortestTell, "every strike follows a whole tell of 24 ticks or more");
            }
            if (e.Who != 0 && e.Kind == CombatEventKind::Hit)
            {
                ShortestFree = std::min(ShortestFree, Now - FreeSince);
                Check(Now - FreeSince >= ShortestTell, "24 free ticks before anything lands");
            }
        }
    }
};
/** The floor from one of its fights on, as if the ones before had been finished. */
HallRun Begin(HallWay way, HallStage stage, std::uint64_t seed, const CombatEnvelope& e = {})
{
    auto run = StartHall(way, e, seed);
    run.Stage = stage; run.StagesCleared = static_cast<std::int32_t>(stage);
    return run;
}
template <typename Bot>
HallRun Play(HallWay way, std::uint64_t seed, Bot bot, Referee& ref, const CombatEnvelope& e = {}, HallStage first = HallStage::Runner, bool only = false)
{
    auto run = Begin(way, first, seed, e);
    // Everybody walks on to the floor somewhere else.
    Student s; s.At = {static_cast<std::int32_t>(seed * 7919 % 9001) - 4500, static_cast<std::int32_t>(seed * 104729 % 6001) - 3000};
    HallEvents out;
    while (run.Outcome == HallOutcome::Running && (!only || run.Stage == first))
    {
        const auto in = InputFor(run, s, bot(run)); ref.Step(run, in, out); Check(ref.Now < 30000, "a run ends");
    }
    return run;
}
struct Table
{
    std::uint64_t Cleared = 0, Top = 0, Clean = 0, Ticks = 0, Score = 0;
    std::int32_t Lowest = 1000, Best = 0, Stages = 0;
    std::uint64_t Struck = 0;
    std::array<std::uint64_t, HallStageCount> StageTicks{};
};
template <typename Bot> Table Season(const char* name, HallWay way, Bot bot)
{
    Table t; Referee all; std::array<std::int32_t, HallStageCount> hits{}; int falls = 0;
    for (std::uint64_t seed = 0; seed < Seeds; ++seed)
    {
        Referee ref;
        const auto run = Play(way, seed, bot, ref);
        const auto score = HallScoreOf(run);
        t.Cleared += run.Outcome == HallOutcome::Cleared; t.Top += score.Total == 1000; t.Clean += run.HitsTaken == 0 && run.Falls == 0;
        t.Ticks += run.FightTicks; t.Score += static_cast<std::uint64_t>(score.Total); t.Lowest = std::min(t.Lowest, score.Total); t.Best = std::max(t.Best, score.Total);
        t.Struck += static_cast<std::uint64_t>(run.HitsLanded);
        t.Stages = std::max(t.Stages, run.StagesCleared); falls += run.Falls;
        for (std::size_t i = 0; i < HallStageCount; ++i) { t.StageTicks[i] += ref.StageTicks[i]; hits[i] += ref.StageHits[i]; }
        all.Lashes += ref.Lashes; all.Charges += ref.Charges; all.Crashes += ref.Crashes; all.Wedges += ref.Wedges; all.Slipped += ref.Slipped; all.Parries += ref.Parries;
        all.ShortestTellSeen = std::min(all.ShortestTellSeen, ref.ShortestTellSeen); all.ShortestFree = std::min(all.ShortestFree, ref.ShortestFree);
    }
    std::cout << name << ": cleared " << t.Cleared << '/' << Seeds << ", top score " << t.Top << ", clean " << t.Clean << ", mean score " << t.Score / Seeds
        << " (lowest " << t.Lowest << "), mean ticks " << t.Ticks / Seeds << " by fight";
    for (const auto n : t.StageTicks) std::cout << ' ' << n / Seeds;
    std::cout << "; hits"; for (const auto n : hits) std::cout << ' ' << n;
    std::cout << "; falls " << falls << ", furthest " << t.Stages << "; per run x100: slipped " << all.Slipped * 100 / Seeds << " parried " << all.Parries * 100 / Seeds
        << " crashes " << all.Crashes * 100 / Seeds << " wedges " << all.Wedges * 100 / Seeds << " charges " << all.Charges * 100 / Seeds << " lashes " << all.Lashes * 100 / Seeds
        << "; shortest tell " << all.ShortestTellSeen << " free " << all.ShortestFree << std::endl;
    return t;
}
void TestSeasons()
{
    const auto bamboo = Season("bamboo", HallWay::Bamboo, Fighter);
    const auto lamp = Season("lamp", HallWay::Lamp, Lampbearer);
    Check(bamboo.Cleared == Seeds && bamboo.Clean == Seeds, "a careful fighter clears the floor on every seed, never hit");
    Check(lamp.Cleared == Seeds && lamp.Clean == Seeds, "so does a careful student who never strikes");
    Check(bamboo.Top == Seeds && lamp.Top == Seeds, "and both reach the same top score of 1,000");
    Check(bamboo.Struck > 0 && lamp.Struck == 0, "the way of the lamp lands no blow at all");
    Check(lamp.Ticks * 100 <= bamboo.Ticks * 125 && bamboo.Ticks * 100 <= lamp.Ticks * 125, "the two ways take the same time within a quarter");
    const auto beginner = Season("beginner, bamboo", HallWay::Bamboo, Beginner(Fighter));
    const auto shy = Season("beginner, lamp", HallWay::Lamp, Beginner(Lampbearer));
    for (const auto& t : {beginner, shy})
        Check(t.Cleared * 4 >= Seeds && t.Clean * 4 < Seeds && t.Score / Seeds < 950, "a beginner who misses one warning in three often gets through, rarely clean, and scores less");
    const auto idle = Season("idle", HallWay::Bamboo, Idler);
    Check(idle.Cleared == 0 && idle.Stages == 0 && idle.Best == 0, "who does nothing wins no fight and scores nothing");
    const auto lazy = Season("idle with the lamp", HallWay::Lamp, Idler);
    Check(lazy.Cleared == 0 && lazy.Stages == 0 && lazy.Best == 0, "with the lamp neither");
    for (const auto& t : {Season("lights only", HallWay::Bamboo, Masher<0>), Season("heavies only", HallWay::Bamboo, Masher<1>), Season("both by turns, no defence", HallWay::Bamboo, Masher<2>)})
        Check(t.Cleared == 0 && t.Stages == 0, "who only attacks gets past nothing");
    const auto circling = Season("circling lights, no defence", HallWay::Bamboo, Masher<3>);
    Check(circling.Cleared == 0, "and who runs in circles striking never clears the floor");
}
/** Each fight on its own, because a masher would otherwise never be seen at the boss. */
void TestAttackOnlyFightByFight()
{
    for (std::size_t i = 0; i < HallStageCount; ++i)
    {
        const auto stage = static_cast<HallStage>(i);
        std::cout << HallEncounterId(stage) << " won without any defence, of " << Seeds << " runs of up to " << HallFallLimit << " tries:";
        const auto alone = [&](const char* name, auto bot)
        {
            std::uint64_t won = 0;
            for (std::uint64_t seed = 0; seed < Seeds; ++seed)
            {
                Referee ref; won += Play(HallWay::Bamboo, seed, bot, ref, {}, stage, true).StagesCleared > static_cast<std::int32_t>(i);
            }
            std::cout << ' ' << name << ' ' << won;
            return won;
        };
        Check(alone("idle", Idler) == 0 && alone("lights", Masher<0>) == 0 && alone("heavies", Masher<1>) == 0 && alone("both", Masher<2>) == 0,
            "no fight of the floor is won by attack alone");
        const auto circled = alone("circling", Masher<3>);
        Check(circled == 0 || stage == HallStage::Runner || stage == HallStage::Pair, "nor the ram or the boss by running in circles");
        std::cout << std::endl;
    }
}
/** The same from every distance, standing and running round either way, in breath and out of it. */
void TestAttackOnlyFromEveryDistance()
{
    constexpr std::uint64_t Few = 20;
    for (std::size_t i = 0; i < HallStageCount; ++i)
    {
        const auto stage = static_cast<HallStage>(i);
        std::uint64_t still = 0, stillMost = 0, round = 0, roundMost = 0, bots = 0; std::uint32_t wait = 0;
        for (const auto hold : {500, 1000, 1430, 1500, 1600})
            for (const auto turn : {0, 900, -900})
                for (const auto heavy : {false, true})
                    for (const auto drain : {false, true})
                    {
                        std::uint64_t won = 0;
                        for (std::uint64_t seed = 0; seed < Few; ++seed)
                        {
                            Referee ref; won += Play(HallWay::Bamboo, seed, Poker{hold, turn, heavy, drain}, ref, {}, stage, true).StagesCleared > static_cast<std::int32_t>(i);
                            wait = std::max(wait, ref.LongestWait);
                        }
                        (turn == 0 ? still : round) += won; auto& most = turn == 0 ? stillMost : roundMost; most = std::max(most, won); ++bots;
                    }
        std::cout << HallEncounterId(stage) << ", attack only from a chosen distance, " << bots << " bots, " << Few << " runs each: standing won " << still << " (best bot "
            << stillMost << "), running round it " << round << " (best bot " << roundMost << "); longest idle wait " << wait << " ticks" << std::endl;
        // Going sideways is what the runner teaches, so circling may beat it. A runner lured into the ram
        // now and then decides the pair. The two that bar the way to the end fall to nobody who only strikes.
        if (stage == HallStage::Ram || stage == HallStage::Roller) Check(still + round == 0, "the ram and the boss never fall to attack alone, from any distance");
        if (stage == HallStage::Runner) Check(still == 0, "nor the runner to somebody who stands still");
        if (stage == HallStage::Pair) Check(stillMost * 10 <= Few && roundMost * 5 <= Few, "nor the pair, except by a rare accident");
        // The longest it can be kept waiting: its own pause, then the student's heavy, and the breath for a
        // guard to come back. Every strike costs more than that guard, so nobody can keep it waiting on purpose.
        const auto& d = Def(stage); const auto& heavy = PlayerCombatMove(3);
        const auto most = d.IdleTicks + d.Opponents[0].IdleSpreadTicks + heavy.TellTicks + heavy.ActiveTicks + heavy.RecoveryTicks +
            CombatRegenDelayTicks + CombatGuardCostMilli / CombatRegenMilli;
        Check(PlayerCombatMove(0).StaminaMilli > CombatGuardCostMilli, "a guard costs less than any strike");
        if (stage == HallStage::Roller) Check(static_cast<std::int32_t>(wait) <= most, "the boss never stands about longer than that");
    }
    // The way it was once beaten: careful up to the boss, then poked out of breath from beyond its tail.
    int cleared = 0;
    for (std::uint64_t seed = 0; seed < 50; ++seed)
    {
        Referee ref; cleared += Play(HallWay::Bamboo, seed, [](const HallRun& r) { return r.Stage == HallStage::Roller ? Poker{1500, 0, false, true}(r) : Fighter(r); }, ref).Outcome == HallOutcome::Cleared;
    }
    Check(cleared == 0, "careful until the boss and then only striking does not clear the floor");
}
// --- The numbers of the floor ----------------------------------------------------------------------
void TestDefinitions()
{
    for (std::size_t i = 0; i < HallStageCount; ++i)
    {
        const auto& d = Def(static_cast<HallStage>(i));
        Check(IsEncounterValid(d), "every fight of the floor is valid");
        Check(StartCombat(d, {}, 1).InputDigest != StartCombat(Def(static_cast<HallStage>((i + 1) % HallStageCount)), {}, 1).InputDigest, "and hashes differently");
        for (std::size_t m = 0; m < d.MoveCount; ++m) Check(d.Moves[m].TellTicks >= ShortestTell, "no tell under 24 ticks");
        for (const auto& o : d.Opponents) if (o.LateLatches > 0) Check(d.Moves[0].TellTicks * o.LateTellPermille / 1000 >= ShortestTell, "nor when it hurries");
    }
    const auto& boss = Def(HallStage::Roller);
    const auto& light = PlayerCombatMove(0);
    Check(boss.Moves[1].ReachMm + CombatBodyMm >= light.ReachMm + light.LungeMm + boss.Opponents[0].BodyMm && boss.Moves[0].MinRangeMm <= boss.Moves[1].ReachMm + CombatBodyMm,
        "where a light reaches the boss, its tail reaches back, and its charge begins where the tail ends");
    Check(HallEncounterId(static_cast<HallStage>(4)).empty(), "there is no fifth fight");
    // The clips' seconds, at fifty ticks each: the ram's fist can hit a tenth of a second into its swing.
    Check(Def(HallStage::Runner).Moves[0].TellTicks == 55 && Def(HallStage::Ram).Moves[1].TellTicks == 60 + 5 && Def(HallStage::Roller).Moves[0].TellTicks == 70,
        "each warning lasts as long as its clip");
    const auto& runner = Def(HallStage::Runner).Opponents[0];
    const auto& ram = Def(HallStage::Ram).Opponents[0];
    const auto& roller = Def(HallStage::Roller).Opponents[0];
    Check(runner.BodyMm == 400 && ram.BodyMm == 620 && roller.BodyMm == 1000, "each has the size of its model");
    Check(Def(HallStage::Pair).Opponents[0] == runner && Def(HallStage::Pair).Opponents[1] == ram, "the pair is one of each");
    const auto refuse = [](auto change, const char* why) { auto d = Def(HallStage::Roller); change(d); Check(!IsEncounterValid(d), why); };
    refuse([](EncounterDef& d) { d.Opponents[0].BodyMm = 1501; }, "a body too big for the rules is refused");
    refuse([](EncounterDef& d) { d.Opponents[0].MoveMask = 4; }, "an opponent without a move is refused");
    refuse([](EncounterDef& d) { d.Moves[0].AimLockTicks = 5; }, "a charge that aims to the last moment is refused");
    refuse([](EncounterDef& d) { d.Moves[0].ReachMm = 40; }, "a charge that would stop before it touches is refused");
    refuse([](EncounterDef& d) { d.Moves[0].ChargeMm = 24001; }, "a charge longer than any yard is refused");
    refuse([](EncounterDef& d) { d.FixedInPlace = true; }, "a charge by something bolted down is refused");
    refuse([](EncounterDef& d) { d.Spawn[0] = {6900, 0}; }, "a big body put into the wall is refused");
}
CombatInput At(CombatPoint p, std::int32_t facing = 0)
{
    CombatInput in; in.XMm = p.XMm; in.YMm = p.YMm; in.FacingDeci = facing; return in;
}
/** One of the floor's fights with its first opponent and the player put where a test wants them. */
CombatFight Set(HallStage stage, CombatPoint opponent, CombatPoint player)
{
    auto d = Def(stage); d.Spawn[0] = opponent; d.PlayerStart = player;
    d.IdleTicks = 1; for (auto& o : d.Opponents) o.IdleSpreadTicks = 0;
    return StartCombat(d, {}, 1);
}
template <typename Until> CombatEventList Wait(CombatFight& f, CombatPoint p, Until until, int limit = 600)
{
    CombatEventList out, all;
    for (int i = 0; i < limit && !until(f); ++i)
    {
        StepCombat(f, At(p, CombatFacing(p, f.Fighters[1].Position)), out);
        for (std::size_t n = 0; n < out.Count && all.Count < all.Items.size(); ++n) all.Items[all.Count++] = out.Items[n];
        Check(IsCombatValid(f), "legal while waiting");
    }
    if (!until(f))
        std::cerr << "waiting at " << p.XMm << ',' << p.YMm << ": " << f.Fighters[1].MoveId << " phase " << static_cast<int>(f.Fighters[1].Phase) << " at "
            << f.Fighters[1].Position.XMm << ',' << f.Fighters[1].Position.YMm << " hits " << f.Metrics.HitsTaken << " outcome " << static_cast<int>(f.Outcome) << " tick " << f.Tick << '\n';
    Check(until(f), "what the test waits for happens");
    return all;
}
auto InPhase(CombatPhase phase) { return [=](const CombatFight& f) { return f.Fighters[1].Phase == phase; }; }
CombatEventList Strike(CombatFight& f, CombatPoint p, bool heavy)
{
    CombatEventList out;
    for (int i = 0; i < 30; ++i)
    {
        auto in = At(p, CombatFacing(p, f.Fighters[1].Position)); in.Light = i == 0 && !heavy; in.Heavy = i == 0 && heavy;
        StepCombat(f, in, out);
        if (Has(out, CombatEventKind::Hit)) return out;
    }
    Check(false, "the blow lands");
    return out;
}
CombatPoint Behind(const CombatFight& f, std::int32_t bearing) { return Along(f.Fighters[1].Position, f.Fighters[1].FacingDeci + bearing, CombatBodyOf(f, 1) + CombatBodyMm + 200); }

void TestLongCharges()
{
    auto f = Set(HallStage::Roller, {5000, 0}, {-3000, 0});
    Wait(f, {-3000, 0}, InPhase(CombatPhase::Tell));
    Check(f.Fighters[1].PhaseLength == 70, "the drum grinds for 1.40 s");
    // The aim is locked 28 ticks before it leaves: whoever steps aside then is not followed.
    Wait(f, {-3000, 0}, [](const CombatFight& g) { return g.Fighters[1].PhaseLength - g.Fighters[1].PhaseTick <= 28; });
    const auto aim = f.Fighters[1].FacingDeci;
    Wait(f, {-3000, 3000}, InPhase(CombatPhase::Active));
    Check(f.Fighters[1].FacingDeci == aim, "it leaves in the lane it pointed along");
    const auto from = f.Fighters[1].LaneFrom;
    std::int32_t fastest = 0, last = 9999, ticks = 0; bool even = true, slowing = true;
    while (f.Fighters[1].Phase == CombatPhase::Active)
    {
        const auto before = f.Fighters[1].Position; CombatEventList out;
        StepCombat(f, At({-3000, 3000}), out);
        const auto step = before.XMm - f.Fighters[1].Position.XMm;
        fastest = std::max(fastest, step); even = even && f.Fighters[1].Position.YMm == from.YMm;
        slowing = slowing && step <= last + 2; last = step; ++ticks;
    }
    const auto way = from.XMm - f.Fighters[1].Position.XMm;
    Check(fastest == 160, "eight metres a second");
    Check(even && slowing && way > 10000, "ten metres and more in one straight line, slowing at the end");
    Check(f.Fighters[1].Position.XMm == -7000 + 660, "up to where the drum meets the wall");
    std::cout << "The roller's longest straight run in the test: " << way << " mm in " << ticks << " ticks" << std::endl;

    // Size decides who is in the way: at 1.2 m from the middle of the lane the roller hits, the runner does not.
    for (const auto stage : {HallStage::Runner, HallStage::Roller})
    {
        auto g = Set(stage, {2000, 0}, {-2000, 0});
        Wait(g, {-2000, 0}, [](const CombatFight& h) { return h.Fighters[1].Phase == CombatPhase::Tell && h.Fighters[1].PhaseLength - h.Fighters[1].PhaseTick <= 6; });
        const auto all = Wait(g, {-2000, 1200}, InPhase(CombatPhase::Recovery));
        Check((g.Metrics.HitsTaken == 1) == (stage == HallStage::Roller), "a big body needs a wide berth, a small one does not");
        Check(stage == HallStage::Roller || Has(all, CombatEventKind::Dodged), "and a near miss is told");
    }
    // The walls are no shelter, neither flat against one nor in a corner.
    for (const auto stage : {HallStage::Runner, HallStage::Roller})
        for (const auto place : {CombatPoint{-3000, -4500}, CombatPoint{-7000, -4500}, CombatPoint{-7000, 0}, CombatPoint{1500, 4500}, CombatPoint{6000, 4500}})
            for (const auto start : {CombatPoint{2500, -3800}, CombatPoint{0, 0}, CombatPoint{-1000, 3800}})
            {
                if (Near(place, start, 2500)) continue;
                auto g = Set(stage, start, place);
                Wait(g, place, [](const CombatFight& h) { return h.Metrics.HitsTaken > 0; }, 900);
            }
}
void TestChalkRunner()
{
    // It misses, skids, and one light from behind bursts it.
    auto f = Set(HallStage::Runner, {2000, 0}, {-2000, 0});
    Wait(f, {-2000, 0}, [](const CombatFight& g) { return g.Fighters[1].Phase == CombatPhase::Tell && g.Fighters[1].PhaseLength - g.Fighters[1].PhaseTick <= 6; });
    auto all = Wait(f, {-2000, 1500}, InPhase(CombatPhase::Recovery));
    Check(Has(all, CombatEventKind::WeakPointOpened) && f.Fighters[1].Position.XMm < -4000, "a missed charge runs on and leaves it open");
    auto front = f;
    all = Strike(f, Behind(f, 1800), false);
    Check(Has(all, CombatEventKind::WeakPointStruck) && Has(all, CombatEventKind::Won), "one light from behind bursts it");
    Check(CombatBodyOf(f, 1) == 0, "and nothing of it is left to walk into");
    Strike(front, Behind(front, 0), false);
    Check(front.Fighters[1].Latches == 0 && front.Metrics.DamageDealtMilli == 14000 * 80 / 1000, "from the front the blow is lost on its plates");
    // It meets you: no opening.
    f = Set(HallStage::Runner, {2000, 0}, {-2000, 0});
    all = Wait(f, {-2000, 0}, InPhase(CombatPhase::Recovery));
    Check(f.Metrics.HitsTaken == 1 && !Has(all, CombatEventKind::WeakPointOpened), "a charge that lands opens nothing");
    // A dodge on the spot is no shield against a body: only being elsewhere is.
    f = Set(HallStage::Runner, {2000, 0}, {-2000, 0});
    CombatEventList out;
    while (f.Metrics.HitsTaken == 0 && f.Tick < 200) { auto in = At({-2000, 0}); in.Dodge = f.Tick == 68; StepCombat(f, in, out); }
    Check(f.Metrics.HitsTaken == 1 && f.Fighters[0].Phase == CombatPhase::Dodge, "a dodge that goes nowhere does not help");
    // Back to the wall: it bursts there by itself.
    f = Set(HallStage::Runner, {-2500, 0}, {-6500, 0});
    Wait(f, {-6500, 0}, [](const CombatFight& g) { return g.Fighters[1].Phase == CombatPhase::Tell && g.Fighters[1].PhaseLength - g.Fighters[1].PhaseTick <= 6; });
    all = Wait(f, {-6500, 1500}, InPhase(CombatPhase::Standby));
    Check(Has(all, CombatEventKind::Crashed) && f.Outcome == CombatOutcome::Won && f.Metrics.HitsLanded == 0, "led into the wall it bursts without a blow");
    // Parried, it stands reeling.
    f = Set(HallStage::Runner, {2000, 0}, {-2000, 0});
    while (f.Metrics.Parries == 0 && f.Tick < 200) { auto in = At({-2000, 0}); in.Guard = f.Fighters[1].Phase == CombatPhase::Active && f.Fighters[1].Position.XMm < -500; StepCombat(f, in, out); }
    Check(f.Fighters[1].Phase == CombatPhase::Stagger, "a parry stops it dead");
    all = Strike(f, {-2000, 0}, true);
    Check(Has(all, CombatEventKind::Won), "and a heavy then finishes it");
}
void TestSlateRam()
{
    const CombatPoint stand{-1000, 0};
    const auto swung = [&](bool guard)
    {
        auto f = Set(HallStage::Ram, {600, 0}, stand); CombatEventList out;
        while (f.Fighters[1].Phase != CombatPhase::Recovery && f.Tick < 300) { auto in = At(stand); in.Guard = guard; StepCombat(f, in, out); }
        return f;
    };
    auto f = swung(false);
    Check(f.Metrics.HitsTaken == 1 && f.Fighters[1].WeakTicksLeft == 0, "a swing that lands leaves nothing open");
    f = swung(true);
    Check(f.Metrics.Blocks == 1 && f.Metrics.HitsTaken == 0 && f.Fighters[1].WeakTicksLeft == 43, "a guarded one carries it round and opens its side");
    auto left = f, heavy = f;
    Strike(f, Behind(f, -900), false);
    Check(f.Fighters[1].Latches == 1 && f.Outcome == CombatOutcome::Running, "a light into its right side is half of it");
    Strike(left, Behind(left, 900), false);
    Check(left.Fighters[1].Latches == 0, "its left side is shut");
    const auto all = Strike(heavy, Behind(heavy, -900), true);
    Check(Has(all, CombatEventKind::Won), "a heavy there brings the whole stack down");
    // The open door shelters nobody: a fist does not pass through a body.
    for (const auto y : {-700, 0, 700})
    {
        const CombatPoint here{-1000, y};
        auto g = Set(HallStage::Ram, {600, y}, here); CombatEventList events;
        while (g.Fighters[1].Phase != CombatPhase::Active) StepCombat(g, At(here), events);
        g.BlindTicksLeft = 100;
        Check(IsCombatExitOpen(g), "the door stands open");
        while (g.Fighters[1].Phase == CombatPhase::Active) StepCombat(g, At(here), events);
        Check(g.Metrics.HitsTaken == 1, "and the swing lands all the same");
    }
    // A parry throws it back: a light and a heavy in that time are enough.
    f = Set(HallStage::Ram, {600, 0}, stand); CombatEventList out;
    while (f.Metrics.Parries == 0 && f.Tick < 300) { auto in = At(stand); in.Guard = f.Fighters[1].Phase == CombatPhase::Active || f.Fighters[1].PhaseLength - f.Fighters[1].PhaseTick <= 1; StepCombat(f, in, out); }
    Check(f.Fighters[1].Phase == CombatPhase::Stagger, "a parry throws it back");
    Strike(f, stand, false);
    while (f.Fighters[0].Phase != CombatPhase::Idle) StepCombat(f, At(stand), out);
    Check(Has(Strike(f, stand, true), CombatEventKind::Won), "a light and a heavy while it reels finish it");
}
void TestPair()
{
    auto d = Def(HallStage::Pair); d.IdleTicks = 1; for (auto& o : d.Opponents) o.IdleSpreadTicks = 0;
    d.Spawn = {{{2600, 0}, {-1500, 2600}}}; d.PlayerStart = {-1500, 0};
    auto f = StartCombat(d, {}, 1); CombatEventList out;
    StepCombat(f, At({-1500, 0}), out);
    Check(f.Fighters[1].Phase == CombatPhase::Tell && f.Fighters[2].Phase == CombatPhase::Idle, "the runner has the first turn, the ram waits for its own");
    // A runner does not set off while the ram stands between: somebody has to bring that about.
    auto blocked = d; blocked.Spawn[1] = {500, 0}; f = StartCombat(blocked, {}, 1);
    StepCombat(f, At({-1500, 0}), out);
    Check(f.Fighters[1].Phase == CombatPhase::Idle, "it does not charge through its fellow of its own accord");
    // Put the ram into the lane by hand to see the rule itself.
    f = StartCombat(d, {}, 1);
    while (f.Fighters[1].Phase != CombatPhase::Active) StepCombat(f, At({-1500, 0}), out);
    f.Fighters[2].Position = f.Fighters[2].PreviousPosition = {0, 0}; f.Fighters[2].FacingDeci = 1800;
    while (!Has(out, CombatEventKind::Crashed) && f.Tick < 400) StepCombat(f, At({-1500, 0}), out);
    Check(f.Fighters[1].Phase == CombatPhase::Standby && f.Metrics.HitsTaken == 0, "a runner that charges into the ram bursts and hurts nobody else");
    Check(f.Fighters[2].Dazed && f.Fighters[2].WeakTicksLeft > 0 && f.Fighters[2].Phase == CombatPhase::Idle, "and the ram stands dazed with its side open");
    const auto at = f.Fighters[2].Position;
    const auto crashed = f;
    for (int i = 0; i < 70; ++i) { StepCombat(f, At({-1500, 0}), out); Check(f.Fighters[2].Position == at && f.Fighters[2].FacingDeci == 1800, "it does not move for a second and a half"); }
    for (int i = 0; i < 40; ++i) StepCombat(f, At({-1500, 0}), out);
    Check(!f.Fighters[2].Dazed && f.Outcome == CombatOutcome::Running, "then it goes on alone");
    // What the crash opened is worth one of its two latches, to a heavy as well.
    f = crashed;
    const auto beside = Along(at, 1800 - 900, 620 + CombatBodyMm + 200);
    for (int i = 0; i < 30 && f.Fighters[2].Latches == 0; ++i)
    {
        auto in = At(beside, CombatFacing(beside, at)); in.Heavy = i == 0; StepCombat(f, in, out);
    }
    Check(f.Fighters[2].Latches == 1 && f.Outcome == CombatOutcome::Running, "a crash is half the fight with the ram, not all of it");
}
CombatFight Braked(CombatPoint aside = {-2000, 3000})
{
    auto f = Set(HallStage::Roller, {5000, 0}, {-2000, 0});
    Wait(f, {-2000, 0}, [](const CombatFight& g) { return g.Fighters[1].Phase == CombatPhase::Tell && g.Fighters[1].PhaseLength - g.Fighters[1].PhaseTick <= 28; });
    Wait(f, aside, InPhase(CombatPhase::Recovery));
    return f;
}
void TestOldRoller()
{
    auto f = Braked();
    Check(f.Fighters[1].WeakTicksLeft == 75 && f.Metrics.Dodges == 0, "a missed charge leaves the hubs standing for 1.5 s");
    for (const auto bearing : {900, -900, 0, 1800})
    {
        auto g = f; Strike(g, Behind(g, bearing), false);
        Check((g.Fighters[1].Latches == 1) == (bearing == 900 || bearing == -900), "either hub will do, the drum and the tail will not");
    }
    // It cannot be guarded.
    f = Set(HallStage::Roller, {5000, 0}, {-2000, 0}); CombatEventList out;
    while (f.Metrics.HitsTaken + f.Metrics.Blocks == 0 && f.Tick < 400) { auto in = At({-2000, 0}); in.Guard = true; StepCombat(f, in, out); }
    Check(f.Metrics.HitsTaken == 1 && f.Metrics.DamageTakenMilli == 36000 && f.PushTicksLeft > 0, "two tonnes are not guarded: a third of everything, and thrown clear");
    // Whoever hugs it gets the tail, and that can be guarded.
    f = Set(HallStage::Roller, {0, 0}, {-1500, 0});
    Wait(f, {-1500, 0}, InPhase(CombatPhase::Tell));
    Check(f.Fighters[1].MoveId == "move.roller.tail_lash", "up close it lashes");
    while (f.Metrics.Blocks == 0 && f.Tick < 200) { auto in = At({-1500, 0}); in.Guard = true; StepCombat(f, in, out); }
    Check(f.Metrics.HitsTaken == 0, "a guard holds against the tail");
    f = Set(HallStage::Roller, {0, 0}, {-1500, 0});
    Wait(f, {-1500, 0}, InPhase(CombatPhase::Tell)); Wait(f, {-2750, 0}, InPhase(CombatPhase::Recovery));
    Check(f.Metrics.HitsTaken == 0 && f.Fighters[1].WeakTicksLeft == 0, "two and three quarter metres away it misses, and opens nothing");
    // Two pins gone: it hurries, and charges in pairs. Only the second opens the hubs.
    f = Set(HallStage::Roller, {5000, 0}, {-2000, 0}); f.Fighters[1].Latches = 2; f.Definition.IdleTicks = 25;
    Check(IsCombatLate(f, 1), "with two pins gone the fight changes");
    CombatPoint at{-2000, 0}; int opened = 0, charges = 0; std::array<bool, 4> open{};
    while (charges < 4)
    {
        Wait(f, at, InPhase(CombatPhase::Tell));
        Check(f.Fighters[1].MoveIndex == 0 && f.Fighters[1].PhaseLength == 52, "its warning is 1.04 s now, still twice the floor's shortest");
        Wait(f, at, [](const CombatFight& g) { return g.Fighters[1].PhaseLength - g.Fighters[1].PhaseTick <= 28; });
        at.YMm += at.YMm > 0 ? -3000 : 3000; // steps across the lane
        const auto all = Wait(f, at, InPhase(CombatPhase::Recovery));
        Check(f.Metrics.HitsTaken == 0, "the step across is wide enough");
        open[static_cast<std::size_t>(charges)] = Has(all, CombatEventKind::WeakPointOpened); opened += open[static_cast<std::size_t>(charges)]; ++charges;
        if (!open[static_cast<std::size_t>(charges - 1)]) Check(f.Fighters[1].PhaseLength == 30, "after the first of a pair it comes straight back");
        at = {f.Fighters[1].Position.XMm > 0 ? -4000 : 4000, 0}; // well away from the tail
        Wait(f, at, InPhase(CombatPhase::Idle));
    }
    Check(!open[0] && open[1] && !open[2] && open[3] && opened == 2, "every second charge leaves it open");
}
void TestWedgeAndLamp()
{
    const CombatPoint at{-2000, 0}, aside{-2000, 3000};
    const auto lay = [&](std::int32_t left, CombatPoint where, CombatPoint opponent)
    {
        auto f = Set(HallStage::Roller, opponent, at);
        Wait(f, at, [=](const CombatFight& g) { return g.Fighters[1].Phase == CombatPhase::Tell && g.Fighters[1].PhaseLength - g.Fighters[1].PhaseTick <= left; });
        Check(LayCombatWedge(f, where) && !LayCombatWedge(f, where), "one wedge at a time");
        const auto all = Wait(f, aside, InPhase(CombatPhase::Recovery));
        return std::pair{f, Has(all, CombatEventKind::Wedged)};
    };
    auto [f, held] = lay(28, at, {5000, 0});
    Check(held && f.Fighters[1].Latches == 1 && f.Metrics.HitsLanded == 0 && f.Metrics.DamageDealtMilli == 0, "a wedge in the lane costs it a pin without a blow");
    Check(f.Fighters[1].Position.XMm >= at.XMm + 700 && f.Fighters[1].Position.XMm < at.XMm + 860 + 160, "the drum stands against the wedge");
    Check(f.Fighters[1].PhaseLength == 80 && f.WedgeTicksLeft == 0, "for 1.6 s, and the wedge is spent");
    auto [g, beside] = lay(28, {at.XMm, 1200}, {5000, 0});
    Check(!beside && g.Fighters[1].Latches == 0, "beside the lane it does nothing");
    auto [h, near] = lay(28, {3500, 0}, {5000, 0});
    Check(!near && h.WedgeTicksLeft == 0 && h.Fighters[1].Latches == 0, "right under its nose it is kicked aside: no run, no jolt");
    // Laid before the drum grinds, the wedge has slipped by the time it is needed.
    auto k = Set(HallStage::Roller, {5000, 0}, at); LayCombatWedge(k, at);
    for (std::int32_t i = 0; i < CombatWedgeTicks; ++i) { CombatEventList out; StepCombat(k, At({-2000, -4000}), out); }
    Check(k.WedgeTicksLeft == 0, "a wedge holds three seconds");
    // The lamp.
    k = Set(HallStage::Roller, {5000, 0}, at); CombatEventList out;
    Check(!BlindCombatOpponent(k, 1, out) && !BlindCombatOpponent(k, 0, out) && !BlindCombatOpponent(k, 7, out), "only a charge that gathers itself can be blinded");
    Wait(k, at, InPhase(CombatPhase::Tell)); const auto digest = k.InputDigest;
    Check(BlindCombatOpponent(k, 1, out) && Has(out, CombatEventKind::Blinded) && k.InputDigest != digest, "a lamp in its eye breaks the charge");
    const auto facing = k.Fighters[1].FacingDeci;
    for (int i = 0; i < 70; ++i) { StepCombat(k, At({-2000, -3000}), out); Check(k.Fighters[1].Phase == CombatPhase::Idle && k.Fighters[1].FacingDeci == facing, "and it stands where it is"); }

    // The same through the hall: the tools belong to the lamp, and strikes to the bamboo.
    for (const auto way : {HallWay::Bamboo, HallWay::Lamp})
    {
        auto run = Begin(way, HallStage::Roller, 5); HallEvents events; Referee ref; Student s;
        bool laid = false, lit = false, swung = false;
        for (int i = 0; i < 160; ++i)
        {
            Act act; act.Wedge = i == 80; act.Lamp = i == 120; act.Move.Light = i == 130;
            act.Move.Facing = CombatFacing(s.At, run.Fight.Fighters[1].Position);
            act.Move.Heading = 900; act.Move.PaceMm = i > 81 && i < 90 ? RunMm : 0;
            const auto before = s.At; const auto kneeling = run.LayTicks > 0;
            ref.Step(run, InputFor(run, s, act), events);
            if (kneeling && way == HallWay::Lamp) Check(s.At == before, "nobody walks while kneeling");
            laid = laid || events.WedgeLaid; lit = lit || events.LampLit;
            swung = swung || run.Fight.Fighters[0].Phase == CombatPhase::Tell;
        }
        Check(laid == (way == HallWay::Lamp) && lit == laid && swung == (way == HallWay::Bamboo), "each way has its own hands");
        Check(!ChooseHallWay(run, HallWay::Bamboo), "nothing is changed at the rack during a fight");
    }
    // Knocked over while kneeling: the wedge stays in the hand.
    auto run = Begin(HallWay::Lamp, HallStage::Runner, 5); HallEvents events; Referee ref; Student s; bool knelt = false;
    while (run.HitsTaken == 0)
    {
        HallInput in = InputFor(run, s, {});
        const auto& a = run.Fight.Fighters[1];
        in.Wedge = IsHallFighting(run) && a.Phase == CombatPhase::Active && Near(a.Position, s.At, 2500);
        knelt = knelt || run.LayTicks > 0;
        ref.Step(run, in, events);
    }
    for (int i = 0; i < 30; ++i) ref.Step(run, InputFor(run, s, {}), events);
    Check(knelt && run.Fight.WedgeTicksLeft == 0 && run.WedgeRest == 0 && run.LayTicks == 0, "a student who is thrown lays nothing");
}
/** From everywhere in the yard a charge can be left by somebody who moves only 12 ticks after the aim
 * is locked, against walls and in corners, in both halves of the boss fight. */
void TestEveryChargeCanBeLeft()
{
    std::uint64_t cases = 0, walked = 0;
    for (const auto late : {0, 2})
        for (int px = -7000; px <= 6800; px += 1150)
            for (int py = -4500; py <= 4500; py += 1125)
                for (int ox = -5900; ox <= 5900; ox += 1475)
                    for (int oy = -3400; oy <= 3400; oy += 1700)
                    {
                        const CombatPoint at{px, py}, from{ox, oy};
                        if (Near(at, from, 2750)) continue; // the tail's distance
                        const auto away = [&](bool walk)
                        {
                            for (int turn = 0; turn < 3600; turn += 150)
                            {
                                auto f = Set(HallStage::Roller, from, at); f.Fighters[1].Latches = late;
                                CombatEventList out; bool ran = false;
                                for (int i = 0; i < 500; ++i)
                                {
                                    const auto& a = f.Fighters[1];
                                    const auto left = a.Phase == CombatPhase::Tell ? a.PhaseLength - a.PhaseTick : 0;
                                    const auto go = a.MoveIndex == 0 && (a.Phase == CombatPhase::Active || (a.Phase == CombatPhase::Tell && left <= 28 - ReactionTicks));
                                    Wish w; w.Facing = CombatFacing(at, a.Position); w.Heading = turn; w.DodgeDeci = turn;
                                    w.PaceMm = go ? RunMm : 0; w.Dodge = go && !walk && !ran; ran = ran || go;
                                    StepCombat(f, CombatBots::InputFor(f, w), out);
                                    if (f.Metrics.HitsTaken > 0) break;
                                    if (f.Fighters[1].Phase == CombatPhase::Recovery) return true;
                                }
                            }
                            return false;
                        };
                        ++cases; walked += away(true);
                        Check(away(false), "every charge can be left by a dodge begun a quarter of a second after the aim is locked");
                    }
    std::cout << "Leaving the lane: " << cases << " places, all by a dodge, " << walked << " also at a run" << std::endl;
    Check(walked == cases, "and everywhere running is enough: the roller charges somebody without breath for a dodge too");
}
/** A runner that charges from close by can be answered too: guarded, parried or left. */
void TestCloseCharges()
{
    for (int distance = 760; distance <= 6000; distance += 180)
    {
        auto d = Def(HallStage::Runner); d.Spawn[0] = {distance / 2, 0}; d.PlayerStart = {-distance / 2, 0};
        d.IdleTicks = 1; d.Opponents[0].IdleSpreadTicks = 0; d.Opponents[0].StandoffMm = 0;
        bool parried = false, left = false;
        for (int begin = 14; begin < 100 && !(parried && left); ++begin)
            for (const bool guard : {true, false})
            {
                auto f = StartCombat(d, {}, 1); CombatEventList out;
                while (f.Tick < 200 && f.Outcome == CombatOutcome::Running && f.Metrics.HitsTaken + f.Metrics.Blocks == 0 && f.Fighters[1].Phase != CombatPhase::Recovery && f.Fighters[1].Phase != CombatPhase::Stagger)
                {
                    Wish w; w.Guard = guard && static_cast<int>(f.Tick) >= begin; w.Dodge = !guard && static_cast<int>(f.Tick) == begin; w.DodgeDeci = 900;
                    StepCombat(f, CombatBots::InputFor(f, w), out);
                }
                if (f.Metrics.HitsTaken + f.Metrics.Blocks == 0 && f.Tick < 200) (guard ? parried : left) = true;
            }
        Check(parried && left, "at every distance a charge can be parried and can be left");
    }
}
/** Nobody is ever shut into a corner by the roller. */
void TestNobodyIsShutIn()
{
    for (const auto x : {-1, 1}) for (const auto y : {-1, 1})
        for (int slide = 1000; slide <= 1360; slide += 40)
        {
            const CombatPoint corner{7000 * x, 4500 * y}, drum{(7000 - 1000) * x, (4500 - slide) * y};
            auto f = Set(HallStage::Roller, drum, corner); f.Definition.IdleTicks = 25; f.Fighters[1].PhaseLength = 25;
            CombatEventList out; bool free = false;
            for (int i = 0; i < 400 && !free; ++i)
            {
                Wish w; const auto me = f.Fighters[0].Position; const auto it = f.Fighters[1].Position;
                w.Facing = CombatFacing(me, it);
                const auto along = me.YMm == corner.YMm ? CombatPoint{0, corner.YMm} : CombatPoint{corner.XMm, 0};
                if (!Answer(f, w, true, 20)) { w.Heading = CombatFacing(me, along); w.PaceMm = RunMm; }
                StepCombat(f, CombatBots::InputFor(f, w), out);
                free = !Near(f.Fighters[0].Position, corner, 2600);
            }
            if (!free || f.Metrics.HitsTaken != 0)
                std::cerr << "corner " << corner.XMm << ',' << corner.YMm << " slide " << slide << " player " << f.Fighters[0].Position.XMm << ',' << f.Fighters[0].Position.YMm
                    << " drum " << f.Fighters[1].Position.XMm << ',' << f.Fighters[1].Position.YMm << " hits " << f.Metrics.HitsTaken << " tick " << f.Tick << '\n';
            Check(free && f.Metrics.HitsTaken == 0, "the way out of a corner stays open past the drum");
        }
}
// --- The hall itself -------------------------------------------------------------------------------
void TestScore()
{
    Check(HallObjectivePoints[0] + HallObjectivePoints[1] + HallObjectivePoints[2] + HallObjectivePoints[3] == 400 &&
        400 + HallSoloTeamPoints + HallControlPoints + HallTimePoints == 1000, "the four parts are 1,000");
    HallRun run = StartHall(HallWay::Bamboo, {}, 1);
    Check(HallScoreOf(run).Total == 0, "nothing is given for coming");
    run.Outcome = HallOutcome::Cleared; run.StagesCleared = 4; run.Stage = HallStage::Roller; run.FightTicks = HallParTicks;
    Check(HallScoreOf(run) == HallScore{400, 250, 200, 150, 1000}, "a clean run inside the par is 1,000");
    auto lamp = run; lamp.Way = HallWay::Lamp; lamp.Envelope.TellPermille = 1500;
    Check(HallScoreOf(lamp) == HallScoreOf(run), "way and assistance are not scored");
    run.Falls = 2; Check(HallScoreOf(run).Control == 140, "a fall costs thirty");
    run.HitsTaken = 4; Check(HallScoreOf(run).Control == 120, "a clean hit five");
    run.HitsTaken = 4000; Check(HallScoreOf(run).Control == 0, "down to zero");
    run.FightTicks = (HallParTicks + HallLimitTicks) / 2; Check(HallScoreOf(run).Time == 75, "time runs down evenly");
    run.FightTicks = HallLimitTicks; Check(HallScoreOf(run).Time == 0, "to nothing at the bell");
    run.Outcome = HallOutcome::FellOut; run.StagesCleared = 1; run.HitsTaken = 0; run.Falls = 1;
    Check(HallScoreOf(run) == HallScore{70, 0, 42, 0, 112}, "an unfinished floor pays for what was done");
}
void TestRunOfTheFloor()
{
    auto run = StartHall(HallWay::Bamboo, {}, 3); HallEvents out; Student s; s.At = {2000, 500};
    Check(IsHallValid(run) && !IsHallFighting(run), "it begins with a breath");
    Check(ChooseHallWay(run, HallWay::Lamp) && ChooseHallWay(run, HallWay::Bamboo) && !ChooseHallWay(run, static_cast<HallWay>(7)), "the rack is open between fights");
    for (std::uint32_t i = 1; i < HallBreakTicks; ++i) { StepHall(run, InputFor(run, s, {}), out); Check(!out.StageBegan, "for a second and a half"); }
    StepHall(run, InputFor(run, s, {}), out);
    Check(out.StageBegan && IsHallFighting(run) && run.Fight.Fighters[0].Position == s.At, "then the first fight begins where the student stands");
    Check(run.Fight.Fighters[1].Position.XMm < 0, "and the runner rises in the other half");
    while (!out.Fell) StepHall(run, InputFor(run, s, {}), out);
    Check(run.Falls == 1 && run.Stage == HallStage::Runner && run.FellLast && run.BreakTicks == HallBreakTicks, "a fall starts the same fight again");
    while (run.Outcome == HallOutcome::Running) StepHall(run, InputFor(run, s, {}), out);
    Check(out.Ended && run.Outcome == HallOutcome::FellOut && run.Falls == HallFallLimit, "the fourth ends the run");
    const auto done = run; StepHall(run, InputFor(run, s, {}), out);
    Check(run == done && !out.Ended, "and a finished run never changes again");

    // Somebody who only keeps away hears the bell.
    run = StartHall(HallWay::Lamp, {}, 3); Referee ref; s = {};
    const auto keepAway = [](const HallRun& r)
    {
        Act act; if (!IsHallFighting(r)) return act;
        if (!Answer(r.Fight, act.Move, false, 30)) act.Move.Facing = 0;
        return act;
    };
    run.Stage = HallStage::Ram; run.StagesCleared = 1;
    while (run.Outcome == HallOutcome::Running) ref.Step(run, InputFor(run, s, keepAway(run)), out);
    std::cout << "Keeping away from the ram: outcome " << static_cast<int>(run.Outcome) << " after " << run.FightTicks << " ticks, " << run.HitsTaken << " hits" << std::endl;
    Check(run.Outcome != HallOutcome::Cleared && run.StagesCleared == 1, "keeping away alone finishes nothing");
    // One long fight, always parrying and never striking: it goes on past three minutes and only the bell ends it.
    run = StartHall(HallWay::Bamboo, {}, 3); s = {}; run.Stage = HallStage::Ram; run.StagesCleared = 1;
    std::uint32_t longest = 0;
    while (run.Outcome == HallOutcome::Running)
    {
        Act act;
        if (IsHallFighting(run) && !Answer(run.Fight, act.Move, true, 30)) act.Move.Facing = CombatFacing(s.At, run.Fight.Fighters[1].Position);
        ref.Step(run, InputFor(run, s, act), out);
        Check(!Has(out.Combat, CombatEventKind::Reset) && run.Fight.Resets == 0, "no fight of the floor starts over by itself");
        longest = std::max(longest, run.Fight.Tick);
    }
    Check(longest == HallLimitTicks && run.Outcome == HallOutcome::BellRang && run.Falls == 0 && run.Tries == 1, "it is one fight until the bell");
    auto broken = StartHall(static_cast<HallWay>(9), {}, 1); StepHall(broken, {}, out);
    Check(broken.Outcome == HallOutcome::Invalid && !IsHallValid(broken), "an unknown way gives an inert run");

    // The same twice, and a different seed is a different fight.
    for (std::uint64_t seed = 0; seed < 20; ++seed)
    {
        Referee a, b, c;
        const auto one = Play(HallWay::Lamp, seed, Lampbearer, a), two = Play(HallWay::Lamp, seed, Lampbearer, b);
        Check(one == two && one.Digest == two.Digest, "the same run twice is the same in every field");
        Check(Play(HallWay::Lamp, seed + 1000, Lampbearer, c).Digest != one.Digest, "another seed is another run");
    }
}
void TestAssistance()
{
    for (const auto tell : {1250, 1500})
        for (std::uint64_t seed = 0; seed < 40; ++seed)
        {
            CombatEnvelope e; e.TellPermille = tell; e.ParryTicks = 16; e.IncomingDamagePermille = 500;
            Referee a, b;
            Check(HallScoreOf(Play(HallWay::Bamboo, seed, Fighter, a, e)).Total == 1000 && HallScoreOf(Play(HallWay::Lamp, seed, Lampbearer, b, e)).Total == 1000,
                "with longer tells both ways still reach the top");
        }
}
void TestRandomRuns()
{
    std::uint64_t rng = 0x2f6e2b1, ticks = 0; std::array<int, 5> ends{};
    const auto next = [&](std::uint64_t n) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return static_cast<std::int32_t>(rng % n); };
    for (int i = 0; i < 500; ++i)
    {
        Referee ref; Student s; HallEvents out;
        auto run = Begin(next(2) == 0 ? HallWay::Bamboo : HallWay::Lamp, static_cast<HallStage>(next(4)), static_cast<std::uint64_t>(i));
        Act act;
        for (int t = 0; t < 9000 && run.Outcome == HallOutcome::Running; ++t)
        {
            if (next(12) == 0) { act.Move.Heading = next(3600); act.Move.PaceMm = next(3) * 40; act.Move.Facing = next(3600); act.Move.Guard = next(4) == 0; act.Move.DodgeDeci = next(3600); }
            act.Move.Light = next(20) == 0; act.Move.Heavy = next(40) == 0; act.Move.Dodge = next(40) == 0; act.Lamp = next(50) == 0; act.Wedge = next(50) == 0;
            ref.Step(run, InputFor(run, s, act), out);
        }
        ++ends[static_cast<std::size_t>(run.Outcome)]; ticks += ref.Now;
    }
    std::cout << "Random runs: 500, " << ticks << " ticks; still going " << ends[0] << ", cleared " << ends[1] << ", fell out " << ends[2] << ", bell " << ends[3] << std::endl;
    Check(ends[4] == 0 && ends[2] > 0, "random play stays legal");
}
} // namespace

int main()
{
    using Test = void (*)();
    constexpr std::pair<const char*, Test> tests[]{
        {"Definitions", TestDefinitions}, {"LongCharges", TestLongCharges}, {"ChalkRunner", TestChalkRunner}, {"SlateRam", TestSlateRam},
        {"Pair", TestPair}, {"OldRoller", TestOldRoller}, {"WedgeAndLamp", TestWedgeAndLamp}, {"EveryChargeCanBeLeft", TestEveryChargeCanBeLeft},
        {"CloseCharges", TestCloseCharges}, {"NobodyIsShutIn", TestNobodyIsShutIn}, {"Score", TestScore}, {"RunOfTheFloor", TestRunOfTheFloor},
        {"Seasons", TestSeasons}, {"AttackOnlyFightByFight", TestAttackOnlyFightByFight},
        {"AttackOnlyFromEveryDistance", TestAttackOnlyFromEveryDistance}, {"Assistance", TestAssistance}, {"RandomRuns", TestRandomRuns}};
    for (const auto& [name, test] : tests)
    {
        const auto start = std::chrono::steady_clock::now();
        test();
        std::cout << name << ": passed, " << std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count() << " ms" << std::endl;
    }
    std::cout << "PracticeHallTests passed (" << Checks << " checks)" << std::endl;
}
