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
bool SectorPath(CombatPoint a, CombatPoint b, std::int32_t facing, std::int32_t width, std::int32_t reach, std::int32_t body) noexcept
{
    if (width >= 3600) return CirclePath(a, b, {}, reach + body);
    if (width > 1800)
        return SectorPath(a, b, facing - width / 4, width / 2, reach, body) ||
            SectorPath(a, b, facing + (width + 3) / 4, (width + 1) / 2, reach, body);
    // If the nearest point of the path is outside the angle, any part inside must cross an edge.
    if (CombatInArc({}, Closest(a, b, {}), facing, width, reach + body)) return true;
    const auto right = CombatInternal::Offset({}, facing - width / 2, reach);
    const auto left = CombatInternal::Offset({}, facing + (width + 1) / 2, reach);
    return CapsulePath(a, b, {}, right, body) || CapsulePath(a, b, {}, left, body);
}
std::int32_t SignedAngle(std::int32_t angle) noexcept { return CombatAngle(angle + 1800) - 1800; }
/** Displacement for step `tick` of `ticks`; the steps add up to exactly the whole. */
CombatPoint Share(std::int32_t angle, std::int32_t mm, std::int32_t tick, std::int32_t ticks) noexcept
{
    return Sub(CombatInternal::Offset({}, angle, mm * (tick + 1) / ticks),
        CombatInternal::Offset({}, angle, mm * tick / ticks));
}
/** A charge down a lane: so many ticks at full speed, then so many slowing down to a stop. */
struct Run { std::int32_t Cruise = 0, Brake = 0; };
Run RunOf(const CombatMoveDef& m, std::int32_t lane, bool brakes) noexcept
{
    const auto speed = m.ChargeMmPerTick;
    if (!brakes || m.BrakeTicks == 0) return {(lane + speed - 1) / speed, 0};
    const auto brake = std::clamp(2 * lane / speed, 1, m.BrakeTicks);
    return {std::max(0, (lane - speed * brake / 2) / speed), brake};
}
std::int32_t RanAfter(const Run& run, const CombatMoveDef& m, std::int32_t lane, std::int32_t ticks) noexcept
{
    const auto slow = std::clamp(ticks - run.Cruise, 0, run.Brake);
    auto mm = m.ChargeMmPerTick * std::min(ticks, run.Cruise);
    if (slow > 0) mm += m.ChargeMmPerTick * slow - m.ChargeMmPerTick * slow * slow / (2 * run.Brake);
    return std::min(mm, lane);
}
/** Where a body ends up that is pushed to `to`: inside the walls, sliding along them. */
CombatPoint Inside(const EncounterDef& d, CombatPoint to, std::int32_t body) noexcept
{
    const auto inset = body - CombatBodyMm;
    return {std::clamp(to.XMm, d.ArenaMin.XMm + inset, d.ArenaMax.XMm - inset), std::clamp(to.YMm, d.ArenaMin.YMm + inset, d.ArenaMax.YMm - inset)};
}
bool RunsIntoWall(const CombatFight& f, std::size_t who) noexcept
{
    return f.Fighters[who].LaneEndsAtWall && f.Definition.Opponents[who - 1].BurstsAtWall;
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
bool PathClear(const EncounterDef& d, CombatPoint from, CombatPoint to, std::int32_t bodyMm) noexcept
{
    const auto inset = bodyMm - CombatBodyMm;
    if (to.XMm < d.ArenaMin.XMm + inset || to.XMm > d.ArenaMax.XMm - inset ||
        to.YMm < d.ArenaMin.YMm + inset || to.YMm > d.ArenaMax.YMm - inset ||
        OutsideRing(d, to)) return false;
    for (std::size_t i = 0; i < d.BlockerCount; ++i)
    {
        const auto& b = d.Blockers[i];
        const auto met = b.Shape == CombatBlockerShape::Round
            ? CirclePath(from, to, b.Centre, b.RadiusMm + bodyMm)
            : BoxPath(from, to, {b.Centre.XMm - b.RadiusMm, b.Centre.YMm - b.RadiusMm},
                {b.Centre.XMm + b.RadiusMm, b.Centre.YMm + b.RadiusMm}, bodyMm);
        if (met) return false;
    }
    return true;
}
CombatOpponentDef OpponentOf(const EncounterDef& d, std::size_t who) noexcept
{
    auto o = d.Opponents[who - 1];
    if (o.ResolveMilli == 0) o.ResolveMilli = d.OpponentResolveMilli;
    if (o.BalanceMilli == 0) o.BalanceMilli = d.OpponentBalanceMilli;
    if (o.PlatePermille == 0) o.PlatePermille = d.PlatePermille;
    if (o.WalkMmPerSecond < 0) o.WalkMmPerSecond = d.WalkMmPerSecond;
    if (o.TurnDeciPerTick == 0) o.TurnDeciPerTick = d.TurnDeciPerTick;
    if (o.Latches == 0) o.Latches = d.LatchesToStandby;
    if (o.WeakTicks == 0) o.WeakTicks = d.WeakTicks;
    if (o.WeakWidthDeci == 0) { o.WeakWidthDeci = d.WeakWidthDeci; o.WeakOffsetDeci = d.WeakOffsetDeci; }
    return o;
}
std::int32_t StartLane(CombatFight& f, std::size_t who) noexcept
{
    auto& a = f.Fighters[who];
    const auto& m = MoveOf(f, who);
    const auto body = CombatBodyOf(f, who);
    a.LaneFrom = a.Position;
    // It may slide along a wall for as long as somebody standing flat against it would still be in
    // its way: otherwise the wall would be the place where no charge ever lands.
    const auto clear = [&](std::int32_t mm)
    {
        const auto to = Offset(a.Position, a.FacingDeci, mm), in = Inside(f.Definition, to, body);
        const auto off = Sub(to, in);
        const auto most = std::max(0, body - CombatBodyMm) + 40;
        return off.XMm <= most && off.XMm >= -most && off.YMm <= most && off.YMm >= -most && PathClear(f.Definition, a.Position, in, body);
    };
    std::int32_t lo = 0, hi = m.ChargeMm;
    a.LaneEndsAtWall = !clear(hi);
    if (a.LaneEndsAtWall) while (hi - lo > 1) { const auto mid = (lo + hi) / 2; (clear(mid) ? lo : hi) = mid; }
    a.LaneMm = a.LaneEndsAtWall ? lo : hi;
    const auto run = RunOf(m, a.LaneMm, !RunsIntoWall(f, who));
    return std::max(1, run.Cruise + run.Brake);
}
bool FellowInLane(const CombatFight& f, std::size_t who, std::int32_t range) noexcept
{
    const auto& a = f.Fighters[who];
    const auto end = Offset(a.Position, CombatFacing(a.Position, f.Fighters[0].Position), range);
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
        if (i != who && CombatBodyOf(f, i) != 0 &&
            CirclePath(a.Position, end, f.Fighters[i].Position, CombatBodyOf(f, who) + CombatBodyOf(f, i))) return true;
    return false;
}
LaneStop MoveOpponent(CombatFight& f, std::size_t who) noexcept
{
    auto& a = f.Fighters[who];
    const auto& d = f.Definition;
    const auto o = OpponentOf(d, who);
    if (a.Dazed) return LaneStop::None;
    const auto goal = f.Fighters[0].Position;
    const auto* move = a.MoveIndex >= 0 ? &MoveOf(f, who) : nullptr;
    const bool telling = a.Phase == CombatPhase::Tell;
    const bool free = a.Phase == CombatPhase::Idle || (telling && a.PhaseLength - a.PhaseTick > move->AimLockTicks);
    // Bodies never overlap: a step that ends inside another body must at least lead away from it.
    std::size_t met = who;
    const auto open = [&](CombatPoint next) noexcept
    {
        if (!PathClear(d, a.Position, next, o.BodyMm)) return false;
        for (std::size_t i = 0; i <= d.OpponentCount; ++i)
        {
            const auto body = CombatBodyOf(f, i);
            if (i == who || body == 0) continue;
            const auto other = f.Fighters[i].Position;
            const auto now = Sub(a.Position, other), then = Sub(next, other);
            if (Within(next, other, o.BodyMm + body) && Dot(then, then) <= Dot(now, now)) { met = i; return false; }
        }
        return true;
    };
    if (free)
    {
        const auto delta = SignedAngle(CombatFacing(a.Position, goal) - a.FacingDeci);
        const auto turn = o.TurnDeciPerTick * (IsCombatLate(f, who) ? 2 : 1);
        a.FacingDeci = CombatAngle(a.FacingDeci + std::clamp(delta, -turn, turn));
    }
    if (d.FixedInPlace) return LaneStop::None;
    if (a.Phase == CombatPhase::Active && move->ChargeMm > 0)
    {
        const auto run = RunOf(*move, a.LaneMm, !RunsIntoWall(f, who));
        const auto next = Inside(d, Offset(a.LaneFrom, a.FacingDeci, RanAfter(run, *move, a.LaneMm, a.PhaseTick + 1)), o.BodyMm);
        if (next == a.Position && a.LaneEndsAtWall) a.PhaseTick = a.PhaseLength - 1; // the wall has stopped it already
        if (f.WedgeTicksLeft > 0 && o.WedgeNoseMm > 0)
        {
            const auto axis = CombatDirection(a.FacingDeci);
            const auto from = Sub(f.WedgeAt, a.Position), to = Sub(f.WedgeAt, next);
            const auto side = Cross(axis, from) / 10000;
            if (Dot(from, axis) > 0 && Dot(to, axis) <= Wide(o.WedgeNoseMm) * 10000 && side <= o.BodyMm - 100 && side >= 100 - o.BodyMm)
            {
                f.WedgeTicksLeft = 0;
                if (!Within(a.LaneFrom, a.Position, CombatWedgeRunMm)) return LaneStop::Wedge;
            }
        }
        const auto step = Sub(next, a.Position);
        for (const auto part : {4, 3, 2, 1})
        {
            const CombatPoint at{a.Position.XMm + step.XMm * part / 4, a.Position.YMm + step.YMm * part / 4};
            if (open(at)) { a.Position = at; break; }
        }
        return met != who && met != 0 ? LaneStop::Fellow : LaneStop::None;
    }
    if (a.Phase == CombatPhase::Active)
    {
        // A lunge keeps its locked direction and stops short of whatever is in the way.
        const auto step = Share(a.FacingDeci, move->LungeMm, a.PhaseTick, a.PhaseLength);
        for (const auto part : {4, 3, 2, 1})
        {
            const CombatPoint next{a.Position.XMm + step.XMm * part / 4, a.Position.YMm + step.YMm * part / 4};
            if (open(next)) { a.Position = next; break; }
        }
        return LaneStop::None;
    }
    if (o.WalkMmPerSecond == 0)
    {
        // What cannot walk levers itself off a wall, so that a player flat against that wall can always
        // get past it: nobody is ever shut into a corner.
        const auto gap = o.BodyMm + CombatBodyMm + 40;
        const auto inside = [&](std::int32_t at, std::int32_t lo, std::int32_t hi)
        { return hi - lo > 2 * gap ? std::clamp(at, lo + gap, hi - gap) : at; };
        const CombatPoint off{inside(a.Position.XMm, d.ArenaMin.XMm, d.ArenaMax.XMm), inside(a.Position.YMm, d.ArenaMin.YMm, d.ArenaMax.YMm)};
        const auto rising = a.Phase == CombatPhase::Idle || (a.Phase == CombatPhase::Recovery && a.PhaseLength - a.PhaseTick <= 20);
        if (!rising || off == a.Position) return LaneStop::None;
        const auto next = Within(a.Position, off, 30) ? off : Offset(a.Position, CombatFacing(a.Position, off), 30);
        if (open(next)) a.Position = next;
        return LaneStop::None;
    }
    if (!free || (telling && move->ChargeMm > 0)) return LaneStop::None; // a charge gathers itself on the spot
    auto heading = CombatFacing(a.Position, goal);
    auto pace = o.WalkMmPerSecond * static_cast<std::int32_t>(CombatTickMs) / 1000;
    if (o.StandoffMm > 0 && !telling)
    {
        // It keeps its distance: away when crowded, in when far, otherwise round at half pace.
        if (Within(a.Position, goal, o.StandoffMm - 400)) heading += 1800;
        else if (Within(a.Position, goal, o.StandoffMm + 600)) { heading += 900 * a.AvoidSign; pace /= 2; }
    }
    else
    {
        // The one whose turn it is presses in; a partner waits a pace further out.
        const auto stop = (f.NextOpponent == who || telling ? 900 : 1800) + o.BodyMm - CombatBodyMm;
        if (Within(a.Position, goal, stop)) return LaneStop::None;
    }
    if (const auto next = Offset(a.Position, heading, pace); open(next)) { a.Position = next; return LaneStop::None; }
    // Go round a blocker, keeping to one side until that side closes.
    for (int side = 0; side < 2; ++side, a.AvoidSign = -a.AvoidSign)
        for (const auto turn : {300, 600, 900, 1200})
            if (const auto next = Offset(a.Position, heading + turn * a.AvoidSign, pace); open(next))
            { a.Position = next; return LaneStop::None; }
    if (o.StandoffMm > 0) a.WaitTicks = std::max(a.WaitTicks, o.PatienceTicks); // cornered: it will charge from here
    return LaneStop::None;
}
bool AheadOf(const CombatFight& f, std::size_t who) noexcept
{
    return Dot(CombatDirection(f.Fighters[who].FacingDeci), Sub(f.Fighters[0].Position, f.Fighters[who].Position)) > 0;
}
bool PassesClose(const CombatFight& f, std::size_t who) noexcept
{
    const auto& a = f.Fighters[who];
    const auto& p = f.Fighters[0];
    return AheadOf(f, who) && CirclePath(Sub(p.PreviousPosition, a.PreviousPosition), Sub(p.Position, a.Position), {},
        CombatBodyOf(f, who) + CombatBodyMm + 700);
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
    if (who != 0 && m.OpensWeakPoint && m.ChargeMm == 0 && d.HasExit && d.ExitStripShelters && f.BlindTicksLeft > 0)
    {
        // The leeward strip shelters from the chime only; a thrust or a shove still lands there.
        const auto inStrip = [&](CombatPoint p) { return p.YMm >= d.ExitMinYMm && p.YMm <= d.ExitMaxYMm; };
        if (inStrip(b.Position) && inStrip(b.PreviousPosition)) return false;
    }
    const auto from = Sub(b.PreviousPosition, a.PreviousPosition), to = Sub(b.Position, a.Position);
    const auto body = CombatBodyOf(f, target);
    if (m.ChargeMm > 0)
    {
        const auto axis = CombatDirection(a.FacingDeci);
        return (Dot(from, axis) > 0 || Dot(to, axis) > 0) && CirclePath(from, to, {}, CombatBodyOf(f, who) + m.ReachMm + body);
    }
    if (m.Shape == CombatShape::Burst) return CirclePath(from, to, {}, m.ReachMm + body);
    if (m.Shape == CombatShape::Thrust)
    {
        const auto axis = CombatDirection(a.FacingDeci);
        const auto local = [=](CombatPoint p) { return CombatPoint{static_cast<std::int32_t>(Dot(p, axis) / 10000),
            static_cast<std::int32_t>(Cross(axis, p) / 10000)}; };
        return BoxPath(local(from), local(to), {0, -m.LineHalfWidthMm}, {m.ReachMm, m.LineHalfWidthMm}, body);
    }
    const auto span = m.SweepEndDeci - m.SweepStartDeci;
    if (who == 0) return SectorPath(from, to, a.FacingDeci, span, m.ReachMm, body);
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
    return SectorPath(from, to, a.FacingDeci + (start + end) / 2, end - start + 2 * m.HalfWidthDeci, reach, body);
}
} // namespace CombatInternal

std::int32_t CombatBodyOf(const CombatFight& f, std::size_t who) noexcept
{
    if (who == 0 || who >= CombatFighterLimit) return CombatBodyMm;
    const auto& o = f.Definition.Opponents[who - 1];
    return o.LeavesNoBody && f.Fighters[who].Phase == CombatPhase::Standby ? 0 : o.BodyMm;
}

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
