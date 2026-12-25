#include "CombatRules.h"

#include <algorithm>

namespace PerfectWorld
{
namespace
{
using Phase = CombatPhase;
using Event = CombatEventKind;
void Hash(std::uint64_t& h, std::uint64_t n) noexcept
{
    for (int b = 0; b < 8; ++b) { h ^= n & 255; h *= 1099511628211ull; n >>= 8; }
}
void HashText(std::uint64_t& h, std::string_view s) noexcept
{
    Hash(h, s.size()); for (const unsigned char c : s) { h ^= c; h *= 1099511628211ull; }
}
void Emit(CombatFight& f, CombatEventList& out, Event kind, std::size_t who,
    std::size_t target, std::int32_t amount = 0) noexcept
{
    if (out.Count == out.Items.size()) { out.Overflow = true; return; }
    out.Items[out.Count++] = {f.Tick, kind, who, target, f.Fighters[target].Position, f.Fighters[who].MoveId, amount};
}
const CombatMoveDef& MoveOf(const CombatFight& f, std::size_t who) noexcept
{
    const auto index = static_cast<std::size_t>(f.Fighters[who].MoveIndex);
    return who == 0 ? PlayerCombatMove(index) : f.Definition.Moves[index];
}
void PhaseTo(CombatantState& a, Phase phase, std::int32_t length) noexcept
{
    a.Phase = phase; a.PhaseTick = 0; a.PhaseLength = length; a.Guarding = false;
}
void Idle(CombatantState& a, std::int32_t length) noexcept
{
    PhaseTo(a, Phase::Idle, length); a.MoveIndex = -1; a.MoveId = {};
}
void StartMove(CombatFight& f, std::size_t who, std::int32_t index, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[who]; a.MoveIndex = index;
    const auto& m = MoveOf(f, who); a.MoveId = m.Id; a.HitMask = 0;
    if (who != 0) a.FacingDeci = CombatFacing(a.Position, f.Fighters[0].Position);
    a.SweepStartDeci = CombatAngle(a.FacingDeci + m.SweepStartDeci);
    a.SweepEndDeci = CombatAngle(a.FacingDeci + m.SweepEndDeci); a.SweepNowDeci = a.SweepStartDeci;
    PhaseTo(a, Phase::Tell, who == 0 ? m.TellTicks :
        static_cast<std::int32_t>((static_cast<std::int64_t>(m.TellTicks) * f.Envelope.TellPermille + 999) / 1000));
    a.PreviousMove = a.LastMove; a.LastMove = index; ++a.MovesStarted;
    Emit(f, out, Event::TellStarted, who, who);
}
void Advance(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[who];
    if (a.WeakTicksLeft > 0) --a.WeakTicksLeft;
    if (a.Phase == Phase::Standby || a.Phase == Phase::Idle) return;
    if (++a.PhaseTick < a.PhaseLength) return;
    if (a.Phase == Phase::Tell)
    {
        PhaseTo(a, Phase::Active, MoveOf(f, who).ActiveTicks); Emit(f, out, Event::ActiveStarted, who, who);
    }
    else if (a.Phase == Phase::Active)
    {
        const auto& m = MoveOf(f, who); PhaseTo(a, Phase::Recovery, m.RecoveryTicks);
        if (who != 0)
        {
            f.NextOpponent = who % f.Definition.OpponentCount + 1;
            if (m.OpensWeakPoint)
            {
                a.WeakTicksLeft = f.Definition.WeakTicks;
                a.WeakArcDeci = CombatAngle(a.FacingDeci + f.Definition.WeakOffsetDeci);
                a.WeakWidthDeci = f.Definition.WeakWidthDeci;
                Emit(f, out, Event::WeakPointOpened, who, who);
                if (++a.SweepsCompleted % static_cast<std::uint32_t>(f.Definition.SweepsPerBlind) == 0)
                { f.BlindTicksLeft = f.Definition.BlindTicks; f.PassBroken = false; }
            }
        }
    }
    else
    {
        if (a.Phase == Phase::Stagger) a.BalanceMilli = who == 0 ? 40000 : f.Definition.OpponentBalanceMilli;
        if (who == 0 && a.Phase == Phase::Recovery && a.MoveIndex >= 0 && a.MoveIndex < 3)
        { f.NextLight = (a.MoveIndex + 1) % 3; f.ChainTicks = 22; }
        Idle(a, who == 0 ? 1 : f.Definition.IdleTicks);
    }
}
void Spend(CombatFight& f, std::int32_t cost) noexcept
{
    auto& s = f.Fighters[0].StaminaMilli;
    const auto paid = std::min(s, cost); s -= paid; f.Metrics.StaminaSpentMilli += paid; f.IdleTicks = 0;
}
void Stagger(CombatFight& f, std::size_t who, CombatEventList& out, std::int32_t length = 0) noexcept
{
    auto& a = f.Fighters[who]; PhaseTo(a, Phase::Stagger, length != 0 ? length : who == 0 ? 45 : 60);
    a.BalanceMilli = 0; a.WeakTicksLeft = 0;
    if (who == 0) { f.LightBufferTicks = 0; f.NextLight = 0; f.ChainTicks = 0; }
    else f.NextOpponent = who % f.Definition.OpponentCount + 1;
    Emit(f, out, Event::Staggered, who, who);
}
void Standby(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[who]; PhaseTo(a, Phase::Standby, 1); a.WeakTicksLeft = 0;
    Emit(f, out, Event::Standby, who, who);
}
void PlayerInput(CombatFight& f, const CombatInput& in, CombatEventList& out) noexcept
{
    auto& p = f.Fighters[0];
    if (f.LightBufferTicks > 0) --f.LightBufferTicks;
    if (f.ChainTicks > 0 && --f.ChainTicks == 0) f.NextLight = 0;
    if (in.Guard && !f.GuardHeld) f.GuardPressedTick = f.Tick;
    f.GuardHeld = in.Guard;
    const bool ready = p.Phase != Phase::Idle || p.PhaseTick == p.PhaseLength - 1;
    if (!ready) ++p.PhaseTick; // a touch bout's neutral pause applies to both fighters
    const bool canDefend = (ready && p.Phase == Phase::Idle) || p.Phase == Phase::Recovery;
    if (in.Dodge && canDefend && p.StaminaMilli >= 20000)
    {
        Spend(f, 20000); PhaseTo(p, Phase::Dodge, 26); p.MoveIndex = -1; p.MoveId = "move.player.dodge";
        p.DodgeDeci = CombatAngle(in.DodgeDeci); f.LightBufferTicks = 0; f.NextLight = 0; f.ChainTicks = 0;
    }
    else
    {
        p.Guarding = in.Guard && canDefend;
        if (in.Light && !(p.MoveIndex == 3 && p.Phase != Phase::Idle)) f.LightBufferTicks = 22;
        if (ready && p.Phase == Phase::Idle && !p.Guarding)
        {
            const auto index = in.Heavy ? 3 : f.NextLight;
            const auto cost = PlayerCombatMove(static_cast<std::size_t>(index)).StaminaMilli;
            if ((in.Heavy || f.LightBufferTicks > 0) && p.StaminaMilli >= cost)
            {
                Spend(f, cost); StartMove(f, 0, index, out); f.LightBufferTicks = 0; f.ChainTicks = 0;
                if (index == 3) f.NextLight = 0;
            }
        }
    }
    if (p.Phase == Phase::Idle && !p.Guarding)
    {
        if (f.IdleTicks < 40) ++f.IdleTicks;
        else p.StaminaMilli = std::min(f.StaminaMaxMilli, p.StaminaMilli + 500);
    }
    else f.IdleTicks = 0;
}
std::uint64_t Mix(std::uint64_t x) noexcept
{
    x ^= x >> 30; x *= 0xbf58476d1ce4e5b9ull; x ^= x >> 27; x *= 0x94d049bb133111ebull; return x ^ (x >> 31);
}
void Opponents(CombatFight& f, CombatEventList& out) noexcept
{
    if (f.Definition.FixedInPlace && f.BlindTicksLeft > 0) return;
    bool busy = false;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
        busy = busy || f.Fighters[i].Phase == Phase::Tell || f.Fighters[i].Phase == Phase::Active;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
    {
        auto& a = f.Fighters[i]; if (a.Phase != Phase::Idle) continue;
        a.FacingDeci = CombatFacing(a.Position, f.Fighters[0].Position);
        if (!f.Definition.FixedInPlace && !CombatInArc(a.Position, f.Fighters[0].Position, 0, 3600, 1000))
        {
            const auto d = CombatDirection(a.FacingDeci);
            a.Position.XMm += static_cast<std::int32_t>(static_cast<std::int64_t>(d.XMm) * f.Definition.ApproachMmPerTick / 10000);
            a.Position.YMm += static_cast<std::int32_t>(static_cast<std::int64_t>(d.YMm) * f.Definition.ApproachMmPerTick / 10000);
            a.Position.XMm = std::clamp(a.Position.XMm, -CombatArenaMm, CombatArenaMm);
            a.Position.YMm = std::clamp(a.Position.YMm, -CombatArenaMm, CombatArenaMm);
        }
        if (a.PhaseTick < a.PhaseLength - 1) { ++a.PhaseTick; continue; }
        if (busy || (f.NextOpponent != i && f.Fighters[f.NextOpponent].Phase != Phase::Standby)) continue;
        const auto range = CombatInArc(a.Position, f.Fighters[0].Position, 0, 3600, 1500) ? 0ull : 1ull;
        auto key = f.Seed; HashText(key, f.Definition.Id);
        auto index = static_cast<std::int32_t>(Mix(key ^ Mix(a.MovesStarted + 1ull) ^ Mix(i) ^ range) % f.Definition.MoveCount);
        // Ridge chimes recur every other action. A one-move pylon necessarily repeats.
        if (f.Definition.Moves[0].OpensWeakPoint && f.Definition.MoveCount > 1 && a.MovesStarted % 2 == 0) index = 0;
        if (f.Definition.MoveCount > 1 && index == a.LastMove && index == a.PreviousMove)
            index = (index + 1) % static_cast<std::int32_t>(f.Definition.MoveCount);
        StartMove(f, i, index, out); busy = true;
    }
}
bool Contacts(const CombatFight& f, std::size_t who, std::size_t target) noexcept
{
    const auto& a = f.Fighters[who]; const auto& b = f.Fighters[target];
    if (a.Phase != Phase::Active || b.Phase == Phase::Standby || (a.HitMask & (1u << target)) != 0) return false;
    // The authored leeward lane is a blind arc for both linked ridge actors.
    if (who != 0 && f.Definition.HasExit && f.BlindTicksLeft > 0 &&
        b.Position.YMm >= f.Definition.ExitMinYMm && b.Position.YMm <= f.Definition.ExitMaxYMm) return false;
    const auto& m = MoveOf(f, who); if (m.Feint) return false;
    if (m.Shape == CombatShape::Burst) return CombatInArc(a.Position, b.Position, 0, 3600, m.ReachMm);
    if (m.Shape == CombatShape::Sweep)
    {
        if (who == 0) return CombatInArc(a.Position, b.Position, a.FacingDeci, 1000, m.ReachMm);
        const auto span = m.SweepEndDeci - m.SweepStartDeci;
        const auto start = m.SweepStartDeci + static_cast<std::int32_t>(static_cast<std::int64_t>(span) * a.PhaseTick / a.PhaseLength);
        const auto end = m.SweepStartDeci + static_cast<std::int32_t>(static_cast<std::int64_t>(span) * (a.PhaseTick + 1) / a.PhaseLength);
        return CombatInArc(a.Position, b.Position, a.FacingDeci + (start + end) / 2, end - start + m.HalfWidthDeci + m.HalfWidthDeci, m.ReachMm);
    }
    const auto d = CombatDirection(a.FacingDeci);
    const auto x = static_cast<std::int64_t>(b.Position.XMm) - a.Position.XMm;
    const auto y = static_cast<std::int64_t>(b.Position.YMm) - a.Position.YMm;
    const auto dot = x * d.XMm + y * d.YMm, cross = x * d.YMm - y * d.XMm;
    return dot >= 0 && dot <= static_cast<std::int64_t>(m.ReachMm) * 10000 &&
        (cross < 0 ? -cross : cross) <= static_cast<std::int64_t>(m.LineHalfWidthMm) * 10000;
}
bool EnemyContact(CombatFight& f, std::size_t who, CombatEventList& out) noexcept
{
    auto& p = f.Fighters[0]; auto& a = f.Fighters[who]; const auto& m = MoveOf(f, who);
    a.HitMask |= 1; f.PassBroken = true;
    if (p.Phase == Phase::Dodge && p.PhaseTick >= 3 && p.PhaseTick <= 16)
    { ++f.Metrics.Dodges; Emit(f, out, Event::Dodged, 0, who); return false; }
    auto damage = static_cast<std::int32_t>(static_cast<std::int64_t>(m.DamageMilli) * f.Envelope.IncomingDamagePermille / 1000);
    if (p.Guarding && m.Guardable && CombatInArc(p.Position, a.Position, p.FacingDeci, 1400, CombatArenaMm + CombatArenaMm))
    {
        if (f.Tick - f.GuardPressedTick <= static_cast<std::uint32_t>(f.Envelope.ParryTicks))
        {
            ++f.Metrics.Parries; Emit(f, out, Event::Parried, 0, who);
            a.BalanceMilli = std::max(0, a.BalanceMilli - 20000);
            if (f.Definition.LinkedBarrier) { f.Definition.LinkedBarrier = false; Emit(f, out, Event::BarrierDown, 0, who); }
            if (a.BalanceMilli == 0) Stagger(f, who, out);
            return false;
        }
        ++f.Metrics.Blocks; Emit(f, out, Event::Guarded, 0, who);
        Spend(f, damage - damage / 5); damage /= 5;
        if (p.StaminaMilli == 0 || m.BreaksGuard)
        { Emit(f, out, Event::GuardBroken, who, 0); Stagger(f, 0, out); }
        if (f.Definition.TouchBout) return false;
    }
    else if (f.Definition.TouchBout) return true;
    damage = std::min(p.ResolveMilli, damage); p.ResolveMilli -= damage;
    f.Metrics.DamageTakenMilli += damage; ++f.Metrics.HitsTaken; Emit(f, out, Event::Hit, who, 0, damage);
    return false;
}
bool AnswerPlayerStrike(CombatFight& f, std::size_t target, std::int32_t& damage, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[target]; const auto& p = f.Fighters[0];
    if (!a.Guarding || !CombatInArc(a.Position, p.Position, a.FacingDeci, 1400, CombatArenaMm + CombatArenaMm)) return true;
    // Current built-ins do not hold guard, but the same guard grammar applies to
    // any defending fighter. A heavy opens it before subsequent stagger bonuses.
    if (MoveOf(f, 0).BreaksGuard)
    { Emit(f, out, Event::GuardBroken, 0, target); Stagger(f, target, out, 45); return true; }
    a.StaminaMilli = std::max(0, a.StaminaMilli - (damage - damage / 5)); damage /= 5;
    Emit(f, out, Event::Guarded, target, 0);
    if (a.StaminaMilli == 0) { Emit(f, out, Event::GuardBroken, 0, target); Stagger(f, target, out, 45); }
    return false;
}
void PlayerContact(CombatFight& f, std::size_t target, std::int32_t damage, CombatEventList& out) noexcept
{
    auto& a = f.Fighters[target]; auto& p = f.Fighters[0]; p.HitMask |= static_cast<std::uint8_t>(1u << target);
    const bool staggered = a.Phase == Phase::Stagger;
    const bool clean = AnswerPlayerStrike(f, target, damage, out);
    ++f.Metrics.HitsLanded;
    if (clean && a.WeakTicksLeft > 0 && CombatInArc(a.Position, p.Position, a.WeakArcDeci, a.WeakWidthDeci, 1500))
    {
        ++a.Latches; ++f.Metrics.Latches; Emit(f, out, Event::WeakPointStruck, 0, target);
        if (a.Latches >= f.Definition.LatchesToStandby) { Standby(f, target, out); return; }
    }
    if (f.Definition.LinkedBarrier) damage /= 2;
    if (staggered) damage = static_cast<std::int32_t>(static_cast<std::int64_t>(damage) * 3 / 2);
    damage = std::min(a.ResolveMilli, damage); a.ResolveMilli -= damage; f.Metrics.DamageDealtMilli += damage;
    Emit(f, out, Event::Hit, 0, target, damage);
    if (a.ResolveMilli == 0) Standby(f, target, out);
}
void Finish(CombatFight& f, CombatOutcome outcome, CombatEventList& out) noexcept
{
    f.Outcome = outcome;
    Emit(f, out, outcome == CombatOutcome::Won ? Event::Won : outcome == CombatOutcome::Lost ? Event::Lost : Event::Passed, 0, 0);
}
}
CombatFight StartCombat(const EncounterDef& def, const CombatEnvelope& envelope, std::uint64_t seed) noexcept
{
    CombatFight f; f.Definition = def; f.Envelope = envelope; f.Seed = seed;
    f.ValidDefinition = IsEncounterValid(def); if (!f.ValidDefinition) return f;
    auto& e = f.Envelope; e.FrozenReserve = std::clamp(e.FrozenReserve, 4, 10);
    e.TellPermille = e.TellPermille >= 1500 ? 1500 : e.TellPermille >= 1250 ? 1250 : 1000;
    e.ParryTicks = e.ParryTicks >= 16 ? 16 : e.ParryTicks >= 12 ? 12 : 8;
    e.IncomingDamagePermille = std::clamp(e.IncomingDamagePermille, 250, 1000);
    f.StaminaMaxMilli += static_cast<std::int32_t>(static_cast<std::int64_t>(e.FrozenReserve - 4) * 2500);
    f.Fighters[0].StaminaMilli = f.StaminaMaxMilli; f.Outcome = CombatOutcome::Running;
    for (std::size_t i = 1; i <= def.OpponentCount; ++i)
    {
        auto& a = f.Fighters[i]; a.Position = def.Spawn[i - 1];
        a.FacingDeci = CombatFacing(a.Position, f.Fighters[0].Position);
        a.ResolveMilli = def.OpponentResolveMilli; a.BalanceMilli = def.OpponentBalanceMilli; Idle(a, def.IdleTicks);
    }
    auto& h = f.InputDigest; h = 14695981039346656037ull; Hash(h, 1); Hash(h, seed); HashText(h, def.Id);
    for (const auto n : {e.FrozenReserve, e.TellPermille, e.ParryTicks, e.IncomingDamagePermille,
        def.OpponentResolveMilli, def.OpponentBalanceMilli, def.TouchesToWin, def.LatchesToStandby,
        def.WeakTicks, def.WeakOffsetDeci, def.WeakWidthDeci, def.IdleTicks, def.ApproachMmPerTick,
        def.ExitXMm, def.ExitMinYMm, def.ExitMaxYMm, def.BlindTicks, def.SweepsPerBlind}) Hash(h, static_cast<std::uint64_t>(n));
    Hash(h, def.MoveCount); Hash(h, def.OpponentCount); Hash(h, def.MaxTicks);
    Hash(h, def.TouchBout); Hash(h, def.LinkedBarrier); Hash(h, def.FixedInPlace); Hash(h, def.HasExit);
    for (const auto p : def.Spawn) { Hash(h, static_cast<std::uint64_t>(p.XMm)); Hash(h, static_cast<std::uint64_t>(p.YMm)); }
    for (std::size_t i = 0; i < def.MoveCount; ++i)
    {
        const auto& m = def.Moves[i]; HashText(h, m.Id); Hash(h, static_cast<std::uint64_t>(m.Shape));
        for (const auto n : {m.TellTicks, m.ActiveTicks, m.RecoveryTicks, m.ReachMm, m.DamageMilli,
            m.StaminaMilli, m.SweepStartDeci, m.SweepEndDeci, m.HalfWidthDeci, m.LineHalfWidthMm, m.TellBells}) Hash(h, static_cast<std::uint64_t>(n));
        Hash(h, m.Guardable); Hash(h, m.BreaksGuard); Hash(h, m.Feint); Hash(h, m.OpensWeakPoint);
    }
    return f;
}
void StepCombat(CombatFight& f, const CombatInput& in, CombatEventList& out) noexcept
{
    out.Count = 0; out.Overflow = false;
    if (!f.ValidDefinition || f.Outcome != CombatOutcome::Running) return;
    ++f.Tick;
    for (const auto n : {in.XMm, in.YMm, in.FacingDeci, in.DodgeDeci}) Hash(f.InputDigest, static_cast<std::uint64_t>(n));
    Hash(f.InputDigest, in.Light); Hash(f.InputDigest, in.Heavy); Hash(f.InputDigest, in.Guard); Hash(f.InputDigest, in.Dodge);
    const auto previous = f.Fighters[0].Position;
    auto& p = f.Fighters[0]; p.Position = {std::clamp(in.XMm, -CombatArenaMm, CombatArenaMm), std::clamp(in.YMm, -CombatArenaMm, CombatArenaMm)};
    p.FacingDeci = CombatAngle(in.FacingDeci);
    if (f.BlindTicksLeft > 0) --f.BlindTicksLeft;
    for (std::size_t i = 0; i <= f.Definition.OpponentCount; ++i) Advance(f, i, out);
    PlayerInput(f, in, out); Opponents(f, out);
    if (p.MoveIndex >= 0 && p.Phase != Phase::Dodge)
    {
        const auto& m = PlayerCombatMove(static_cast<std::size_t>(p.MoveIndex));
        p.SweepStartDeci = CombatAngle(p.FacingDeci + m.SweepStartDeci);
        p.SweepEndDeci = CombatAngle(p.FacingDeci + m.SweepEndDeci);
        if (p.Phase == Phase::Tell) p.SweepNowDeci = p.SweepStartDeci;
        if (p.Phase == Phase::Recovery) p.SweepNowDeci = p.SweepEndDeci;
    }
    std::array<bool, CombatFighterLimit> playerHits{}, enemyHits{};
    const auto playerDamage = p.Phase == Phase::Active ? MoveOf(f, 0).DamageMilli : 0;
    for (std::size_t i = 0; i <= f.Definition.OpponentCount; ++i)
    {
        auto& a = f.Fighters[i];
        if (a.Phase == Phase::Active)
        {
            const auto& m = MoveOf(f, i);
            a.SweepNowDeci = CombatAngle(a.FacingDeci + m.SweepStartDeci + static_cast<std::int32_t>(
                static_cast<std::int64_t>(m.SweepEndDeci - m.SweepStartDeci) * (a.PhaseTick + 1) / a.PhaseLength));
        }
        if (i != 0) { playerHits[i] = Contacts(f, 0, i); enemyHits[i] = Contacts(f, i, 0); }
    }
    bool coachTouch = false;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
        if (enemyHits[i]) coachTouch = EnemyContact(f, i, out) || coachTouch;
    if (f.Definition.TouchBout && playerHits[1])
    {
        p.HitMask |= 2; auto damage = playerDamage;
        playerHits[1] = AnswerPlayerStrike(f, 1, damage, out);
    }
    if (f.Definition.TouchBout && (coachTouch || playerHits[1]))
    {
        if (coachTouch && playerHits[1]) ++f.Metrics.DoubleTouches;
        else { const std::size_t who = coachTouch ? 1 : 0; ++f.Fighters[who].Touches; Emit(f, out, Event::Touch, who, 1 - who); }
        for (std::size_t i = 0; i < 2; ++i)
        {
            Idle(f.Fighters[i], i == 0 ? 40 : f.Definition.IdleTicks);
            f.Fighters[i].HitMask = 0; f.Fighters[i].WeakTicksLeft = 0;
            f.Fighters[i].BalanceMilli = i == 0 ? 40000 : f.Definition.OpponentBalanceMilli;
        }
        f.LightBufferTicks = 0; f.NextLight = 0; f.ChainTicks = 0;
    }
    else if (!f.Definition.TouchBout)
        for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i) if (playerHits[i]) PlayerContact(f, i, playerDamage, out);
    bool allStandby = true;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i) allStandby = allStandby && f.Fighters[i].Phase == Phase::Standby;
    const auto& d = f.Definition;
    if (p.ResolveMilli == 0 || f.Fighters[1].Touches >= d.TouchesToWin)
    { Emit(f, out, Event::PlayerDown, 0, 0); Finish(f, CombatOutcome::Lost, out); }
    else if (allStandby || p.Touches >= d.TouchesToWin) Finish(f, CombatOutcome::Won, out);
    else if (d.HasExit && f.BlindTicksLeft > 0 && !f.PassBroken && previous.XMm < d.ExitXMm && p.Position.XMm >= d.ExitXMm &&
        previous.YMm >= d.ExitMinYMm && previous.YMm <= d.ExitMaxYMm && p.Position.YMm >= d.ExitMinYMm && p.Position.YMm <= d.ExitMaxYMm)
        Finish(f, CombatOutcome::Passed, out);
    else if (f.Tick >= d.MaxTicks) Finish(f, CombatOutcome::Lost, out);
}
CombatResult ResultOf(const CombatFight& f) noexcept { return {f.Outcome, f.Metrics, f.Envelope, f.Tick, f.InputDigest}; }
bool IsCombatValid(const CombatFight& f) noexcept
{
    if (!f.ValidDefinition || f.Definition.OpponentCount < 1 || f.Definition.OpponentCount > 2 || f.Tick > f.Definition.MaxTicks ||
        f.Outcome > CombatOutcome::Passed || f.NextOpponent < 1 || f.NextOpponent > f.Definition.OpponentCount ||
        f.LightBufferTicks < 0 || f.LightBufferTicks > 22 || f.NextLight < 0 || f.NextLight > 2 ||
        f.BlindTicksLeft < 0 || f.BlindTicksLeft > f.Definition.BlindTicks || f.ChainTicks < 0 || f.ChainTicks > 22 ||
        f.IdleTicks < 0 || f.IdleTicks > 40 || f.StaminaMaxMilli < 100000 || f.StaminaMaxMilli > 115000) return false;
    int busy = 0;
    for (std::size_t i = 0; i <= f.Definition.OpponentCount; ++i)
    {
        const auto& a = f.Fighters[i];
        if (a.Position.XMm < -CombatArenaMm || a.Position.XMm > CombatArenaMm || a.Position.YMm < -CombatArenaMm || a.Position.YMm > CombatArenaMm ||
            a.FacingDeci < 0 || a.FacingDeci >= 3600 || a.Phase > Phase::Standby || a.PhaseLength < 1 || a.PhaseTick < 0 || a.PhaseTick >= a.PhaseLength ||
            a.ResolveMilli < 0 || a.ResolveMilli > CombatMeterMax || a.BalanceMilli < 0 || a.BalanceMilli > CombatMeterMax ||
            a.StaminaMilli < 0 || a.StaminaMilli > f.StaminaMaxMilli || a.Touches < 0 || a.Touches > f.Definition.TouchesToWin ||
            a.Latches < 0 || a.Latches > f.Definition.LatchesToStandby || a.WeakTicksLeft < 0 || a.WeakTicksLeft > f.Definition.WeakTicks ||
            a.SweepStartDeci < 0 || a.SweepStartDeci >= 3600 || a.SweepEndDeci < 0 || a.SweepEndDeci >= 3600 ||
            a.SweepNowDeci < 0 || a.SweepNowDeci >= 3600 || a.WeakArcDeci < 0 || a.WeakArcDeci >= 3600 ||
            a.WeakWidthDeci < 0 || a.WeakWidthDeci > 3600 || a.DodgeDeci < 0 || a.DodgeDeci >= 3600 ||
            (a.Guarding && a.Phase != Phase::Idle && a.Phase != Phase::Recovery)) return false;
        if (a.Phase == Phase::Tell || a.Phase == Phase::Active || a.Phase == Phase::Recovery)
            if (a.MoveIndex < 0 || a.MoveIndex >= static_cast<std::int32_t>(i == 0 ? 4 : f.Definition.MoveCount) || a.MoveId != MoveOf(f, i).Id) return false;
        if (i != 0 && (a.Phase == Phase::Tell || a.Phase == Phase::Active)) ++busy;
    }
    return busy <= 1 && f.Metrics.DamageDealtMilli >= 0 && f.Metrics.DamageDealtMilli <= 200000 &&
        f.Metrics.DamageTakenMilli >= 0 && f.Metrics.DamageTakenMilli <= CombatMeterMax && f.Metrics.StaminaSpentMilli >= 0 &&
        f.Metrics.StaminaSpentMilli <= static_cast<std::int64_t>(f.Tick) * CombatMeterMax &&
        f.Metrics.HitsLanded >= 0 && f.Metrics.HitsLanded <= static_cast<std::int64_t>(f.Tick) * 2 &&
        f.Metrics.HitsTaken >= 0 && f.Metrics.HitsTaken <= static_cast<std::int64_t>(f.Tick) * 2 &&
        f.Metrics.Blocks >= 0 && f.Metrics.Blocks <= static_cast<std::int64_t>(f.Tick) * 2 &&
        f.Metrics.Parries >= 0 && f.Metrics.Parries <= static_cast<std::int64_t>(f.Tick) * 2 &&
        f.Metrics.Dodges >= 0 && f.Metrics.Dodges <= static_cast<std::int64_t>(f.Tick) * 2 &&
        f.Metrics.Latches >= 0 && f.Metrics.Latches <= f.Definition.LatchesToStandby * static_cast<std::int64_t>(f.Definition.OpponentCount) &&
        f.Metrics.DoubleTouches >= 0 && static_cast<std::uint32_t>(f.Metrics.DoubleTouches) <= f.Tick;
}
} // namespace PerfectWorld
