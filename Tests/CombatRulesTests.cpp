#include "CombatRules.h"

#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <new>

using namespace PerfectWorld;

// Fail at the actual allocation site if a tick ever starts using a heap container.
bool InCombatStep = false;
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
std::uint64_t Checks = 0, RandomTicks = 0;
constexpr std::array<std::string_view, 7> Ids{{
    "encounter.club.bout_easy", "encounter.club.bout_fair", "encounter.club.bout_sharp",
    "encounter.tower.ridge_sentinel", "encounter.tower.ridge_pair", "encounter.tower.weir_pylon", "encounter.tower.weir_pair"}};
void Check(bool condition, const char* message)
{
    ++Checks;
    if (!condition) { std::cerr << "FAIL: " << message << '\n'; std::exit(1); }
}
void Step(CombatFight& f, const CombatInput& in, CombatEventList& out)
{
    InCombatStep = true; StepCombat(f, in, out); InCombatStep = false;
    Check(IsCombatValid(f), "tick leaves legal bounded state");
    Check(!out.Overflow && out.Count <= CombatEventLimit, "event list never overflows");
    for (std::size_t i = 0; i < out.Count; ++i)
        Check(out.Items[i].Tick == f.Tick && out.Items[i].Who <= f.Definition.OpponentCount &&
            out.Items[i].Target <= f.Definition.OpponentCount, "events carry tick and legal actors");
}
bool Has(const CombatEventList& out, CombatEventKind kind)
{
    for (std::size_t i = 0; i < out.Count; ++i) if (out.Items[i].Kind == kind) return true;
    return false;
}
CombatInput At(CombatPoint p, std::int32_t facing = 0)
{
    CombatInput in; in.XMm = p.XMm; in.YMm = p.YMm; in.FacingDeci = facing; return in;
}
CombatPoint Offset(CombatPoint p, std::int32_t angle, std::int32_t distance)
{
    const auto d = CombatDirection(angle);
    return {p.XMm + static_cast<std::int32_t>(static_cast<std::int64_t>(d.XMm) * distance / 10000),
        p.YMm + static_cast<std::int32_t>(static_cast<std::int64_t>(d.YMm) * distance / 10000)};
}
EncounterDef SingleMove(const CombatMoveDef& move)
{
    auto d = *FindEncounter(Ids[3]); d.Moves[0] = move; d.MoveCount = 1;
    d.FixedInPlace = true; d.Spawn[0] = {1000, 0}; d.HasExit = false; return d;
}
// A legal, late-tell fixture makes contact exactly on the next tick.
CombatFight Imminent(const CombatMoveDef& move, CombatEnvelope envelope = {})
{
    auto f = StartCombat(SingleMove(move), envelope, 7); f.Tick = 100;
    auto& a = f.Fighters[1]; a.MoveIndex = 0; a.MoveId = move.Id; a.Phase = CombatPhase::Tell;
    a.PhaseLength = move.TellTicks; a.PhaseTick = move.TellTicks - 1; a.FacingDeci = 1800;
    return f;
}
void TestDefinitionsAndGeometry()
{
    Check(FindEncounter("missing") == nullptr, "unknown encounter returns null");
    for (const auto id : Ids) Check(IsEncounterValid(*FindEncounter(id)), "all built-ins validate");
    const auto& a = PlayerCombatMove(0); const auto& b = PlayerCombatMove(1);
    const auto& c = PlayerCombatMove(2); const auto& h = PlayerCombatMove(3);
    Check(a.TellTicks == 8 && a.ActiveTicks == 4 && a.RecoveryTicks == 14 && a.DamageMilli == 14000, "light one binding tuning");
    Check(b.TellTicks == 9 && b.ActiveTicks == 4 && b.RecoveryTicks == 16 && b.DamageMilli == 15000, "light two binding tuning");
    Check(c.TellTicks == 12 && c.ActiveTicks == 5 && c.RecoveryTicks == 22 && c.DamageMilli == 22000, "light three binding tuning");
    Check(h.TellTicks == 22 && h.ActiveTicks == 5 && h.RecoveryTicks == 28 && h.DamageMilli == 38000 && h.BreaksGuard, "heavy binding tuning");
    Check(CombatDirection(0) == CombatPoint{10000, 0} && CombatDirection(900) == CombatPoint{0, 10000}, "fixed sine cardinal axes");
    for (int angle = 0; angle < 3600; angle += 7)
    {
        const auto p = Offset({}, angle, 1000);
        Check(CombatInArc({}, p, angle, 100, 1001), "wraparound arc contains its centre");
        Check(!CombatInArc({}, p, angle + 1800, 1400, 1001), "front guard excludes rear");
        Check(CombatInArc({}, p, CombatFacing({}, p), 10, 1001), "integer facing agrees with geometry");
    }
    Check(CombatInArc({}, {0, 1000}, 0, 1800, 1000), "semicircle includes boundary");
    Check(!CombatInArc({}, {1501, 0}, 0, 1000, 1500), "reach boundary excludes one millimetre beyond");
    Check(!CombatInArc({std::numeric_limits<int>::min(), 0}, {std::numeric_limits<int>::max(), 0}, 0, 3600, 1500), "extreme geometry cannot overflow");
    auto bad = *FindEncounter(Ids[0]); bad.MoveCount = 5;
    auto f = StartCombat(bad, {}, 0); CombatEventList out;
    Check(f.Outcome == CombatOutcome::Lost && !f.ValidDefinition, "invalid definition fails closed");
    const auto before = f; StepCombat(f, {}, out); Check(f == before && out.Count == 0, "invalid fight is inert");
}
CombatInput Careful(const CombatFight& f)
{
    // No preparation, ability or assistance: parry the baton, dodge the shove,
    // and walk out at 125 mm/tick when conserving stamina for consecutive shoves.
    CombatInput in;
    std::size_t threat = 0, target = 0;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
    {
        const auto& a = f.Fighters[i];
        if (a.Phase == CombatPhase::Standby) continue;
        if (target == 0) target = i;
        if ((a.Phase == CombatPhase::Tell || a.Phase == CombatPhase::Active) && (a.HitMask & 1) == 0) threat = i;
    }
    if (threat != 0) target = threat;
    if (target == 0) return in;
    const auto& a = f.Fighters[target]; CombatPoint goal;
    bool safe = true;
    if (threat != 0)
    {
        const auto& m = f.Definition.Moves[static_cast<std::size_t>(a.MoveIndex)];
        const auto remaining = a.PhaseLength - a.PhaseTick;
        if (m.Guardable) in.Guard = a.Phase == CombatPhase::Active || remaining <= 1;
        else
        {
            in.Dodge = a.Phase == CombatPhase::Tell && remaining == 4;
            if (f.Fighters[0].StaminaMilli < 20000) goal.XMm = -2500;
        }
        safe = a.Phase == CombatPhase::Tell && remaining > (m.Guardable ? 18 : 22);
    }
    const auto position = f.Fighters[0].Position;
    in.XMm = position.XMm + std::clamp(goal.XMm - position.XMm, -125, 125);
    in.YMm = position.YMm + std::clamp(goal.YMm - position.YMm, -125, 125);
    in.FacingDeci = CombatFacing({in.XMm, in.YMm}, a.Position);
    in.Light = safe && !in.Guard && !in.Dodge && f.Fighters[0].Phase == CombatPhase::Idle &&
        f.Fighters[0].PhaseTick == f.Fighters[0].PhaseLength - 1 &&
        f.Fighters[0].StaminaMilli >= 29000 && CombatInArc({in.XMm, in.YMm}, a.Position, 0, 3600, 1500);
    return in;
}
void TestBotsAndReplay()
{
    for (const auto id : Ids) for (std::uint64_t seed = 0; seed < 12; ++seed)
    {
        auto f = StartCombat(*FindEncounter(id), {}, seed), replay = f;
        CombatEventList out, second;
        while (f.Outcome == CombatOutcome::Running)
        {
            const auto in = Careful(f); Step(f, in, out); Step(replay, in, second);
            for (std::size_t i = 0; i < out.Count; ++i)
                if (out.Items[i].Kind == CombatEventKind::Hit && out.Items[i].Who != 0)
                    std::cerr << id << " seed " << seed << " tick " << f.Tick << " move " << out.Items[i].MoveId
                        << " damage " << out.Items[i].AmountMilli << " player_phase " << static_cast<int>(f.Fighters[0].Phase)
                        << " phase_tick " << f.Fighters[0].PhaseTick << " stamina " << f.Fighters[0].StaminaMilli << '\n';
            Check(f == replay && out.Count == second.Count, "same seed and input produce identical state and digest");
            for (std::size_t i = 0; i < out.Count; ++i) Check(out.Items[i] == second.Items[i], "replayed events agree");
        }
        if (f.Outcome != CombatOutcome::Won) std::cerr << id << " seed " << seed << " ticks " << f.Tick << '\n';
        Check(f.Outcome == CombatOutcome::Won, "every encounter won by careful zero-preparation bot");
        if (f.Metrics.HitsTaken != 0 || f.Fighters[1].Touches != 0)
            std::cerr << id << " seed " << seed << " hits " << f.Metrics.HitsTaken << " touches " << f.Fighters[1].Touches
                << " parries " << f.Metrics.Parries << " dodges " << f.Metrics.Dodges << '\n';
        Check(f.Metrics.HitsTaken == 0 && f.Fighters[1].Touches == 0, "careful bot wins untouched without ability or assistance");
        auto idle = StartCombat(*FindEncounter(id), {}, seed);
        while (idle.Outcome == CombatOutcome::Running) Step(idle, {}, out);
        Check(idle.Outcome == CombatOutcome::Lost && idle.Tick < idle.Definition.MaxTicks, "idle bot loses through contact before timeout");
        const auto terminal = f; Step(f, {}, out);
        Check(f == terminal && out.Count == 0 && ResultOf(f) == ResultOf(replay), "terminal calls are immutable and emit no duplicate result");
    }
}
void TestEveryMoveDefensible()
{
    for (const auto id : Ids)
    {
        const auto& d = *FindEncounter(id);
        for (std::size_t j = 0; j < d.MoveCount; ++j) for (int strategy = 0; strategy < 3; ++strategy)
        {
            auto f = StartCombat(SingleMove(d.Moves[j]), {}, 1); CombatEventList out;
            bool answered = false; std::uint32_t firstActive = 0;
            for (int tick = 0; tick < 250 && !answered; ++tick)
            {
                auto in = At({0, 0}); const auto& a = f.Fighters[1];
                if (strategy == 0 && a.Phase == CombatPhase::Tell && a.PhaseTick == a.PhaseLength - 4) in.Dodge = true;
                if (strategy == 1) in.Guard = true;
                if (strategy == 2 && (a.Phase == CombatPhase::Tell || a.Phase == CombatPhase::Active)) in = At({-5000, 0});
                if (strategy == 1 && !d.Moves[j].Guardable) in = At({-5000, 0});
                Step(f, in, out);
                if (Has(out, CombatEventKind::ActiveStarted)) firstActive = f.Tick;
                answered = f.Fighters[1].Phase == CombatPhase::Recovery;
            }
            Check(answered && firstActive >= static_cast<std::uint32_t>(d.Moves[j].TellTicks), "full readable tell precedes every active phase including feint");
            Check(f.Metrics.DamageTakenMilli == 0 || (strategy == 1 && d.Moves[j].Guardable), "each move dodged, guarded or walked out of");
            if (!d.Moves[j].Feint && strategy == 0) Check(f.Metrics.Dodges == 1 && f.Metrics.HitsTaken == 0, "every real move actually contacts dodge invulnerability");
            if (d.Moves[j].Feint) Check(f.Metrics.HitsTaken == 0 && f.Metrics.Dodges == 0, "feint never contacts");
        }
    }
}
void TestGuardParryBalance()
{
    auto thrust = FindEncounter(Ids[3])->Moves[1]; CombatEventList out;
    for (const int window : {8, 12, 16}) for (const int age : {window, window + 1})
    {
        CombatEnvelope e; e.ParryTicks = window; auto f = Imminent(thrust, e);
        f.GuardHeld = true; f.GuardPressedTick = f.Tick + 1 - static_cast<std::uint32_t>(age);
        auto in = At({0, 0}); in.Guard = true; Step(f, in, out);
        Check((f.Metrics.Parries == 1) == (age <= window), "inclusive parry boundary and assistance windows");
        if (age > window) Check(f.Metrics.DamageTakenMilli == 3600 && f.Fighters[0].StaminaMilli == 85600, "guard pays twenty percent resolve and eighty percent stamina");
    }
    auto f = Imminent(thrust); f.Definition.LinkedBarrier = true; f.Fighters[1].BalanceMilli = 20000;
    auto in = At({0, 0}); in.Guard = true; Step(f, in, out);
    Check(Has(out, CombatEventKind::BarrierDown) && !f.Definition.LinkedBarrier && f.Fighters[1].Phase == CombatPhase::Stagger, "parry breaks barrier and zero balance staggers");
    in.Guard = false; in.XMm = -5000;
    for (int i = 0; i < 59; ++i) Step(f, in, out);
    Check(f.Fighters[1].Phase == CombatPhase::Stagger, "opponent stagger lasts full sixty ticks");
    Step(f, in, out); Check(f.Fighters[1].BalanceMilli == 40000, "balance refills after stagger");
    f = Imminent(thrust); f.GuardHeld = true; f.GuardPressedTick = 0; f.Fighters[0].StaminaMilli = 100;
    in = At({0, 0}); in.Guard = true; Step(f, in, out);
    Check(Has(out, CombatEventKind::GuardBroken) && f.Fighters[0].PhaseLength == 45 && f.Fighters[0].StaminaMilli == 0, "empty stamina breaks guard for forty-five ticks");
    f = Imminent(thrust); in = At({0, 0}, 1800); in.Guard = true; Step(f, in, out);
    Check(f.Metrics.HitsTaken == 1 && f.Metrics.Parries == 0 && f.Metrics.DamageTakenMilli == 18000, "rear contact bypasses held guard");
    thrust.BreaksGuard = true; f = Imminent(thrust); f.GuardHeld = true; f.GuardPressedTick = 0;
    in.FacingDeci = 0; Step(f, in, out); Check(Has(out, CombatEventKind::GuardBroken), "guard-breaking move staggers a late guard");
}
void TestPlayerTimingAndDodge()
{
    auto f = StartCombat(*FindEncounter(Ids[0]), {}, 2); CombatEventList out;
    auto in = At({-5000, 0}); in.Light = true; Step(f, in, out);
    Check(f.Fighters[0].Phase == CombatPhase::Tell && f.Fighters[0].StaminaMilli == 91000, "light starts at tell tick zero and costs nine thousand");
    in.Light = false; in.Dodge = true;
    for (int i = 0; i < 7; ++i) Step(f, in, out);
    Check(f.Fighters[0].Phase == CombatPhase::Tell, "dodge cannot cancel strike startup");
    Step(f, in, out); Check(f.Fighters[0].Phase == CombatPhase::Active && f.Fighters[0].PhaseTick == 0, "light active begins after eight startup ticks");
    for (int i = 0; i < 4; ++i) Step(f, in, out);
    Check(f.Fighters[0].Phase == CombatPhase::Dodge && f.Fighters[0].StaminaMilli == 71000, "dodge cancels recovery and costs twenty thousand");
    in.Dodge = false; in.DodgeDeci = -1;
    for (int i = 0; i < 26; ++i) Step(f, in, out);
    Check(f.Fighters[0].Phase == CombatPhase::Idle, "dodge ends after twenty-six ticks");
    const auto stamina = f.Fighters[0].StaminaMilli;
    for (int i = 0; i < 39; ++i) Step(f, in, out);
    Check(f.Fighters[0].StaminaMilli == stamina, "no regeneration before forty idle ticks");
    Step(f, in, out); Check(f.Fighters[0].StaminaMilli == stamina + 500, "five hundred regeneration after forty idle ticks");
    f = StartCombat(*FindEncounter(Ids[0]), {}, 4); in.Light = true;
    for (int i = 0; i < 64; ++i) Step(f, in, out);
    Check(f.Fighters[0].MoveIndex == 2 && f.Metrics.StaminaSpentMilli == 27000, "buffered light sequence reaches third link");
    f = StartCombat(*FindEncounter(Ids[0]), {}, 4); f.NextLight = 1; f.ChainTicks = 22;
    in.Light = false; in.Heavy = true; Step(f, in, out);
    Check(f.NextLight == 0, "heavy discards a previous light chain");
    in.Heavy = false; in.Light = true; Step(f, in, out); in.Light = false;
    for (int i = 0; i < 54; ++i) Step(f, in, out);
    Check(f.Fighters[0].Phase == CombatPhase::Idle && f.Metrics.StaminaSpentMilli == 24000, "heavy cannot chain into buffered light");
    for (const int dodgeTick : {2, 3, 16, 17})
    {
        f = Imminent(FindEncounter(Ids[3])->Moves[1]); auto& p = f.Fighters[0];
        p.Phase = CombatPhase::Dodge; p.PhaseLength = 26; p.PhaseTick = dodgeTick - 1; p.MoveId = "move.player.dodge";
        Step(f, {}, out); Check((f.Metrics.HitsTaken == 0) == (dodgeTick >= 3 && dodgeTick <= 16), "exact dodge invulnerability endpoints");
    }
}
void TestWeakPointsBarrierAndPassing()
{
    CombatEventList out;
    auto f = StartCombat(*FindEncounter(Ids[3]), {}, 1);
    auto& a = f.Fighters[1]; a.MoveIndex = 0; a.MoveId = f.Definition.Moves[0].Id;
    a.Phase = CombatPhase::Active; a.PhaseLength = 12; a.PhaseTick = 11; a.FacingDeci = 1800;
    auto in = At(Offset(a.Position, 900, 1000), 2700); in.Light = true;
    Step(f, in, out); Check(Has(out, CombatEventKind::WeakPointOpened) && a.WeakTicksLeft == 60, "sweep opens shoulder arc for sixty ticks");
    for (int i = 0; i < 40 && f.Outcome == CombatOutcome::Running; ++i) Step(f, in, out);
    Check(f.Outcome == CombatOutcome::Won && a.Latches == 2 && f.Metrics.Latches == 2, "two shoulder strikes cause immediate standby win");
    for (const auto id : {Ids[3], Ids[4], Ids[5], Ids[6]})
    {
        f = StartCombat(*FindEncounter(id), {}, 2);
        while (f.BlindTicksLeft == 0 && f.Outcome == CombatOutcome::Running)
        { in = Careful(f); in.Light = false; Step(f, in, out); }
        Check(f.Outcome == CombatOutcome::Running && f.BlindTicksLeft == f.Definition.BlindTicks, "authored sweep cycle opens full blind window");
        const auto expected = f.Definition.SweepsPerBlind;
        bool cycle = false;
        for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
            cycle = cycle || f.Fighters[i].SweepsCompleted == static_cast<std::uint32_t>(expected);
        Check(cycle, "ridge waits two sweeps; weir waits one three-bell sweep");
        while (f.Fighters[0].Position != CombatPoint{3000, 2500} && f.Outcome == CombatOutcome::Running)
        {
            const auto p = f.Fighters[0].Position;
            in = At({p.XMm + std::clamp(3000 - p.XMm, -100, 100), p.YMm + std::clamp(2500 - p.YMm, -100, 100)});
            Step(f, in, out);
        }
        Check(f.Outcome == CombatOutcome::Running, "leeward lane can be reached at one hundred millimetres per tick");
        auto blocked = f; blocked.PassBroken = true;
        in.XMm = 4000; Step(blocked, in, out); Check(blocked.Outcome == CombatOutcome::Running, "broken pass attempt cannot cross");
        for (int x = 3100; x <= 3500; x += 100) { in.XMm = x; Step(f, in, out); }
        Check(f.Outcome == CombatOutcome::Passed && f.Metrics.HitsLanded == 0 && Has(out, CombatEventKind::Passed), "walk across exit during blind window without a strike");
    }
    f = StartCombat(*FindEncounter(Ids[3]), {}, 0); in = At({3000, 2500}); Step(f, in, out);
    in.XMm = 4000; Step(f, in, out); Check(f.Outcome == CombatOutcome::Running, "closed exit never passes");
    auto unlinked = StartCombat(*FindEncounter(Ids[4]), {}, 0); auto linked = unlinked;
    unlinked.Definition.LinkedBarrier = false;
    for (auto* fight : {&linked, &unlinked})
    {
        fight->Fighters[1].Position = {1000, 0}; fight->Fighters[2].Position = {9000, 9000};
        auto& p = fight->Fighters[0]; p.Phase = CombatPhase::Tell; p.PhaseLength = 8; p.PhaseTick = 7;
        p.MoveIndex = 0; p.MoveId = PlayerCombatMove(0).Id; Step(*fight, {}, out);
    }
    Check(linked.Metrics.DamageDealtMilli == 7000 && unlinked.Metrics.DamageDealtMilli == 14000, "linked barrier exactly halves damage");
    unlinked = StartCombat(*FindEncounter(Ids[3]), {}, 0);
    auto& p = unlinked.Fighters[0]; p.Phase = CombatPhase::Tell; p.PhaseLength = 8; p.PhaseTick = 7;
    p.MoveIndex = 0; p.MoveId = PlayerCombatMove(0).Id;
    unlinked.Fighters[1].Position = {1000, 0}; unlinked.Fighters[1].Phase = CombatPhase::Stagger; unlinked.Fighters[1].PhaseLength = 60;
    Step(unlinked, {}, out); Check(unlinked.Metrics.DamageDealtMilli == 21000, "stagger increases damage by half");
    for (const int index : {0, 3})
    {
        auto d = SingleMove(FindEncounter(Ids[3])->Moves[1]); f = StartCombat(d, {}, 1);
        f.Fighters[1].Guarding = true;
        auto& strike = f.Fighters[0]; strike.MoveIndex = index; strike.MoveId = PlayerCombatMove(index).Id;
        strike.Phase = CombatPhase::Tell; strike.PhaseLength = PlayerCombatMove(index).TellTicks; strike.PhaseTick = strike.PhaseLength - 1;
        Step(f, {}, out);
        Check(f.Metrics.DamageDealtMilli == (index == 3 ? 38000 : 2800), "heavy breaks opponent guard; light pays guard chip");
        Check(Has(out, CombatEventKind::GuardBroken) == (index == 3), "player heavy executes guard break against a defending fighter");
        if (index == 3) Check(f.Fighters[1].PhaseLength == 45, "opponent guard break also lasts forty-five ticks");
    }
    for (const auto id : {Ids[5], Ids[6]})
    {
        auto d = *FindEncounter(id); d.Spawn[1] = {9000, 9000}; f = StartCombat(d, {}, 1);
        auto& ring = f.Fighters[1]; ring.MoveIndex = 0; ring.MoveId = d.Moves[0].Id;
        ring.Phase = CombatPhase::Active; ring.PhaseLength = d.Moves[0].ActiveTicks;
        ring.PhaseTick = ring.PhaseLength - 1; ring.FacingDeci = 1800;
        in = At({0, 0}); in.Light = true; Step(f, in, out);
        Check(ring.WeakTicksLeft == 150, "three bells and sweep open a full one hundred fifty tick pawl window");
        for (int i = 0; i < 8; ++i) Step(f, in, out);
        Check(ring.Latches == 1 && ring.Phase == CombatPhase::Standby, "one clean pawl strike disables that pylon");
        Check((f.Outcome == CombatOutcome::Won) == (d.OpponentCount == 1), "a linked partner must also be disabled");
    }
    f = Imminent(FindEncounter(Ids[3])->Moves[1]); f.Definition.HasExit = true; f.BlindTicksLeft = 20;
    Step(f, {}, out); Check(f.PassBroken, "real contact breaks a pass attempt");
    in = At({3000, 2500}); Step(f, in, out); in.XMm = 4000; Step(f, in, out);
    Check(f.Outcome == CombatOutcome::Running, "a contacted player cannot finish the same blind-window crossing");
}
void TestTouchesAssistanceAndExtremes()
{
    auto f = Imminent(FindEncounter(Ids[0])->Moves[2]); f.Definition.TouchBout = true;
    auto& p = f.Fighters[0]; p.Phase = CombatPhase::Tell; p.PhaseLength = 8; p.PhaseTick = 7;
    p.MoveIndex = 0; p.MoveId = PlayerCombatMove(0).Id; CombatEventList out; Step(f, {}, out);
    Check(p.Touches == 0 && f.Fighters[1].Touches == 0 && f.Metrics.DoubleTouches == 1 && !Has(out, CombatEventKind::Touch), "simultaneous clean touches score for neither");
    CombatEnvelope envelope; envelope.FrozenReserve = 99; envelope.TellPermille = 1500;
    envelope.ParryTicks = 16; envelope.IncomingDamagePermille = 500;
    f = StartCombat(*FindEncounter(Ids[3]), envelope, 99);
    Check(f.StaminaMaxMilli == 115000 && ResultOf(f).Assistance.FrozenReserve == 10, "only frozen reserve expands stamina and assistance is recorded");
    while (f.Fighters[1].Phase != CombatPhase::Tell) Step(f, {}, out);
    Check(f.Fighters[1].PhaseLength == 75, "assistance lengthens full tell by one and a half");
    f = Imminent(FindEncounter(Ids[3])->Moves[1], envelope); Step(f, {}, out);
    Check(f.Metrics.DamageTakenMilli == 9000, "assistance reduces incoming damage");
    f = StartCombat(*FindEncounter(Ids[0]), {}, 0);
    auto in = At({std::numeric_limits<int>::min(), std::numeric_limits<int>::max()}, std::numeric_limits<int>::min()); Step(f, in, out);
    Check(f.Fighters[0].Position == CombatPoint{-CombatArenaMm, CombatArenaMm}, "extreme inputs clamp safely");
    auto other = StartCombat(*FindEncounter(Ids[0]), {}, 0); in.FacingDeci += 3600; Step(other, in, out);
    Check(f.InputDigest != other.InputDigest, "digest records raw inputs rather than silently dropping equivalent samples");
    auto d = *FindEncounter(Ids[0]); d.MaxTicks = 2; f = StartCombat(d, {}, 0);
    Step(f, {}, out); Step(f, {}, out); Check(f.Outcome == CombatOutcome::Lost && f.Tick == 2, "timeout is a bounded terminal loss");
}
void TestWindowsAndMoveSelection()
{
    CombatEventList out;
    for (const int delay : {21, 22})
    {
        auto d = *FindEncounter(Ids[0]); d.Spawn[0] = {9000, 9000}; d.FixedInPlace = true;
        auto f = StartCombat(d, {}, 1); auto& p = f.Fighters[0];
        p.MoveIndex = 0; p.MoveId = PlayerCombatMove(0).Id; p.Phase = CombatPhase::Recovery;
        p.PhaseLength = delay + 1; // isolate buffer expiry without ending an actual strike early
        auto in = At({0, 0}); in.Light = true; Step(f, in, out); in.Light = false;
        for (int i = 0; i < delay; ++i) Step(f, in, out);
        Check((p.Phase == CombatPhase::Tell) == (delay == 21), "press survives twenty-one following ticks and expires at twenty-two");
    }
    for (const auto id : Ids)
    {
        auto d = *FindEncounter(id); d.TouchBout = false; d.OpponentResolveMilli = 100000;
        auto f = StartCombat(d, {}, 331); std::array<int, 3> last{{-1, -1, -1}}, previous{{-1, -1, -1}};
        auto in = At({-11000, -11000});
        for (int tick = 0; tick < 1800; ++tick)
        {
            // Keep the sequence observable without damage or strikes at the body.
            in.XMm = (tick / 100) % 2 == 0 ? -11000 : 11000;
            Step(f, in, out);
            for (std::size_t i = 0; i < out.Count; ++i)
                if (out.Items[i].Kind == CombatEventKind::TellStarted && out.Items[i].Who != 0)
                {
                    const auto who = out.Items[i].Who; const auto move = f.Fighters[who].MoveIndex;
                    if (d.MoveCount > 1) Check(move != last[who] || move != previous[who], "keyed selection never repeats a multi-move actor three times");
                    previous[who] = last[who]; last[who] = move;
                }
            if (f.Outcome != CombatOutcome::Running) break;
        }
    }
    auto f = StartCombat(*FindEncounter(Ids[6]), {}, 5); auto in = At({-11000, 0});
    while (f.BlindTicksLeft == 0 && f.Outcome == CombatOutcome::Running) Step(f, in, out);
    Check(f.Outcome == CombatOutcome::Running, "pylon trough is reachable before the tick cap");
    for (int tick = 0; tick < 150; ++tick)
    {
        for (std::size_t i = 1; i <= 2; ++i)
            Check(f.Fighters[i].Phase != CombatPhase::Tell && f.Fighters[i].Phase != CombatPhase::Active, "both pylons respect the whole shared trough");
        if (tick < 149) Step(f, in, out);
    }
    Check(f.BlindTicksLeft == 1, "trough includes opening tick and exactly one hundred fifty samples");
    Step(f, in, out); Check(f.BlindTicksLeft == 0, "trough expires at its exact boundary");
}
std::uint64_t Random(std::uint64_t& x) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return x; }
void TestRandomFights()
{
    const auto start = std::chrono::steady_clock::now(); std::uint64_t rng = 0x51a9b04d;
    for (int trial = 0; trial < 10000; ++trial)
    {
        const auto& d = *FindEncounter(Ids[static_cast<std::size_t>(trial) % Ids.size()]);
        CombatEnvelope envelope; envelope.FrozenReserve = static_cast<int>(Random(rng) % 7) + 4;
        auto f = StartCombat(d, envelope, Random(rng)); CombatEventList out;
        while (f.Outcome == CombatOutcome::Running)
        {
            CombatInput in;
            in.XMm = static_cast<int>(Random(rng) % 1001) - 500; in.YMm = static_cast<int>(Random(rng) % 1001) - 500;
            in.FacingDeci = static_cast<int>(Random(rng) % 14401) - 7200; in.DodgeDeci = in.FacingDeci;
            const auto buttons = Random(rng); in.Light = (buttons & 3) == 0; in.Heavy = (buttons & 31) == 0;
            in.Guard = (buttons & 7) == 1; in.Dodge = (buttons & 31) == 2;
            Step(f, in, out); ++RandomTicks;
            if (d.FixedInPlace) for (std::size_t i = 1; i <= d.OpponentCount; ++i)
                Check(f.Fighters[i].Position == d.Spawn[i - 1], "pylons remain fixed for every random tick");
        }
        Check(f.Tick > 0 && f.Tick <= d.MaxTicks, "ten thousand random fights reach a bounded result");
    }
    const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count();
    std::cout << "Random-input fights: 10000, ticks: " << RandomTicks << ", elapsed_ms: " << ms << '\n';
    Check(ms < 20000, "random-input test stays under twenty seconds");
}
}
int main()
{
    const auto start = std::chrono::steady_clock::now();
    TestDefinitionsAndGeometry(); TestBotsAndReplay(); TestEveryMoveDefensible(); TestGuardParryBalance();
    TestPlayerTimingAndDodge(); TestWeakPointsBarrierAndPassing(); TestTouchesAssistanceAndExtremes();
    TestWindowsAndMoveSelection(); TestRandomFights();
    const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count();
    Check(ms < 20000, "whole test executable stays under twenty seconds");
    std::cout << "CombatRulesTests passed (" << Checks << " checks), total_ms: " << ms << '\n';
}
