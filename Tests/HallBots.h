#pragma once

#include "CombatBots.h"
#include "PracticeHall.h"

// Students for the practice hall. Like the bots of CombatBots.h they read only what a person can see:
// bodies, the move being told, how far along it is, and what lies open. They answer the moment a
// charger can no longer turn only after a person's reaction time.
namespace HallBots
{
using namespace CombatBots;

inline constexpr std::int32_t ReactionTicks = 12; // 0.24 s

struct Act { Wish Move; bool Lamp = false, Wedge = false; };

inline bool HallFits(const HallRun& run, CombatPoint from, CombatPoint to)
{
    if (IsHallFighting(run)) return BodyFits(run.Fight, from, to);
    return to.XMm >= -7000 && to.XMm <= 6899 && to.YMm >= -4500 && to.YMm <= 4500;
}
/** The student's body, which the presenter would own: it outlives the fights. */
struct Student { CombatPoint At{-2500, 0}; };
inline HallInput InputFor(const HallRun& run, Student& s, const Act& act)
{
    const auto motion = HallMotion(run);
    auto next = Along(s.At, act.Move.Heading, act.Move.PaceMm * motion.WalkingPermille / 1000);
    next.XMm += motion.PushMm.XMm; next.YMm += motion.PushMm.YMm;
    for (const auto to : {next, CombatPoint{next.XMm, s.At.YMm}, CombatPoint{s.At.XMm, next.YMm}})
        if (HallFits(run, s.At, to)) { s.At = to; break; }
    HallInput in;
    in.Body.XMm = s.At.XMm; in.Body.YMm = s.At.YMm; in.Body.FacingDeci = CombatAngle(act.Move.Facing);
    in.Body.Light = act.Move.Light; in.Body.Heavy = act.Move.Heavy; in.Body.Guard = act.Move.Guard;
    in.Body.Dodge = act.Move.Dodge; in.Body.DodgeDeci = act.Move.DodgeDeci;
    in.Lamp = act.Lamp; in.Wedge = act.Wedge;
    return in;
}
inline const CombatMoveDef& MoveOf(const CombatFight& f, std::size_t who)
{
    return f.Definition.Moves[static_cast<std::size_t>(f.Fighters[who].MoveIndex)];
}
/** Runs to a point, round whatever stands in the way. */
inline void Go(const CombatFight& f, Wish& w, CombatPoint goal)
{
    const auto at = f.Fighters[0].Position;
    if (Near(at, goal, 60)) { w.PaceMm = 0; return; }
    const auto straight = CombatFacing(at, goal);
    const auto clear = [&](std::int32_t heading)
    {
        const auto end = Along(at, heading, 700);
        for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
            if (CombatBodyOf(f, i) != 0 && Near(end, f.Fighters[i].Position, CombatBodyMm + CombatBodyOf(f, i)) &&
                Distance2(end, f.Fighters[i].Position) < Distance2(at, f.Fighters[i].Position)) return false;
        return BodyFits(f, at, Along(at, heading, RunMm)) || Near(at, goal, 700);
    };
    w.Heading = straight; w.PaceMm = RunMm;
    for (int turn = 0; turn <= 1500; turn += 100)
    {
        if (clear(straight + turn)) { w.Heading = straight + turn; return; }
        if (clear(straight - turn)) { w.Heading = straight - turn; return; }
    }
}
/** Where the player stands to a charger's lane: along it, and to its left (positive) or right. */
struct Lane { std::int64_t Ahead = 0, Side = 0; std::int32_t Need = 0; };
inline Lane LaneOf(const CombatFight& f, std::size_t who)
{
    const auto& a = f.Fighters[who];
    const auto axis = CombatDirection(a.FacingDeci);
    const auto x = static_cast<std::int64_t>(f.Fighters[0].Position.XMm) - a.Position.XMm, y = static_cast<std::int64_t>(f.Fighters[0].Position.YMm) - a.Position.YMm;
    return {(x * axis.XMm + y * axis.YMm) / 10000, (axis.XMm * y - axis.YMm * x) / 10000,
        CombatBodyOf(f, who) + CombatBodyMm + MoveOf(f, who).ReachMm + 60};
}
inline bool RoomFor(const CombatFight& f, std::int32_t heading, std::int32_t mm)
{
    auto at = f.Fighters[0].Position;
    for (; mm > 0; mm -= RunMm)
    {
        const auto next = Along(at, heading, RunMm);
        if (!BodyFits(f, at, next)) return false;
        at = next;
    }
    return true;
}
/** Leaves the lane of a charge once the charger can no longer follow. True while that is all that matters. */
inline bool LeaveLane(const CombatFight& f, Wish& w, std::size_t who)
{
    const auto& a = f.Fighters[who];
    const auto& p = f.Fighters[0];
    const auto& m = MoveOf(f, who);
    const auto lane = LaneOf(f, who);
    const auto side = lane.Side < 0 ? -lane.Side : lane.Side;
    if (a.Phase == CombatPhase::Active && lane.Ahead <= 0) return false;
    const auto left = a.Phase == CombatPhase::Tell ? a.PhaseLength - a.PhaseTick : 0;
    const auto locked = left <= m.AimLockTicks ? m.AimLockTicks - left + (a.Phase == CombatPhase::Active ? a.PhaseTick : 0) : -1;
    const auto due = left + std::max<std::int64_t>(0, lane.Ahead - lane.Need) / m.ChargeMmPerTick;
    w.Light = w.Heavy = w.Guard = false; w.PaceMm = 0;
    w.Facing = CombatFacing(p.Position, a.Position);
    if (locked >= 0 && side >= lane.Need) return true; // it goes by: stand still
    const auto gap = std::max<std::int64_t>(0, lane.Need - side);
    const auto dodge = 4 + gap / 144;
    if (!(locked >= ReactionTicks || due <= dodge + 3)) return due < 45;
    // Straight out to the nearer side if there is room, otherwise slanting along whatever wall is there.
    const auto near = lane.Side >= 0 ? 1 : -1;
    std::int32_t turn = 900 * near;
    bool found = false;
    for (const auto way : {near, -near})
        for (const auto slant : {900, 750, 1050, 600, 1200, 450, 1350})
        {
            const auto out = CombatDirection(slant).YMm;
            const auto far = static_cast<std::int32_t>((lane.Need - lane.Side * way) * 10000 / out);
            if (!found && RoomFor(f, a.FacingDeci + slant * way, far)) { turn = slant * way; found = true; }
        }
    w.Heading = CombatAngle(a.FacingDeci + turn); w.PaceMm = RunMm;
    w.Dodge = due <= gap / RunMm + 3 || std::abs(turn) != 900; // against a wall it does not dither
    w.DodgeDeci = w.Heading;
    return true;
}
/** Answers what is on its way. Parries what can be guarded. */
inline bool Answer(const CombatFight& f, Wish& w, bool parry, std::int32_t spare)
{
    const auto who = Threat(f);
    if (who == 0) return false;
    const auto& m = MoveOf(f, who);
    const auto& a = f.Fighters[who];
    if (m.ChargeMm > 0) return LeaveLane(f, w, who);
    const auto& p = f.Fighters[0];
    const auto due = TicksToContact(f, who);
    if (due > spare) return false;
    w.Light = w.Heavy = false; w.PaceMm = 0;
    w.Facing = CombatFacing(p.Position, a.Position);
    if (parry) { w.Guard = due <= 4; return true; }
    w.Heading = WayOut(f, who); w.Dodge = due <= 5 && a.HitMask == 0; w.DodgeDeci = w.Heading; // stands, then slips through
    return true;
}
/** With the bamboo: waits, slips or parries, then strikes only what lies open. */
inline Act Fighter(const HallRun& run)
{
    Act act; auto& w = act.Move;
    if (!IsHallFighting(run)) return act;
    const auto& f = run.Fight;
    const auto& p = f.Fighters[0];
    std::size_t target = 0;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
    {
        const auto& a = f.Fighters[i];
        if (a.WeakTicksLeft > 0 || a.Phase == CombatPhase::Stagger) target = i;
    }
    if (Answer(f, w, true, target != 0 ? 20 : 30)) return act;
    if (target == 0)
    {
        const auto& a = f.Fighters[f.NextOpponent];
        w.Facing = CombatFacing(p.Position, a.Position);
        // Behind a drum that has just passed: after it. Otherwise give it room for its run.
        if (a.Phase == CombatPhase::Active) { if (Near(p.Position, a.Position, 2000)) return act; Go(f, w, a.Position); return act; }
        if (CombatBodyOf(f, f.NextOpponent) >= 1000 && Near(p.Position, a.Position, 3400)) { w.Heading = WayOut(f, f.NextOpponent); w.PaceMm = RunMm; }
        return act;
    }
    const auto& a = f.Fighters[target];
    const auto body = CombatBodyOf(f, target);
    const auto left = a.WeakTicksLeft > 0 ? a.WeakTicksLeft : a.PhaseLength - a.PhaseTick;
    w.Facing = CombatFacing(p.Position, a.Position);
    const auto near = Near(p.Position, a.Position, 1400 + body);
    const auto there = a.Phase == CombatPhase::Stagger || InCombatWeakArc(f, target, p.Position);
    if (!there)
    {
        // Round it to the nearer edge of what lies open.
        std::int32_t best = 0, turn = 9999;
        const auto now = CombatFacing(a.Position, p.Position);
        for (int b = -1800; b < 1800; b += 50)
            if (InCombatWeakArc(f, target, Along(a.Position, now + b, 1500)) && std::abs(b) < turn) { turn = std::abs(b); best = b; }
        Circle(f, w, a.Position, now + best + (best > 0 ? 100 : -100), body + CombatBodyMm + 120);
        return act;
    }
    if (!near) { Go(f, w, a.Position); return act; }
    if (p.Phase != CombatPhase::Idle) return act;
    const auto heavy = a.Phase == CombatPhase::Stagger ? f.NextLight == 1 || a.ResolveMilli <= 57000 : f.Definition.Opponents[target - 1].HeavyLatches > 1;
    w.Heavy = heavy && left > 24; w.Light = !w.Heavy && left > 11;
    return act;
}
/** With the lamp: leads the runner into the wall, slips the ram and takes the door, wedges the roller. */
inline Act Lampbearer(const HallRun& run)
{
    Act act; auto& w = act.Move;
    if (!IsHallFighting(run)) return act;
    const auto& f = run.Fight;
    const auto& p = f.Fighters[0];
    const auto& d = f.Definition;
    const auto who = Threat(f);
    const auto stage = run.Stage;
    if (run.LayTicks > 0) return act;
    if (stage == HallStage::Roller && who != 0 && MoveOf(f, who).ChargeMm > 0 && f.Fighters[who].Phase == CombatPhase::Tell)
    {
        const auto& a = f.Fighters[who];
        const auto left = a.PhaseLength - a.PhaseTick;
        if (a.PhaseTick >= ReactionTicks && left > 26 && run.WedgeRest == 0)
        {
            w.Facing = CombatFacing(p.Position, a.Position); act.Wedge = p.Phase == CombatPhase::Idle; return act;
        }
    }
    if (d.HasExit && IsCombatExitOpen(f)) { w.Facing = 0; Go(f, w, {7000, std::clamp(p.Position.YMm, -600, 600)}); return act; }
    if (Answer(f, w, false, 30)) return act;
    const auto& a = f.Fighters[f.NextOpponent];
    w.Facing = CombatFacing(p.Position, a.Position);
    if (stage == HallStage::Runner)
    {
        // Back straight away from it until there is a wall behind, and wait there.
        auto wall = p.Position;
        while (wall.XMm > -6500 && wall.XMm < 6500 && wall.YMm > -4000 && wall.YMm < 4000) wall = Along(wall, w.Facing + 1800, 100);
        Go(f, w, wall);
    }
    else if (d.HasExit) Go(f, w, {5600, p.Position.YMm >= 0 ? 900 : -900});
    else if (Near(p.Position, a.Position, 3400)) { w.Heading = WayOut(f, f.NextOpponent); w.PaceMm = RunMm; }
    return act;
}
/** Knows what to do, but now and then stands and stares: at one warning in three it does nothing. */
template <typename Bot> inline auto Beginner(Bot bot)
{
    return [bot](const HallRun& run)
    {
        if (const auto who = IsHallFighting(run) ? Threat(run.Fight) : 0; who != 0)
        {
            const auto key = (run.Seed * 2654435761ull + run.Tries * 977ull + run.Fight.Fighters[who].MovesStarted * 7919ull + who * 31ull) * 0x9e3779b97f4a7c15ull;
            if ((key >> 40) % 3 == 0) return Act{};
        }
        return bot(run);
    };
}
inline Act Idler(const HallRun&) { return {}; }
/** Attack and nothing else. 0 lights, 1 heavies, 2 by turns, 3 lights while running round the target. */
template <int Kind> inline Act Masher(const HallRun& run)
{
    Act act; auto& w = act.Move;
    if (!IsHallFighting(run)) return act;
    const auto& f = run.Fight;
    std::size_t target = 0;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
        if (f.Fighters[i].Phase != CombatPhase::Standby &&
            (target == 0 || Distance2(f.Fighters[i].Position, f.Fighters[0].Position) < Distance2(f.Fighters[target].Position, f.Fighters[0].Position))) target = i;
    if (target == 0) return act;
    const auto& a = f.Fighters[target];
    w.Facing = w.Heading = CombatFacing(f.Fighters[0].Position, a.Position);
    const auto near = Near(f.Fighters[0].Position, a.Position, 1000 + CombatBodyOf(f, target));
    if (!near) w.PaceMm = RunMm;
    else if (Kind == 3) { w.PaceMm = RunMm; w.Heading += 900; }
    const auto heavy = Kind == 1 || (Kind == 2 && f.Tick / 100 % 2 == 0);
    w.Heavy = heavy; w.Light = !heavy;
    return act;
}
/** Attack only, from one chosen distance: stands there or runs round, and presses whenever something is
 * in reach. With Drain it also strikes the air to stay out of breath. Never guards, never dodges. */
struct Poker
{
    std::int32_t Hold = 1450; // from the edge of the target's body to the middle of the student
    std::int32_t Turn = 0;    // 900 and -900 run round it, one way and the other
    bool Heavy = false, Drain = false;
    Act operator()(const HallRun& run) const
    {
        Act act; auto& w = act.Move;
        if (!IsHallFighting(run)) return act;
        const auto& f = run.Fight;
        const auto& p = f.Fighters[0];
        std::size_t target = 0;
        for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
            if (f.Fighters[i].Phase != CombatPhase::Standby &&
                (target == 0 || Distance2(f.Fighters[i].Position, p.Position) < Distance2(f.Fighters[target].Position, p.Position))) target = i;
        if (target == 0) return act;
        const auto at = f.Fighters[target].Position;
        const auto body = CombatBodyOf(f, target), hold = Hold + body;
        w.Facing = CombatFacing(p.Position, at); w.PaceMm = RunMm;
        if (!Near(p.Position, at, hold + 60)) w.Heading = w.Facing + Turn / 3;
        else if (Near(p.Position, at, hold - 20)) w.Heading = w.Facing + 1800;
        else if (Turn != 0) w.Heading = w.Facing + Turn;
        else w.PaceMm = 0;
        const auto press = Near(p.Position, at, 1650 + body) || (Drain && p.StaminaMilli >= CombatDodgeCostMilli);
        w.Heavy = press && Heavy; w.Light = press && !Heavy;
        return act;
    }
};
} // namespace HallBots
