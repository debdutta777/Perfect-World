#include "CombatInternal.h"

#include <algorithm>

// Where bodies go, and which strikes meet them. Every test is swept over the tick: the target's
// path is taken relative to the attacker, so a fast body cannot step through a baton.
namespace PerfectWorld
{
namespace
{
using Wide = std::int64_t;

CombatPoint Sub(CombatPoint a, CombatPoint b) noexcept { return {a.XMm - b.XMm, a.YMm - b.YMm}; }
Wide Dot(CombatPoint a, CombatPoint b) noexcept { return Wide(a.XMm) * b.XMm + Wide(a.YMm) * b.YMm; }
Wide Cross(CombatPoint a, CombatPoint b) noexcept { return Wide(a.XMm) * b.YMm - Wide(a.YMm) * b.XMm; }

/** Nearest point to p on the segment a-b. */
CombatPoint Closest(CombatPoint a, CombatPoint b, CombatPoint p) noexcept
{
    const auto ab = Sub(b, a);
    const auto length = Dot(ab, ab);
    if (length == 0) return a;
    const auto t = std::clamp(Dot(Sub(p, a), ab), Wide(0), length);
    return {a.XMm + static_cast<std::int32_t>(Wide(ab.XMm) * t / length),
        a.YMm + static_cast<std::int32_t>(Wide(ab.YMm) * t / length)};
}
bool CirclePath(CombatPoint a, CombatPoint b, CombatPoint centre, std::int32_t radius) noexcept
{
    const auto d = Sub(Closest(a, b, centre), centre);
    return Dot(d, d) <= Wide(radius) * radius;
}
bool SegmentsCross(CombatPoint a, CombatPoint b, CombatPoint c, CombatPoint d) noexcept
{
    const auto ab = Sub(b, a), cd = Sub(d, c);
    const auto x = Cross(ab, Sub(c, a)), y = Cross(ab, Sub(d, a));
    const auto z = Cross(cd, Sub(a, c)), w = Cross(cd, Sub(b, c));
    const auto overlap = [](std::int32_t p, std::int32_t q, std::int32_t r, std::int32_t s)
    { return std::max(std::min(p, q), std::min(r, s)) <= std::min(std::max(p, q), std::max(r, s)); };
    return ((x <= 0 && y >= 0) || (x >= 0 && y <= 0)) && ((z <= 0 && w >= 0) || (z >= 0 && w <= 0)) &&
        overlap(a.XMm, b.XMm, c.XMm, d.XMm) && overlap(a.YMm, b.YMm, c.YMm, d.YMm);
}
/** The two segments come within radius of each other. */
bool CapsulePath(CombatPoint a, CombatPoint b, CombatPoint c, CombatPoint d, std::int32_t radius) noexcept
{
    return SegmentsCross(a, b, c, d) || CirclePath(a, b, c, radius) || CirclePath(a, b, d, radius) ||
        CirclePath(c, d, a, radius) || CirclePath(c, d, b, radius);
}
bool BoxPath(CombatPoint a, CombatPoint b, CombatPoint lo, CombatPoint hi, std::int32_t radius) noexcept
{
    const auto inside = [=](CombatPoint p)
    { return p.XMm >= lo.XMm && p.XMm <= hi.XMm && p.YMm >= lo.YMm && p.YMm <= hi.YMm; };
    const CombatPoint c{hi.XMm, lo.YMm}, d{lo.XMm, hi.YMm};
    return inside(a) || inside(b) || CapsulePath(a, b, lo, c, radius) || CapsulePath(a, b, c, hi, radius) ||
        CapsulePath(a, b, hi, d, radius) || CapsulePath(a, b, d, lo, radius);
}
/** A body circle travelling a-b meets a sector whose tip is the origin. */
bool SectorPath(CombatPoint a, CombatPoint b, std::int32_t facing, std::int32_t width, std::int32_t reach) noexcept
{
    if (width >= 3600) return CirclePath(a, b, {}, reach + CombatBodyMm);
    if (width > 1800)
        return SectorPath(a, b, facing - width / 4, width / 2, reach) ||
            SectorPath(a, b, facing + (width + 3) / 4, (width + 1) / 2, reach);
    // If the nearest point of the path is outside the angle, any part inside must cross an edge.
    if (CombatInArc({}, Closest(a, b, {}), facing, width, reach + CombatBodyMm)) return true;
    const auto right = CombatInternal::Offset({}, facing - width / 2, reach);
    const auto left = CombatInternal::Offset({}, facing + (width + 1) / 2, reach);
    return CapsulePath(a, b, {}, right, CombatBodyMm) || CapsulePath(a, b, {}, left, CombatBodyMm);
}
std::int32_t SignedAngle(std::int32_t angle) noexcept { return CombatAngle(angle + 1800) - 1800; }
/** Displacement for step `tick` of `ticks`; the steps add up to exactly the whole. */
CombatPoint Share(std::int32_t angle, std::int32_t mm, std::int32_t tick, std::int32_t ticks) noexcept
{
    return Sub(CombatInternal::Offset({}, angle, mm * (tick + 1) / ticks),
        CombatInternal::Offset({}, angle, mm * tick / ticks));
}
} // namespace

namespace CombatInternal
{
CombatPoint Offset(CombatPoint p, std::int32_t angle, std::int32_t mm) noexcept
{
    const auto d = CombatDirection(angle);
    return {p.XMm + static_cast<std::int32_t>(Wide(d.XMm) * mm / 10000),
        p.YMm + static_cast<std::int32_t>(Wide(d.YMm) * mm / 10000)};
}
bool Within(CombatPoint a, CombatPoint b, std::int32_t mm) noexcept
{
    const auto d = Sub(a, b);
    return Dot(d, d) <= Wide(mm) * mm;
}
bool OutsideRing(const EncounterDef& d, CombatPoint p) noexcept
{
    return d.TouchBout && (p.XMm < -d.RingHalfMm || p.XMm > d.RingHalfMm || p.YMm < -d.RingHalfMm || p.YMm > d.RingHalfMm);
}
bool PathClear(const EncounterDef& d, CombatPoint from, CombatPoint to) noexcept
{
    if (to.XMm < d.ArenaMin.XMm || to.XMm > d.ArenaMax.XMm || to.YMm < d.ArenaMin.YMm || to.YMm > d.ArenaMax.YMm ||
        OutsideRing(d, to)) return false;
    for (std::size_t i = 0; i < d.BlockerCount; ++i)
    {
        const auto& b = d.Blockers[i];
        const auto met = b.Shape == CombatBlockerShape::Round
            ? CirclePath(from, to, b.Centre, b.RadiusMm + CombatBodyMm)
            : BoxPath(from, to, {b.Centre.XMm - b.RadiusMm, b.Centre.YMm - b.RadiusMm},
                {b.Centre.XMm + b.RadiusMm, b.Centre.YMm + b.RadiusMm}, CombatBodyMm);
        if (met) return false;
    }
    return true;
}
void MoveOpponent(CombatFight& f, std::size_t who) noexcept
{
    auto& a = f.Fighters[who];
    const auto& d = f.Definition;
    const auto goal = f.Fighters[0].Position;
    const bool free = a.Phase == CombatPhase::Idle ||
        (a.Phase == CombatPhase::Tell && a.PhaseLength - a.PhaseTick > CombatAimLockTicks);
    // Bodies never overlap: a step that ends inside another body must at least lead away from it.
    const auto open = [&](CombatPoint next) noexcept
    {
        if (!PathClear(d, a.Position, next)) return false;
        for (std::size_t i = 0; i <= d.OpponentCount; ++i)
        {
            const auto other = f.Fighters[i].Position;
            const auto now = Sub(a.Position, other), then = Sub(next, other);
            if (i != who && Within(next, other, 2 * CombatBodyMm) && Dot(then, then) <= Dot(now, now)) return false;
        }
        return true;
    };
    if (free)
    {
        const auto delta = SignedAngle(CombatFacing(a.Position, goal) - a.FacingDeci);
        a.FacingDeci = CombatAngle(a.FacingDeci + std::clamp(delta, -d.TurnDeciPerTick, d.TurnDeciPerTick));
    }
    if (d.FixedInPlace) return;
    if (a.Phase == CombatPhase::Active)
    {
        // A lunge keeps its locked direction and stops short of whatever is in the way.
        const auto step = Share(a.FacingDeci, MoveOf(f, who).LungeMm, a.PhaseTick, a.PhaseLength);
        for (const auto part : {4, 3, 2, 1})
        {
            const CombatPoint next{a.Position.XMm + step.XMm * part / 4, a.Position.YMm + step.YMm * part / 4};
            if (open(next)) { a.Position = next; return; }
        }
        return;
    }
    // The one whose turn it is presses in; a partner waits a pace further out.
    const auto stop = f.NextOpponent == who || a.Phase == CombatPhase::Tell ? 900 : 1800;
    if (!free || Within(a.Position, goal, stop)) return;
    const auto heading = CombatFacing(a.Position, goal);
    const auto pace = d.WalkMmPerSecond * static_cast<std::int32_t>(CombatTickMs) / 1000;
    if (const auto next = Offset(a.Position, heading, pace); open(next)) { a.Position = next; return; }
    // Go round a blocker, keeping to one side until that side closes.
    for (int side = 0; side < 2; ++side, a.AvoidSign = -a.AvoidSign)
        for (const auto turn : {300, 600, 900, 1200})
            if (const auto next = Offset(a.Position, heading + turn * a.AvoidSign, pace); open(next))
            { a.Position = next; return; }
}
void PlayerMovement(CombatFight& f) noexcept
{
    const auto& p = f.Fighters[0];
    auto& motion = f.Motion;
    motion = {};
    if (f.PushTicksLeft > 0)
    {
        motion.PushMm = Share(f.PushDeci, f.Definition.HitPushMm, CombatPushTicks - f.PushTicksLeft, CombatPushTicks);
        --f.PushTicksLeft;
        motion.WalkingPermille = 0;
        return; // a body being thrown neither walks nor lunges
    }
    switch (p.Phase)
    {
    case CombatPhase::Tell: motion.WalkingPermille = 250; break;
    case CombatPhase::Active: motion.WalkingPermille = 200; break;
    case CombatPhase::Recovery: motion.WalkingPermille = 650; break;
    case CombatPhase::Dodge:
    case CombatPhase::Stagger: motion.WalkingPermille = 0; break;
    default: break;
    }
    if (p.Guarding) motion.WalkingPermille = 350;
    if (p.Phase == CombatPhase::Dodge && p.PhaseTick >= 1 && p.PhaseTick <= 18)
        motion.PushMm = Share(p.DodgeDeci, CombatDodgeMm, p.PhaseTick - 1, 18);
    if (p.Phase == CombatPhase::Active)
        motion.PushMm = Share(p.FacingDeci, MoveOf(f, 0).LungeMm, p.PhaseTick, p.PhaseLength);
}
bool Contacts(const CombatFight& f, std::size_t who, std::size_t target) noexcept
{
    const auto& a = f.Fighters[who];
    const auto& b = f.Fighters[target];
    if (a.Phase != CombatPhase::Active || b.Phase == CombatPhase::Standby || (a.HitMask & (1u << target)) != 0) return false;
    const auto& m = MoveOf(f, who);
    if (m.Feint) return false;
    const auto& d = f.Definition;
    if (who != 0 && m.OpensWeakPoint && d.HasExit && f.BlindTicksLeft > 0)
    {
        // The leeward strip shelters from the chime only; a thrust or a shove still lands there.
        const auto inStrip = [&](CombatPoint p) { return p.YMm >= d.ExitMinYMm && p.YMm <= d.ExitMaxYMm; };
        if (inStrip(b.Position) && inStrip(b.PreviousPosition)) return false;
    }
    const auto from = Sub(b.PreviousPosition, a.PreviousPosition), to = Sub(b.Position, a.Position);
    if (m.Shape == CombatShape::Burst) return CirclePath(from, to, {}, m.ReachMm + CombatBodyMm);
    if (m.Shape == CombatShape::Thrust)
    {
        const auto axis = CombatDirection(a.FacingDeci);
        const auto local = [=](CombatPoint p) { return CombatPoint{static_cast<std::int32_t>(Dot(p, axis) / 10000),
            static_cast<std::int32_t>(Cross(axis, p) / 10000)}; };
        return BoxPath(local(from), local(to), {0, -m.LineHalfWidthMm}, {m.ReachMm, m.LineHalfWidthMm}, CombatBodyMm);
    }
    const auto span = m.SweepEndDeci - m.SweepStartDeci;
    if (who == 0) return SectorPath(from, to, a.FacingDeci, span, m.ReachMm);
    auto reach = m.ReachMm;
    if (d.CoversNarrows && m.OpensWeakPoint && (b.Position.XMm >= d.NarrowsMinXMm || b.PreviousPosition.XMm >= d.NarrowsMinXMm))
    {
        // The gust carries the whole width of the narrows, arriving with the baton. Slipping
        // behind the sentinel is no shelter: the last tick reaches everyone still untouched.
        reach = CombatArenaMm;
        if (a.PhaseTick == a.PhaseLength - 1) return true;
    }
    const auto start = m.SweepStartDeci + span * a.PhaseTick / a.PhaseLength;
    const auto end = m.SweepStartDeci + span * (a.PhaseTick + 1) / a.PhaseLength;
    return SectorPath(from, to, a.FacingDeci + (start + end) / 2, end - start + 2 * m.HalfWidthDeci, reach);
}
} // namespace CombatInternal

void QueueCombatFrame(CombatSampler& s, std::uint32_t elapsedMs, const CombatControls& in) noexcept
{
    if (s.Held.AttackHeld && !in.AttackHeld)
    {
        if (!s.HeavySent) s.PendingLight = true;
        s.HoldTicks = 0;
        s.HeavySent = false;
    }
    if (in.Dodge && !s.Held.Dodge) { s.PendingDodge = true; s.DodgeDeci = in.DodgeDeci; }
    if (in.Guard && !s.Held.Guard) s.PendingGuard = true; // a tap between two ticks still raises it for one
    s.Held = in;
    const auto paused = std::min(s.PauseMsLeft, elapsedMs);
    s.PauseMsLeft -= paused;
    s.AccumulatorMs = std::min(5 * CombatTickMs, s.AccumulatorMs + std::min(5 * CombatTickMs, elapsedMs - paused));
}
bool TakeCombatTick(CombatSampler& s, CombatInput& in) noexcept
{
    if (s.PauseMsLeft > 0 || s.AccumulatorMs < CombatTickMs) return false;
    s.AccumulatorMs -= CombatTickMs;
    in.Light = s.PendingLight;
    in.Heavy = s.Held.AttackHeld && !s.HeavySent && ++s.HoldTicks >= CombatHeavyHoldTicks;
    if (in.Heavy) s.HeavySent = true;
    in.Dodge = s.PendingDodge;
    in.DodgeDeci = s.DodgeDeci;
    in.Guard = s.Held.Guard || s.PendingGuard;
    s.PendingLight = s.PendingDodge = s.PendingGuard = false;
    return true;
}
void PauseCombat(CombatSampler& s, std::uint32_t pauseMs) noexcept { s.PauseMsLeft = std::max(s.PauseMsLeft, pauseMs); }
} // namespace PerfectWorld
