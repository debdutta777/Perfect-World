#pragma once

#include "CombatRules.h"

#include <algorithm>
#include <cstdlib>

// Players for testing fights without an engine: a body that obeys walls, other bodies, the exit
// shutter and PlayerMotion the way the presenter must, and bots that steer it. The bots read only
// what a person can see: where bodies are, which move is being told and how far along it is.
namespace CombatBots
{
using namespace PerfectWorld;

inline constexpr std::int32_t RunMm = 80;  // 4000 mm/s, the player's running speed in the game
inline constexpr std::int32_t WalkMm = 28; // 1400 mm/s

inline CombatPoint Along(CombatPoint p, std::int32_t angle, std::int32_t mm)
{
    const auto d = CombatDirection(angle);
    return {p.XMm + static_cast<std::int32_t>(static_cast<std::int64_t>(d.XMm) * mm / 10000),
        p.YMm + static_cast<std::int32_t>(static_cast<std::int64_t>(d.YMm) * mm / 10000)};
}
inline std::int64_t Distance2(CombatPoint a, CombatPoint b)
{
    const auto x = static_cast<std::int64_t>(a.XMm) - b.XMm, y = static_cast<std::int64_t>(a.YMm) - b.YMm;
    return x * x + y * y;
}
inline bool Near(CombatPoint a, CombatPoint b, std::int64_t mm) { return Distance2(a, b) <= mm * mm; }
inline std::int32_t Signed(std::int32_t angle) { return CombatAngle(angle + 1800) - 1800; }

/** What a player wants this tick, before the body has had its say. */
struct Wish
{
    std::int32_t Heading = 0, PaceMm = 0, Facing = 0;
    bool Light = false, Heavy = false, Guard = false, Dodge = false;
    std::int32_t DodgeDeci = 0;
};

inline bool BodyFits(const CombatFight& f, CombatPoint from, CombatPoint to)
{
    const auto& d = f.Definition;
    if (to.XMm < d.ArenaMin.XMm || to.XMm > d.ArenaMax.XMm || to.YMm < d.ArenaMin.YMm || to.YMm > d.ArenaMax.YMm) return false;
    if (d.HasExit && from.XMm < d.ExitXMm && to.XMm >= d.ExitXMm &&
        !(IsCombatExitOpen(f) && to.YMm >= d.ExitMinYMm && to.YMm <= d.ExitMaxYMm)) return false;
    for (std::size_t i = 1; i <= d.OpponentCount; ++i)
        if (CombatBodyOf(f, i) != 0 && Near(to, f.Fighters[i].Position, CombatBodyMm + CombatBodyOf(f, i)) &&
            Distance2(to, f.Fighters[i].Position) <= Distance2(from, f.Fighters[i].Position)) return false;
    return true;
}
/** Walls and bodies stop it; it slides along what it can. */
inline CombatPoint MoveBody(const CombatFight& f, const Wish& w)
{
    const auto at = f.Fighters[0].Position;
    auto next = Along(at, w.Heading, w.PaceMm * f.Motion.WalkingPermille / 1000);
    next.XMm += f.Motion.PushMm.XMm; next.YMm += f.Motion.PushMm.YMm;
    for (const auto to : {next, CombatPoint{next.XMm, at.YMm}, CombatPoint{at.XMm, next.YMm}})
        if (BodyFits(f, at, to)) return to;
    return at;
}
inline CombatInput InputFor(const CombatFight& f, const Wish& w)
{
    const auto p = MoveBody(f, w);
    CombatInput in;
    in.XMm = p.XMm; in.YMm = p.YMm; in.FacingDeci = CombatAngle(w.Facing);
    in.Light = w.Light; in.Heavy = w.Heavy; in.Guard = w.Guard; in.Dodge = w.Dodge; in.DodgeDeci = w.DodgeDeci;
    return in;
}

/** Ticks until this opponent's strike should arrive where the player stands, read off the body. */
inline std::int32_t TicksToContact(const CombatFight& f, std::size_t who)
{
    const auto& a = f.Fighters[who];
    const auto& m = f.Definition.Moves[static_cast<std::size_t>(a.MoveIndex)];
    const auto begun = a.Phase == CombatPhase::Active ? -a.PhaseTick : a.PhaseLength - a.PhaseTick;
    if (m.Shape != CombatShape::Sweep) return begun;
    const auto bearing = Signed(CombatFacing(a.Position, f.Fighters[0].Position) - a.FacingDeci);
    const auto span = m.SweepEndDeci - m.SweepStartDeci;
    // The near edge of the body meets the baton first.
    const auto share = std::clamp(bearing - m.HalfWidthDeci - 200 - m.SweepStartDeci, 0, span);
    return begun + share * m.ActiveTicks / span;
}
/** The opponent whose strike is on its way, or zero. */
inline std::size_t Threat(const CombatFight& f)
{
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
    {
        const auto phase = f.Fighters[i].Phase;
        if ((phase == CombatPhase::Tell || phase == CombatPhase::Active) && (f.Fighters[i].HitMask & 1) == 0) return i;
    }
    return 0;
}
/** Steps along a circle round a body until the wanted bearing from it is reached. */
inline void Circle(const CombatFight& f, Wish& w, CombatPoint centre, std::int32_t bearing, std::int32_t radius)
{
    const auto at = f.Fighters[0].Position;
    const auto now = CombatFacing(centre, at);
    const auto goal = Along(centre, now + std::clamp(Signed(bearing - now), -300, 300), radius);
    if (Near(at, goal, 30)) return;
    w.Heading = CombatFacing(at, goal); w.PaceMm = RunMm;
}
/** The way out that ends furthest from an opponent, without leaving through the exit. */
inline std::int32_t WayOut(const CombatFight& f, std::size_t who)
{
    const auto from = f.Fighters[who].Position;
    std::int64_t best = -1;
    std::int32_t heading = 0;
    for (int turn = 0; turn < 3600; turn += 150)
    {
        auto at = f.Fighters[0].Position;
        for (int i = 0; i < 16; ++i)
        {
            const auto next = Along(at, turn, RunMm);
            if (!BodyFits(f, at, next) || (f.Definition.HasExit && next.XMm >= f.Definition.ExitXMm)) break;
            at = next;
        }
        if (Distance2(at, from) > best) { best = Distance2(at, from); heading = turn; }
    }
    return heading;
}
/** Parries what can be guarded and dodges the rest. Returns false while there is time for other things. */
inline bool Defend(const CombatFight& f, Wish& w, std::int32_t spareTicks)
{
    const auto who = Threat(f);
    if (who == 0) return false;
    const auto& a = f.Fighters[who];
    const auto& p = f.Fighters[0];
    const auto& m = f.Definition.Moves[static_cast<std::size_t>(a.MoveIndex)];
    const auto due = TicksToContact(f, who);
    // What cannot be guarded is run from as soon as it is recognised, 12 ticks into its tell.
    if (due > (m.Guardable ? spareTicks : a.PhaseLength - 12)) return false;
    w.Light = w.Heavy = false; w.PaceMm = 0;
    w.Facing = CombatFacing(p.Position, a.Position);
    if (m.Guardable) { w.Guard = due <= 4; return true; }
    w.Heading = WayOut(f, who); w.PaceMm = RunMm;
    w.Dodge = due == 5 && Near(p.Position, a.Position, m.ReachMm + CombatBodyMm + 4 * RunMm); w.DodgeDeci = w.Heading;
    return true;
}
/** No preparation, no assistance: answers every tell, then strikes into openings only. */
inline Wish Careful(const CombatFight& f)
{
    Wish w;
    const auto& p = f.Fighters[0];
    const auto& d = f.Definition;
    std::size_t target = 0;
    for (std::size_t i = 1; i <= d.OpponentCount; ++i)
        if (f.Fighters[i].WeakTicksLeft > 0 || f.Fighters[i].Phase == CombatPhase::Stagger) target = i;
    if (target == 0) target = f.NextOpponent;
    const auto& a = f.Fighters[target];
    w.Facing = CombatFacing(p.Position, a.Position);
    // A light needs 10 ticks to land and 4 more before the guard can come up again.
    if (Defend(f, w, 20)) return w;
    const auto open = a.WeakTicksLeft > 10 || (a.Phase == CombatPhase::Stagger && a.PhaseLength - a.PhaseTick > 10) ||
        (d.TouchBout && a.Phase == CombatPhase::Recovery && a.PhaseLength - a.PhaseTick > 10);
    if (a.WeakTicksLeft > 0)
    {
        const auto bearing = CombatFacing(a.Position, p.Position);
        const auto off = Signed(bearing - a.WeakArcDeci);
        const auto edge = a.WeakWidthDeci / 2 - 150;
        Circle(f, w, a.Position, off > edge ? a.WeakArcDeci + edge - 50 : off < -edge ? a.WeakArcDeci - edge + 50 : bearing, 850);
        w.Light = std::abs(off) <= edge && Near(p.Position, a.Position, 1500);
    }
    else if (open || !d.FixedInPlace)
    {
        if (!Near(p.Position, a.Position, open ? 1300 : 1500)) { w.Heading = w.Facing; w.PaceMm = open ? RunMm : WalkMm; }
        w.Light = open && Near(p.Position, a.Position, 1650);
    }
    // It came to fight: near an open door it neither walks nor lunges through.
    const auto door = d.HasExit && (Along(p.Position, w.Facing, 700).XMm >= d.ExitXMm || Along(p.Position, w.Heading, 200).XMm >= d.ExitXMm);
    if (door) { w.Heading = 1800; w.PaceMm = RunMm; }
    w.Light = w.Light && !door && p.Phase == CombatPhase::Idle && p.StaminaMilli >= CombatDodgeCostMilli + 9000;
    return w;
}
/** Never strikes. Waits on the far side of the leeward strip, answers tells, and runs when it opens. */
inline Wish Passer(const CombatFight& f)
{
    Wish w;
    const auto& p = f.Fighters[0];
    const auto& d = f.Definition;
    w.Facing = CombatFacing(p.Position, f.Fighters[f.NextOpponent].Position);
    const auto inStrip = p.Position.YMm >= d.ExitMinYMm + 20;
    if (!(IsCombatExitOpen(f) && inStrip) && Defend(f, w, 14)) return w;
    CombatPoint goal{-600, -900};
    if (IsCombatExitOpen(f)) goal = {inStrip ? d.ExitXMm + 200 : p.Position.XMm + 400, d.ExitMaxYMm - 20};
    if (Near(p.Position, goal, 60)) return w;
    w.Heading = CombatFacing(p.Position, goal); w.PaceMm = RunMm;
    // Round a body in the way, on the side nearer the strip.
    for (std::size_t i = 1; i <= d.OpponentCount; ++i)
        for (int turn = 0; turn < 6 && Near(Along(p.Position, w.Heading, RunMm), f.Fighters[i].Position, 2 * CombatBodyMm); ++turn)
            w.Heading += 200;
    return w;
}
} // namespace CombatBots
