#include "CombatInternal.h"

#include <algorithm>

// The order of one tick, and what happens when strikes meet bodies. Definitions are in
// CombatDefs.cpp, movement and hit shapes in CombatMotion.cpp.
namespace PerfectWorld
{
using namespace CombatInternal;
namespace
{
using Phase = CombatPhase;
using Event = CombatEventKind;
constexpr std::int32_t GuardArcDeci = 1400;
constexpr std::int32_t ParryBalanceMilli = 20000;
constexpr std::int32_t DodgeSafeFirst = 3, DodgeSafeLast = 16;
constexpr std::int32_t DodgeHeadTicks = 2; // no tell begins this early in a dodge
constexpr std::int32_t HeavyIndex = 3;
constexpr std::int32_t NearMm = 1500; // the range half of the move draw
constexpr std::int32_t LongestParryTicks = 16;
constexpr std::string_view DodgeId = "move.player.dodge";

std::int32_t Permille(std::int32_t amount, std::int32_t permille) noexcept
{
    return static_cast<std::int32_t>(static_cast<std::int64_t>(amount) * permille / 1000);
}
void Emit(const CombatFight& f, CombatEventList& out, Event kind, std::size_t who, std::size_t target,
    std::int32_t amount = 0) noexcept
{
    if (out.Count == out.Items.size()) { out.Overflow = true; return; }
    const auto at = f.Fighters[target].Position;
    const auto where = who == target ? at : Offset(at, CombatFacing(at, f.Fighters[who].Position), CombatBodyMm);
    out.Items[out.Count++] = {f.Tick, kind, who, target, where, f.Fighters[who].MoveId, amount};
}
void HitPause(CombatEventList& out, std::uint32_t ms) noexcept { out.HitPauseMs = std::max(out.HitPauseMs, ms); }
void PhaseTo(CombatantState& a, Phase phase, std::int32_t length) noexcept
{
    a.Phase = phase; a.PhaseTick = 0; a.PhaseLength = length; a.Guarding = false;
}
void Idle(CombatantState& a, std::int32_t length) noexcept
{
    PhaseTo(a, Phase::Idle, length); a.MoveIndex = -1; a.MoveId = {};
}
/** Idle and not serving out a pause. */
bool Ready(const CombatantState& a) noexcept { return a.Phase == Phase::Idle && a.PhaseTick >= a.PhaseLength - 1; }
/** Staggered, thrown or paused by the rules, as against busy with something the player chose. The
 * first ticks of a dodge count too: it outlasts the shortest tell, but is untouchable only early on. */
bool PlayerHelpless(const CombatFight& f) noexcept
{
    const auto& p = f.Fighters[0];
    return f.PushTicksLeft > 0 || p.Phase == Phase::Stagger || (p.Phase == Phase::Idle && !Ready(p)) ||
        (p.Phase == Phase::Dodge && p.PhaseTick < DodgeHeadTicks);
}
void ClearPlayerPlans(CombatFight& f) noexcept
{
    f.Buffered = CombatPress::None; f.BufferTicks = 0; f.NextLight = 0; f.ChainTicks = 0;
}
/** The turn goes to the next opponent still standing. */
void Handover(CombatFight& f, std::size_t from) noexcept
{
    const auto count = f.Definition.OpponentCount;
    for (std::size_t i = 0; i < count; ++i)
    {
        from = from % count + 1;
        if (f.Fighters[from].Phase != Phase::Standby) { f.NextOpponent = from; return; }
    }
}
void StartMove(CombatFight& f, std::size_t who, std::int32_t index, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[who];
    a.MoveIndex = index;
    const auto& m = MoveOf(f, who);
    a.MoveId = m.Id; a.HitMask = 0;
    PhaseTo(a, Phase::Tell, who == 0 ? m.TellTicks : (m.TellTicks * f.Envelope.TellPermille + 999) / 1000);
    a.PreviousMove = a.LastMove; a.LastMove = index; ++a.MovesStarted;
    Emit(f, out, Event::TellStarted, who, who);
}
/** A chime has sounded in full. Enough of them open the leeward blind arc. */
void CountSweep(CombatFight& f, std::size_t who) noexcept
{
    if (!MoveOf(f, who).OpensWeakPoint || f.BlindTicksLeft > 0) return;
    if (++f.SweepsInCycle < f.Definition.SweepsPerBlind) return;
    f.SweepsInCycle = 0; f.BlindTicksLeft = f.Definition.BlindTicks;
}
void Advance(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[who];
    if (a.WeakTicksLeft > 0) --a.WeakTicksLeft;
    if (a.Phase == Phase::Standby || a.Phase == Phase::Idle || ++a.PhaseTick < a.PhaseLength) return;
    switch (a.Phase)
    {
    case Phase::Tell:
        PhaseTo(a, Phase::Active, MoveOf(f, who).ActiveTicks);
        Emit(f, out, Event::ActiveStarted, who, who);
        return;
    case Phase::Active:
        PhaseTo(a, Phase::Recovery, MoveOf(f, who).RecoveryTicks);
        if (who == 0) return;
        Handover(f, who);
        CountSweep(f, who);
        if (!MoveOf(f, who).OpensWeakPoint) return;
        a.WeakTicksLeft = f.Definition.WeakTicks;
        a.WeakArcDeci = CombatAngle(a.FacingDeci + f.Definition.WeakOffsetDeci);
        a.WeakWidthDeci = f.Definition.WeakWidthDeci;
        Emit(f, out, Event::WeakPointOpened, who, who);
        return;
    default: break;
    }
    if (who != 0)
    {
        if (a.Phase == Phase::Stagger) a.BalanceMilli = f.Definition.OpponentBalanceMilli;
        Idle(a, f.Definition.IdleTicks);
        return;
    }
    if (a.Phase == Phase::Recovery && a.MoveIndex < HeavyIndex)
    {
        f.NextLight = (a.MoveIndex + 1) % HeavyIndex; f.ChainTicks = CombatChainTicks;
    }
    const auto guarding = a.Guarding; // a guard raised in recovery stays up, and is paid for once
    Idle(a, 1);
    a.Guarding = guarding;
}
void Spend(CombatFight& f, std::int32_t cost) noexcept
{
    auto& stamina = f.Fighters[0].StaminaMilli;
    const auto paid = std::min(stamina, cost);
    stamina -= paid; f.Metrics.StaminaSpentMilli += paid; f.IdleTicks = 0;
}
void Stagger(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[who];
    if (who == 0) ClearPlayerPlans(f);
    else
    {
        if (a.Phase == Phase::Active) CountSweep(f, who); // answering a chime well must not undo it
        a.BalanceMilli = 0; a.WeakTicksLeft = 0;
        Handover(f, who);
    }
    PhaseTo(a, Phase::Stagger, who == 0 ? CombatPlayerStaggerTicks : CombatOpponentStaggerTicks);
    Emit(f, out, Event::Staggered, who, who);
}
void Standby(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    PhaseTo(f.Fighters[who], Phase::Standby, 1);
    f.Fighters[who].WeakTicksLeft = 0;
    if (f.NextOpponent == who) Handover(f, who);
    Emit(f, out, Event::Standby, who, who);
}
void Remember(CombatFight& f, const CombatInput& in) noexcept
{
    if (in.Light || in.Heavy || in.Dodge)
    {
        f.Buffered = in.Dodge ? CombatPress::Dodge : in.Heavy ? CombatPress::Heavy : CombatPress::Light;
        f.BufferTicks = CombatBufferTicks; f.BufferedDodgeDeci = CombatAngle(in.DodgeDeci);
    }
    else if (f.BufferTicks > 0) --f.BufferTicks;
    else f.Buffered = CombatPress::None;
}
/** Some opponent is telling or striking and has not yet met the player. */
bool StrikeOnItsWay(const CombatFight& f) noexcept
{
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
    {
        const auto& a = f.Fighters[i];
        if (a.Phase == Phase::Tell || (a.Phase == Phase::Active && (a.HitMask & 1) == 0)) return true;
    }
    return false;
}
/** A guard may be kept up between strikes only with the breath of a dodge left, which is also more
 * than any blow of the built-in encounters costs. With less it sinks, or does not rise, until the
 * button is pressed again. So stamina returns, and the next tell finds a guard that is down and can
 * parry. Once a strike is on its way the guard rises for its plain cost. */
void Guard(CombatFight& f, bool pressed, bool able) noexcept
{
    auto& p = f.Fighters[0];
    const auto left = p.StaminaMilli - (p.Guarding ? 0 : CombatGuardCostMilli);
    if (!pressed) f.GuardSunk = false;
    else if (left < CombatDodgeCostMilli && !StrikeOnItsWay(f)) f.GuardSunk = true;
    f.GuardHeldTicks = pressed && f.GuardPressed ? std::min(f.GuardHeldTicks + 1, LongestParryTicks + 1) : 0;
    f.GuardPressed = pressed;
    if (!pressed || !able || f.GuardSunk) p.Guarding = false;
    else if (!p.Guarding && p.StaminaMilli >= CombatGuardCostMilli)
    {
        Spend(f, CombatGuardCostMilli);
        p.Guarding = true; f.ParryArmed = f.GuardDownTicks >= CombatGuardRearmTicks;
    }
    f.GuardDownTicks = p.Guarding ? 0 : std::min(f.GuardDownTicks + 1, CombatGuardRearmTicks);
}
void PlayerActs(CombatFight& f, const CombatInput& in, CombatEventList& out) noexcept
{
    auto& p = f.Fighters[0];
    Remember(f, in);
    if (f.ChainTicks > 0 && --f.ChainTicks == 0) f.NextLight = 0;
    const auto ready = Ready(p);
    if (p.Phase == Phase::Idle && !ready) ++p.PhaseTick;
    const auto able = ready || p.Phase == Phase::Recovery;
    const auto dodges = able && f.Buffered == CombatPress::Dodge && p.StaminaMilli >= CombatDodgeCostMilli;
    Guard(f, in.Guard, able && !dodges);
    if (dodges)
    {
        Spend(f, CombatDodgeCostMilli);
        PhaseTo(p, Phase::Dodge, CombatDodgeTicks);
        p.MoveIndex = -1; p.MoveId = DodgeId; p.DodgeDeci = f.BufferedDodgeDeci;
        ClearPlayerPlans(f);
    }
    else if (ready && !p.Guarding && (f.Buffered == CombatPress::Light || f.Buffered == CombatPress::Heavy))
    {
        const auto index = f.Buffered == CombatPress::Heavy ? HeavyIndex : f.NextLight;
        const auto cost = PlayerCombatMove(static_cast<std::size_t>(index)).StaminaMilli;
        if (p.StaminaMilli >= cost)
        {
            Spend(f, cost); StartMove(f, 0, index, out); ClearPlayerPlans(f);
        }
    }
    if (p.Guarding || (p.Phase != Phase::Idle && p.Phase != Phase::Stagger)) f.IdleTicks = 0;
    else if (f.IdleTicks < CombatRegenDelayTicks) ++f.IdleTicks;
    else p.StaminaMilli = std::min(f.StaminaMaxMilli, p.StaminaMilli + CombatRegenMilli);
}
std::uint64_t Mix(std::uint64_t x) noexcept
{
    x ^= x >> 30; x *= 0xbf58476d1ce4e5b9ull; x ^= x >> 27; x *= 0x94d049bb133111ebull; return x ^ (x >> 31);
}
/** The player can pay for a guard, or for a dodge where only that will do. Somebody out of breath is
 * circled until some returns. A guard that is up between strikes has the breath of a dodge behind it. */
bool CanAnswer(const CombatantState& player, const CombatMoveDef& m) noexcept
{
    return player.StaminaMilli >= (m.Guardable ? CombatGuardCostMilli : CombatDodgeCostMilli);
}
/** The next move of one opponent, or -1 to keep closing in. Drawn from seed, step and range. */
std::int32_t ChooseMove(const CombatFight& f, std::size_t who) noexcept
{
    const auto& a = f.Fighters[who];
    const auto& d = f.Definition;
    const auto goal = f.Fighters[0].Position;
    if (d.MoveCount == 1 && d.FixedInPlace) return !d.Moves[0].Guardable || CanAnswer(f.Fighters[0], d.Moves[0]) ? 0 : -1;
    // Chimes come every other action, so that weak points and the blind arc can be counted on.
    const auto chimes = d.MoveCount > 1 && d.Moves[0].OpensWeakPoint;
    std::array<std::int32_t, CombatMoveLimit> usable{};
    std::size_t count = 0;
    for (std::size_t i = 0; i < d.MoveCount; ++i)
    {
        const auto& m = d.Moves[i];
        const auto index = static_cast<std::int32_t>(i);
        if (chimes && (i == 0) != (a.MovesStarted % 2 == 0)) continue;
        if (d.MoveCount > 1 && index == a.LastMove && index == a.PreviousMove) continue;
        if (!CanAnswer(f.Fighters[0], m) && (m.Guardable || d.MoveCount > 1)) continue;
        const auto anywhere = d.CoversNarrows && m.OpensWeakPoint;
        if (anywhere || Within(a.Position, goal, m.ReachMm + m.LungeMm + CombatBodyMm)) usable[count++] = index;
    }
    if (count == 0) return -1;
    auto key = f.Seed;
    HashText(key, d.Id);
    const auto range = Within(a.Position, goal, NearMm) ? 0ull : 1ull;
    return usable[static_cast<std::size_t>(Mix(key ^ Mix(a.MovesStarted + 1ull) ^ Mix(who << 32) ^ range) % count)];
}
void OpponentsAct(CombatFight& f, CombatEventList& out) noexcept
{
    const auto& d = f.Definition;
    bool busy = PlayerHelpless(f) || (d.FixedInPlace && f.BlindTicksLeft > 0);
    for (std::size_t i = 1; i <= d.OpponentCount; ++i)
    {
        MoveOpponent(f, i);
        busy = busy || f.Fighters[i].Phase == Phase::Tell || f.Fighters[i].Phase == Phase::Active;
    }
    for (std::size_t i = 1; i <= d.OpponentCount; ++i)
    {
        auto& a = f.Fighters[i];
        if (a.Phase == Phase::Idle)
        {
            if (!Ready(a)) ++a.PhaseTick;
            else if (const auto index = busy || f.NextOpponent != i ? -1 : ChooseMove(f, i); index >= 0)
            {
                StartMove(f, i, index, out); busy = true;
            }
        }
        a.Guarding = d.HoldsGuard && (a.Phase == Phase::Idle || a.Phase == Phase::Tell);
    }
}
/** World angles of the strike in progress, for the presenter. */
void ShowSweep(CombatFight& f, std::size_t who) noexcept
{
    auto& a = f.Fighters[who];
    if (a.MoveIndex < 0 || a.Phase < Phase::Tell || a.Phase > Phase::Recovery) return;
    const auto& m = MoveOf(f, who);
    const auto span = m.SweepEndDeci - m.SweepStartDeci;
    a.SweepStartDeci = CombatAngle(a.FacingDeci + m.SweepStartDeci);
    a.SweepEndDeci = CombatAngle(a.FacingDeci + m.SweepEndDeci);
    a.SweepNowDeci = a.Phase == Phase::Tell ? a.SweepStartDeci : a.Phase == Phase::Recovery ? a.SweepEndDeci
        : CombatAngle(a.FacingDeci + m.SweepStartDeci + span * (a.PhaseTick + 1) / a.PhaseLength);
}
/** An opponent's strike has met the player. True for a clean touch in a touch bout. */
bool StrikePlayer(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    auto& p = f.Fighters[0];
    auto& a = f.Fighters[who];
    const auto& m = MoveOf(f, who);
    a.HitMask |= 1;
    if (p.Phase == Phase::Dodge && p.PhaseTick >= DodgeSafeFirst && p.PhaseTick <= DodgeSafeLast)
    {
        ++f.Metrics.Dodges; Emit(f, out, Event::Dodged, 0, who);
        return false;
    }
    auto damage = Permille(m.DamageMilli, f.Envelope.IncomingDamagePermille);
    if (p.Guarding && m.Guardable &&
        CombatInArc(p.Position, a.Position, p.FacingDeci, GuardArcDeci, 2 * CombatArenaMm))
    {
        if (f.ParryArmed && f.GuardHeldTicks <= f.Envelope.ParryTicks)
        {
            ++f.Metrics.Parries; Emit(f, out, Event::Parried, 0, who); HitPause(out, 80);
            a.BalanceMilli = std::max(0, a.BalanceMilli - ParryBalanceMilli);
            if (f.Definition.LinkedBarrier)
            {
                if (f.BarrierDownTicks == 0) Emit(f, out, Event::BarrierDown, 0, who);
                f.BarrierDownTicks = CombatBarrierDownTicks;
            }
            if (a.BalanceMilli == 0) Stagger(f, who, out);
            return false;
        }
        f.PassBroken = true;
        ++f.Metrics.Blocks; Emit(f, out, Event::Guarded, 0, who);
        Spend(f, damage - damage / 5);
        damage /= 5;
        if (p.StaminaMilli == 0 || m.BreaksGuard)
        {
            Emit(f, out, Event::GuardBroken, who, 0); HitPause(out, 90);
            Stagger(f, 0, out);
        }
        if (f.Definition.TouchBout) return false;
    }
    else
    {
        f.PassBroken = true;
        ++f.Metrics.HitsTaken; HitPause(out, 80);
        if (f.Definition.HitPushMm > 0)
        {
            f.PushTicksLeft = CombatPushTicks;
            f.PushDeci = f.Definition.CoversNarrows ? 1800 : CombatFacing(a.Position, p.Position);
        }
        if (f.Definition.TouchBout) { Emit(f, out, Event::Hit, who, 0); return true; }
    }
    damage = std::min(p.ResolveMilli, damage);
    p.ResolveMilli -= damage; f.Metrics.DamageTakenMilli += damage;
    Emit(f, out, Event::Hit, who, 0, damage);
    return false;
}
/** The player's strike has met an opponent. True for a clean touch in a touch bout. */
bool StrikeOpponent(CombatFight& f, std::size_t target, const CombatMoveDef& m, CombatEventList& out) noexcept
{
    auto& p = f.Fighters[0];
    auto& a = f.Fighters[target];
    const auto& d = f.Definition;
    p.HitMask = static_cast<std::uint8_t>(p.HitMask | 1u << target);
    const auto staggered = a.Phase == Phase::Stagger;
    const auto guarded = a.Guarding &&
        CombatInArc(a.Position, p.Position, a.FacingDeci, GuardArcDeci, 2 * CombatArenaMm);
    HitPause(out, m.BreaksGuard ? 90 : 60);
    if (guarded)
    {
        Emit(f, out, Event::Guarded, target, 0);
        if (m.BreaksGuard) { Emit(f, out, Event::GuardBroken, 0, target); Stagger(f, target, out); }
    }
    else ++f.Metrics.HitsLanded;
    if (d.TouchBout)
    {
        if (!guarded) Emit(f, out, Event::Hit, 0, target);
        return !guarded;
    }
    auto damage = guarded ? m.DamageMilli / 5 : m.DamageMilli;
    const auto weak = !guarded && a.WeakTicksLeft > 0 &&
        CombatInArc(a.Position, p.Position, a.WeakArcDeci, a.WeakWidthDeci, 2 * CombatArenaMm);
    if (!weak && !staggered) damage = Permille(damage, d.PlatePermille);
    if (d.LinkedBarrier && f.BarrierDownTicks == 0) damage /= 2;
    if (staggered) damage = damage * 3 / 2;
    damage = std::min(a.ResolveMilli, damage);
    a.ResolveMilli -= damage; f.Metrics.DamageDealtMilli += damage;
    Emit(f, out, Event::Hit, 0, target, damage);
    if (weak)
    {
        a.WeakTicksLeft = 0; // one strike for each opening
        ++a.Latches; ++f.Metrics.Latches;
        Emit(f, out, Event::WeakPointStruck, 0, target); HitPause(out, 90);
    }
    if (a.ResolveMilli == 0 || a.Latches >= d.LatchesToStandby) Standby(f, target, out);
    return false;
}
bool RingLeft(CombatFight& f, CombatEventList& out) noexcept
{
    if (!OutsideRing(f.Definition, f.Fighters[0].Position)) { f.OutsideRingTicks = 0; return false; }
    if (++f.OutsideRingTicks < f.Definition.RingOutTicks) return false;
    f.OutsideRingTicks = 0;
    Emit(f, out, Event::RingOut, 0, 0);
    return true;
}
/** Scores a touch and parts the fighters. The coach waits as long as the player must. */
void ScoreTouch(CombatFight& f, bool player, bool coach, CombatEventList& out) noexcept
{
    if (player && coach) ++f.Metrics.DoubleTouches;
    else
    {
        const std::size_t who = player ? 0 : 1;
        ++f.Fighters[who].Touches; Emit(f, out, Event::Touch, who, 1 - who);
    }
    Idle(f.Fighters[0], CombatTouchPauseTicks + 1);
    Idle(f.Fighters[1], std::max(f.Definition.IdleTicks, CombatTouchPauseTicks + 1));
    f.Fighters[1].BalanceMilli = f.Definition.OpponentBalanceMilli; f.Fighters[1].WeakTicksLeft = 0;
    f.PushTicksLeft = 0;
    ClearPlayerPlans(f);
}
/** Both sides' strikes are found before either is answered, so nobody gains from being first. */
void Meet(CombatFight& f, CombatEventList& out) noexcept
{
    const auto count = f.Definition.OpponentCount;
    std::array<bool, CombatFighterLimit> given{}, taken{};
    for (std::size_t i = 1; i <= count; ++i) { given[i] = Contacts(f, 0, i); taken[i] = Contacts(f, i, 0); }
    const auto* strike = f.Fighters[0].Phase == Phase::Active ? &MoveOf(f, 0) : nullptr;
    bool player = false, coach = false;
    for (std::size_t i = 1; i <= count; ++i) if (taken[i]) coach = StrikePlayer(f, i, out) || coach;
    for (std::size_t i = 1; i <= count; ++i) if (given[i] && strike != nullptr) player = StrikeOpponent(f, i, *strike, out) || player;
    if (f.Definition.TouchBout) coach = RingLeft(f, out) || coach;
    if (player || coach) ScoreTouch(f, player, coach, out);
}
bool OpponentsFinished(const CombatFight& f) noexcept
{
    if (f.Fighters[0].Touches >= f.Definition.TouchesToWin) return true;
    std::size_t down = 0;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i) down += f.Fighters[i].Phase == Phase::Standby ? 1u : 0u;
    return down == f.Definition.OpponentCount || (f.Definition.LinkedBarrier && down > 0);
}
bool CrossedExit(const CombatFight& f) noexcept
{
    const auto& d = f.Definition;
    const auto from = f.Fighters[0].PreviousPosition, to = f.Fighters[0].Position;
    const auto inDoor = [&](CombatPoint p) { return p.YMm >= d.ExitMinYMm && p.YMm <= d.ExitMaxYMm; };
    return IsCombatExitOpen(f) && from.XMm < d.ExitXMm && to.XMm >= d.ExitXMm && inDoor(from) && inDoor(to);
}
void Finish(CombatFight& f, CombatOutcome outcome, Event kind, CombatEventList& out) noexcept
{
    f.Outcome = outcome; f.Motion = {}; Emit(f, out, kind, 0, 0);
}
void Hash(std::uint64_t& h, CombatPoint p) noexcept
{
    HashNumber(h, static_cast<std::uint64_t>(p.XMm)); HashNumber(h, static_cast<std::uint64_t>(p.YMm));
}
/** Every rule number of the encounter. A field added later must be hashed only when it differs from
 * its default, so that the encounters of today keep their digests. */
void HashDefinition(std::uint64_t& h, const EncounterDef& d) noexcept
{
    HashText(h, d.Id);
    for (const auto n : {d.OpponentResolveMilli, d.OpponentBalanceMilli, d.PlatePermille, d.TouchesToWin,
        d.LatchesToStandby, d.WeakTicks, d.WeakOffsetDeci, d.WeakWidthDeci, d.IdleTicks, d.WalkMmPerSecond,
        d.TurnDeciPerTick, d.RingHalfMm, d.RingOutTicks, d.ExitXMm, d.ExitMinYMm, d.ExitMaxYMm, d.BlindTicks,
        d.SweepsPerBlind, d.NarrowsMinXMm, d.HitPushMm}) HashNumber(h, static_cast<std::uint64_t>(n));
    for (const auto flag : {d.TouchBout, d.LinkedBarrier, d.FixedInPlace, d.HoldsGuard, d.HasExit, d.CoversNarrows})
        HashNumber(h, flag);
    HashNumber(h, d.MaxTicks); HashNumber(h, d.OpponentCount);
    Hash(h, d.PlayerStart); Hash(h, d.ArenaMin); Hash(h, d.ArenaMax);
    for (std::size_t i = 0; i < d.OpponentCount; ++i) Hash(h, d.Spawn[i]);
    HashNumber(h, d.BlockerCount);
    for (std::size_t i = 0; i < d.BlockerCount; ++i)
    {
        Hash(h, d.Blockers[i].Centre); HashNumber(h, static_cast<std::uint64_t>(d.Blockers[i].RadiusMm));
        HashNumber(h, static_cast<std::uint64_t>(d.Blockers[i].Shape));
    }
    HashNumber(h, d.MoveCount);
    for (std::size_t i = 0; i < d.MoveCount; ++i)
    {
        const auto& m = d.Moves[i];
        HashText(h, m.Id); HashNumber(h, static_cast<std::uint64_t>(m.Shape));
        for (const auto n : {m.TellTicks, m.ActiveTicks, m.RecoveryTicks, m.ReachMm, m.DamageMilli, m.StaminaMilli,
            m.SweepStartDeci, m.SweepEndDeci, m.HalfWidthDeci, m.LineHalfWidthMm, m.LungeMm, m.TellBells})
            HashNumber(h, static_cast<std::uint64_t>(n));
        for (const auto flag : {m.Guardable, m.BreaksGuard, m.Feint, m.OpensWeakPoint}) HashNumber(h, flag);
    }
}
} // namespace

namespace CombatInternal
{
const CombatMoveDef& MoveOf(const CombatFight& f, std::size_t who) noexcept
{
    const auto index = static_cast<std::size_t>(f.Fighters[who].MoveIndex);
    return who == 0 ? PlayerCombatMove(index) : f.Definition.Moves[index];
}
void HashNumber(std::uint64_t& h, std::uint64_t n) noexcept
{
    for (int b = 0; b < 8; ++b) { h ^= n & 255; h *= 1099511628211ull; n >>= 8; }
}
void HashText(std::uint64_t& h, std::string_view s) noexcept
{
    HashNumber(h, s.size());
    for (const char c : s) { h ^= static_cast<unsigned char>(c); h *= 1099511628211ull; }
}
void ResetCombat(CombatFight& f) noexcept
{
    const auto digest = f.InputDigest;
    const auto resets = f.Resets + 1;
    f = StartCombat(f.Definition, f.Envelope, f.Seed);
    f.InputDigest = digest; f.Resets = resets;
}
} // namespace CombatInternal

CombatFight StartCombat(const EncounterDef& definition, const CombatEnvelope& envelope, std::uint64_t seed) noexcept
{
    CombatFight f;
    f.Definition = definition; f.Envelope = envelope; f.Seed = seed;
    f.ValidDefinition = IsEncounterValid(definition);
    if (!f.ValidDefinition) return f;
    const auto& d = f.Definition;
    auto& e = f.Envelope;
    e.FrozenReserve = std::clamp(e.FrozenReserve, 4, 10);
    e.TellPermille = e.TellPermille >= 1500 ? 1500 : e.TellPermille >= 1250 ? 1250 : 1000;
    e.ParryTicks = e.ParryTicks >= LongestParryTicks ? LongestParryTicks : e.ParryTicks >= 12 ? 12 : 8;
    e.IncomingDamagePermille = std::clamp(e.IncomingDamagePermille, 250, 1000);
    f.StaminaMaxMilli += (e.FrozenReserve - 4) * 2500;
    f.Outcome = CombatOutcome::Running;
    auto& p = f.Fighters[0];
    p.Position = p.PreviousPosition = d.PlayerStart;
    p.FacingDeci = CombatFacing(d.PlayerStart, d.Spawn[0]);
    p.StaminaMilli = f.StaminaMaxMilli;
    for (std::size_t i = 1; i <= d.OpponentCount; ++i)
    {
        auto& a = f.Fighters[i];
        a.Position = a.PreviousPosition = d.Spawn[i - 1];
        a.FacingDeci = CombatFacing(a.Position, d.PlayerStart);
        a.ResolveMilli = d.OpponentResolveMilli; a.BalanceMilli = d.OpponentBalanceMilli;
        Idle(a, d.IdleTicks);
        a.Guarding = d.HoldsGuard;
    }
    auto& h = f.InputDigest;
    h = 14695981039346656037ull;
    HashNumber(h, 1); HashNumber(h, seed);
    for (const auto n : {e.FrozenReserve, e.TellPermille, e.ParryTicks, e.IncomingDamagePermille})
        HashNumber(h, static_cast<std::uint64_t>(n));
    HashDefinition(h, d);
    return f;
}
void StepCombat(CombatFight& f, const CombatInput& in, CombatEventList& out) noexcept
{
    out.Count = 0; out.Overflow = false; out.HitPauseMs = 0;
    if (!f.ValidDefinition || f.Outcome != CombatOutcome::Running) return;
    const auto& d = f.Definition;
    ++f.Tick;
    for (const auto n : {in.XMm, in.YMm, in.FacingDeci, in.DodgeDeci}) HashNumber(f.InputDigest, static_cast<std::uint64_t>(n));
    HashNumber(f.InputDigest, (in.Light ? 1u : 0u) | (in.Heavy ? 2u : 0u) | (in.Guard ? 4u : 0u) | (in.Dodge ? 8u : 0u));

    for (std::size_t i = 0; i <= d.OpponentCount; ++i) f.Fighters[i].PreviousPosition = f.Fighters[i].Position;
    auto& p = f.Fighters[0];
    p.Position = {std::clamp(in.XMm, -CombatArenaMm, CombatArenaMm), std::clamp(in.YMm, -CombatArenaMm, CombatArenaMm)};
    p.FacingDeci = CombatAngle(in.FacingDeci);
    if (f.BarrierDownTicks > 0) --f.BarrierDownTicks;
    if (f.BlindTicksLeft > 0 && --f.BlindTicksLeft == 0) f.PassBroken = false;

    for (std::size_t i = 0; i <= d.OpponentCount; ++i) Advance(f, i, out);
    PlayerActs(f, in, out);
    OpponentsAct(f, out);
    for (std::size_t i = 0; i <= d.OpponentCount; ++i) ShowSweep(f, i);
    Meet(f, out);
    PlayerMovement(f);

    if (p.ResolveMilli == 0 || f.Fighters[1].Touches >= d.TouchesToWin)
    {
        Emit(f, out, Event::PlayerDown, 0, 0);
        Finish(f, CombatOutcome::Lost, Event::Lost, out);
    }
    else if (OpponentsFinished(f)) Finish(f, CombatOutcome::Won, Event::Won, out);
    else if (CrossedExit(f)) Finish(f, CombatOutcome::Passed, Event::Passed, out);
    else if (f.Tick >= d.MaxTicks) { Emit(f, out, Event::Reset, 0, 0); ResetCombat(f); }
}
bool IsCombatExitOpen(const CombatFight& f) noexcept
{
    return f.Definition.HasExit && f.BlindTicksLeft > 0 && !f.PassBroken;
}
CombatResult ResultOf(const CombatFight& f) noexcept
{
    return {f.Outcome, f.Metrics, f.Envelope, f.Tick, f.Resets, f.InputDigest};
}
bool IsCombatValid(const CombatFight& f) noexcept
{
    const auto& d = f.Definition;
    const auto in = [](std::int64_t n, std::int64_t lo, std::int64_t hi) { return n >= lo && n <= hi; };
    if (!f.ValidDefinition || d.OpponentCount < 1 || d.OpponentCount >= CombatFighterLimit || f.Tick > d.MaxTicks || f.Outcome > CombatOutcome::Passed ||
        !in(static_cast<std::int64_t>(f.NextOpponent), 1, static_cast<std::int64_t>(d.OpponentCount)) ||
        f.Buffered > CombatPress::Dodge || !in(f.BufferTicks, 0, CombatBufferTicks) || !in(f.BufferedDodgeDeci, 0, 3599) ||
        !in(f.NextLight, 0, HeavyIndex - 1) || !in(f.ChainTicks, 0, CombatChainTicks) ||
        !in(f.IdleTicks, 0, CombatRegenDelayTicks) || !in(f.StaminaMaxMilli, CombatMeterMax, CombatMeterMax + 15000) ||
        !in(f.GuardDownTicks, 0, CombatGuardRearmTicks) || !in(f.GuardHeldTicks, 0, LongestParryTicks + 1) ||
        !in(f.BarrierDownTicks, 0, CombatBarrierDownTicks) || !in(f.OutsideRingTicks, 0, d.RingOutTicks - 1) ||
        !in(f.BlindTicksLeft, 0, d.BlindTicks) || !in(f.SweepsInCycle, 0, d.SweepsPerBlind - 1) ||
        !in(f.PushTicksLeft, 0, CombatPushTicks) || !in(f.PushDeci, 0, 3599) ||
        !in(f.Motion.WalkingPermille, 0, 1000)) return false;
    int busy = 0;
    for (std::size_t i = 0; i <= d.OpponentCount; ++i)
    {
        const auto& a = f.Fighters[i];
        for (const auto n : {a.Position.XMm, a.Position.YMm}) if (!in(n, -CombatArenaMm, CombatArenaMm)) return false;
        for (const auto n : {a.FacingDeci, a.SweepStartDeci, a.SweepEndDeci, a.SweepNowDeci, a.WeakArcDeci, a.DodgeDeci})
            if (!in(n, 0, 3599)) return false;
        if (a.Phase > Phase::Standby || a.PhaseLength < 1 || !in(a.PhaseTick, 0, a.PhaseLength - 1) ||
            !in(a.ResolveMilli, 0, CombatMeterMax) || !in(a.BalanceMilli, 0, CombatMeterMax) ||
            !in(a.StaminaMilli, 0, f.StaminaMaxMilli) || !in(a.Touches, 0, d.TouchesToWin) ||
            !in(a.Latches, 0, d.LatchesToStandby) || !in(a.WeakTicksLeft, 0, d.WeakTicks) ||
            !in(a.WeakWidthDeci, 0, 3600)) return false;
        const auto striking = a.Phase == Phase::Tell || a.Phase == Phase::Active;
        if (striking || a.Phase == Phase::Recovery)
        {
            if (!in(a.MoveIndex, 0, i == 0 ? HeavyIndex : static_cast<std::int64_t>(d.MoveCount) - 1) ||
                a.MoveId != MoveOf(f, i).Id) return false;
        }
        if (i == 0)
        {
            if (a.Guarding && a.Phase != Phase::Idle && a.Phase != Phase::Recovery) return false;
            continue;
        }
        if (a.Guarding && (!d.HoldsGuard || (a.Phase != Phase::Idle && a.Phase != Phase::Tell))) return false;
        if (a.Phase == Phase::Dodge || a.Position.XMm < d.ArenaMin.XMm || a.Position.XMm > d.ArenaMax.XMm ||
            a.Position.YMm < d.ArenaMin.YMm || a.Position.YMm > d.ArenaMax.YMm) return false;
        if (striking) ++busy;
    }
    const auto& m = f.Metrics;
    const auto ticks = static_cast<std::int64_t>(f.Tick) * static_cast<std::int64_t>(d.OpponentCount);
    for (const auto n : {m.HitsLanded, m.HitsTaken, m.Blocks, m.Parries, m.Dodges, m.DoubleTouches}) if (!in(n, 0, ticks)) return false;
    return busy <= 1 && in(m.DamageTakenMilli, 0, CombatMeterMax) &&
        in(m.DamageDealtMilli, 0, static_cast<std::int64_t>(d.OpponentResolveMilli) * static_cast<std::int64_t>(d.OpponentCount)) &&
        in(m.StaminaSpentMilli, 0, f.StaminaMaxMilli + static_cast<std::int64_t>(f.Tick) * CombatRegenMilli) &&
        in(m.Latches, 0, static_cast<std::int64_t>(d.LatchesToStandby) * static_cast<std::int64_t>(d.OpponentCount));
}
} // namespace PerfectWorld
