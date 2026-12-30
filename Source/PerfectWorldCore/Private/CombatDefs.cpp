#include "CombatRules.h"

#include <algorithm>

namespace PerfectWorld
{
namespace
{
constexpr std::array<std::int32_t, 91> Sine{{
    0,175,349,523,698,872,1045,1219,1392,1564,1736,1908,2079,2250,2419,2588,
    2756,2924,3090,3256,3420,3584,3746,3907,4067,4226,4384,4540,4695,4848,
    5000,5150,5299,5446,5592,5736,5878,6018,6157,6293,6428,6561,6691,6820,
    6947,7071,7193,7314,7431,7547,7660,7771,7880,7986,8090,8192,8290,8387,
    8480,8572,8660,8746,8829,8910,8988,9063,9135,9205,9272,9336,9397,9455,
    9511,9563,9613,9659,9703,9744,9781,9816,9848,9877,9903,9925,9945,9962,
    9976,9986,9994,9998,10000}};
std::int32_t Sin(std::int32_t angle) noexcept
{
    angle = CombatAngle(angle);
    const auto sign = angle >= 1800 ? -1 : 1;
    angle %= 1800;
    if (angle > 900) angle = 1800 - angle;
    const auto i = static_cast<std::size_t>(angle / 10);
    const auto value = Sine[i] + (i < 90 ? static_cast<std::int32_t>(
        static_cast<std::int64_t>(Sine[i + 1] - Sine[i]) * (angle % 10) / 10) : 0);
    return sign < 0 ? -value : value;
}
constexpr CombatMoveDef Move(std::string_view id, CombatShape shape, std::int32_t tell,
    std::int32_t active, std::int32_t recovery, std::int32_t reach, std::int32_t damage,
    std::int32_t start = -600, std::int32_t end = 600) noexcept
{
    CombatMoveDef m;
    m.Id = id; m.Shape = shape; m.TellTicks = tell; m.ActiveTicks = active;
    m.RecoveryTicks = recovery; m.ReachMm = reach; m.DamageMilli = damage;
    m.SweepStartDeci = start; m.SweepEndDeci = end;
    return m;
}
constexpr auto PlayerMoves = []
{
    std::array<CombatMoveDef, 4> moves{{
        Move("move.player.light_1", CombatShape::Sweep, 10, 4, 14, 1500, 14000, -500, 500),
        Move("move.player.light_2", CombatShape::Sweep, 10, 4, 16, 1500, 15000, -500, 500),
        Move("move.player.light_3", CombatShape::Sweep, 10, 5, 22, 1500, 22000, -500, 500),
        Move("move.player.heavy", CombatShape::Sweep, 22, 5, 28, 1500, 38000, -500, 500)}};
    for (auto& m : moves) { m.StaminaMilli = 9000; m.HalfWidthDeci = 0; m.LungeMm = 200; }
    moves[3].LungeMm = 350;
    moves[3].StaminaMilli = 24000; moves[3].BreaksGuard = true;
    return moves;
}();
constexpr EncounterDef Coach(std::string_view id, std::int32_t tell, bool sharp) noexcept
{
    EncounterDef e; e.Id = id; e.TouchBout = true; e.MoveCount = sharp ? 4 : 3;
    e.HoldsGuard = true; e.PlayerStart = {-1000, 0};
    e.ArenaMin = {-4500, -4500}; e.ArenaMax = {4500, 4500};
    e.Moves[0] = Move("move.coach.overhead", CombatShape::Sweep, tell, 6, 38, 1600, 18000, -350, 350);
    e.Moves[1] = Move("move.coach.side_cut", CombatShape::Sweep, tell + 4, 8, 36, 1800, 18000);
    e.Moves[2] = Move("move.coach.jab", CombatShape::Thrust, tell, 5, 32, 1900, 18000);
    e.Moves[0].LungeMm = 600; e.Moves[1].LungeMm = 700; e.Moves[2].LungeMm = 1500;
    if (sharp)
    {
        e.Moves[3] = Move("move.coach.feint", CombatShape::Thrust, tell, 1, 12, 1900, 0);
        e.Moves[3].Feint = true;
    }
    return e;
}
constexpr EncounterDef Ridge(std::string_view id, bool pair) noexcept
{
    EncounterDef e; e.Id = id; e.MoveCount = 3; e.OpponentCount = pair ? 2 : 1;
    e.LinkedBarrier = pair; e.HasExit = true;
    e.ArenaMin = {-4500, -1800}; e.ArenaMax = {4600, 1800};
    e.PlayerStart = {-3000, 0}; e.ExitMinYMm = 1000; e.ExitMaxYMm = 1800;
    e.HitPushMm = 1000; e.PlatePermille = 500;
    e.WalkMmPerSecond = 1800; e.CoversNarrows = true;
    e.Spawn = {{{1000, -500}, {1000, 500}}};
    e.Moves[0] = Move("move.sentinel.chime_sweep", CombatShape::Sweep, 50, 12, 80, 2400, 22000, -900, 900);
    e.Moves[0].OpensWeakPoint = true; e.Moves[0].TellBells = 2;
    e.Moves[0].LungeMm = 600;
    e.Moves[1] = Move("move.sentinel.thrust", CombatShape::Thrust, 30, 6, 38, 2200, 18000);
    e.Moves[1].LungeMm = 900;
    e.Moves[2] = Move("move.sentinel.shove", CombatShape::Burst, 28, 5, 35, 1100, 14000);
    e.Moves[2].Guardable = false;
    return e;
}
constexpr EncounterDef Weir(std::string_view id, bool pair) noexcept
{
    EncounterDef e; e.Id = id; e.MoveCount = 1; e.OpponentCount = pair ? 2 : 1;
    e.LinkedBarrier = pair; e.FixedInPlace = true; e.HasExit = true;
    e.WalkMmPerSecond = 0; e.PlatePermille = 250;
    e.Spawn = {{{1000, -500}, {1000, 500}}};
    e.WeakTicks = 150; e.LatchesToStandby = 1; e.WeakOffsetDeci = 0; e.WeakWidthDeci = 1800;
    e.BlindTicks = 150; e.SweepsPerBlind = 1;
    e.Moves[0] = Move("move.pylon.three_bell_sweep", CombatShape::Sweep, 75, 18, 150, 3200, 24000, -1000, 1000);
    e.Moves[0].TellBells = 3; e.Moves[0].OpensWeakPoint = true;
    return e;
}
// --- The practice hall, floor 1: the Chalk Yard ----------------------------------------------------
// Sizes, tells and speeds follow the models and their clips (kit_practice*.py): the presenter fits
// clip to rule by the first tick in which each strike can land.
//   Runner  tell 1.10 s, charge 7.96 m/s, skid 0.90 s. Body 0.40 m round the hips.
//   Ram     tell 1.20 s and the first 0.10 s of the swing; fists 0.50 m out, reach of the arm 1.5 m.
//   Roller  tell 1.40 s, 8.0 m/s, frame 1.97 m wide, drum 0.70 m ahead of the axle, stands 1.40 s. Its
//           draw-bar swung out flat ends about 2.9 m from the middle: further than a light can reach it.
constexpr CombatMoveDef RunnerCharge() noexcept
{
    auto m = Move("move.runner.charge", CombatShape::Thrust, 55, 1, 46, 80, 20000);
    m.ChargeMm = 6500; m.ChargeMmPerTick = 160; m.BrakeTicks = 8; m.AimLockTicks = 10;
    m.OpensWeakPoint = m.OpensOnlyOnMiss = true;
    return m;
}
constexpr CombatMoveDef RamSwing() noexcept
{
    auto m = Move("move.ram.wide_swing", CombatShape::Sweep, 65, 10, 63, 2000, 26000, -1000, 1000);
    m.LungeMm = 900; m.OpensWeakPoint = m.OpensOnlyOnMiss = true;
    return m;
}
/** Fast and shy: it keeps away, circles, and runs in a straight line. One blow from behind bursts it. */
constexpr CombatOpponentDef Runner() noexcept
{
    CombatOpponentDef o; o.BodyMm = 400; o.MoveMask = 1; o.LeavesNoBody = o.BurstsAtWall = true;
    o.ResolveMilli = 50000; o.BalanceMilli = 20000; o.PlatePermille = 80; o.Latches = 1;
    o.WalkMmPerSecond = 4500; o.TurnDeciPerTick = 60; o.StandoffMm = 4200; o.PatienceTicks = 90; o.IdleSpreadTicks = 50;
    o.WeakTicks = 43; o.WeakOffsetDeci = 1800; o.WeakWidthDeci = 2600;
    return o;
}
/** Slow and never stops coming. Its swing carries it round and leaves its right side open: two lights
 * or one heavy there. A parry throws the whole stack back. */
constexpr CombatOpponentDef Ram() noexcept
{
    CombatOpponentDef o; o.BodyMm = 620; o.MoveMask = 2; o.LeavesNoBody = true;
    o.ResolveMilli = 75000; o.BalanceMilli = 20000; o.PlatePermille = 120; o.Latches = 2; o.HeavyLatches = 2;
    o.WalkMmPerSecond = 1000; o.IdleSpreadTicks = 25;
    o.TurnDeciPerTick = 55; // faster than anybody can run round it, so nobody simply stays behind it
    o.WeakTicks = 43; o.WeakOffsetDeci = -900; o.WeakWidthDeci = 1600;
    return o;
}
/** Never walks. It turns on the spot and comes down a lane; whoever hugs it gets the tail. Its hubs
 * can be struck when it has braked. With two of its four pins gone it answers faster, and in pairs. */
constexpr CombatOpponentDef OldRoller() noexcept
{
    CombatOpponentDef o; o.BodyMm = 1000; o.LeavesNoBody = true;
    o.ResolveMilli = 100000; o.BalanceMilli = 80000; o.PlatePermille = 80; o.Latches = 4;
    o.WalkMmPerSecond = 0; o.TurnDeciPerTick = 30; o.IdleSpreadTicks = 40;
    o.WeakTicks = 75; o.WeakOffsetDeci = 900; o.WeakWidthDeci = 1100; o.WeakBothSides = true;
    o.WedgeNoseMm = 700; o.WedgedTicks = 80;
    o.LateLatches = 2; o.LateTellPermille = 750;
    return o;
}
constexpr EncounterDef Yard(std::string_view id) noexcept
{
    EncounterDef e; e.Id = id;
    e.ArenaMin = {-7000, -4500}; e.ArenaMax = {7000, 4500};
    e.PlayerStart = {-2500, 0}; e.Spawn = {{{4500, 0}, {4500, 0}}};
    e.HitPushMm = 1200; e.SweepsPerBlind = 1; e.BlindTicks = 110;
    e.ExitStripShelters = false;
    e.MaxTicks = CombatLongestTicks; // only a fall, a win or the hall's bell ends one of these
    return e;
}
constexpr EncounterDef HallRunner() noexcept
{
    auto e = Yard("encounter.hall.chalk_runner");
    e.MoveCount = 1; e.Moves[0] = RunnerCharge(); e.Opponents[0] = Runner();
    return e;
}
constexpr EncounterDef HallRam() noexcept
{
    auto e = Yard("encounter.hall.slate_ram");
    e.MoveCount = 2; e.Moves[0] = RunnerCharge(); e.Moves[1] = RamSwing(); e.Opponents[0] = Ram();
    // The way past: the door in the far wall gives for a moment after each swing that was slipped.
    e.HasExit = true; e.ExitXMm = 6900; e.ExitMinYMm = -800; e.ExitMaxYMm = 800;
    return e;
}
constexpr EncounterDef HallPair() noexcept
{
    auto e = HallRam(); e.Id = "encounter.hall.runner_and_ram";
    e.OpponentCount = 2; e.Opponents = {{Runner(), Ram()}};
    e.Spawn = {{{4500, 2500}, {4500, -1500}}};
    return e;
}
constexpr EncounterDef HallRoller() noexcept
{
    auto e = Yard("encounter.hall.old_roller");
    e.MoveCount = 2; e.Opponents[0] = OldRoller(); e.IdleTicks = 25; e.HitPushMm = 1500;
    auto& charge = e.Moves[0];
    charge = Move("move.roller.charge", CombatShape::Thrust, 70, 1, 90, 60, 36000);
    charge.Guardable = false; charge.ChargeMm = 16000; charge.ChargeMmPerTick = 160; charge.BrakeTicks = 40;
    charge.LeftAtARun = true; // so nobody pokes it to death out of breath
    charge.MinRangeMm = 2700; charge.AimLockTicks = 28; charge.OpensWeakPoint = charge.OpensOnlyOnMiss = true;
    charge.TellBells = 2; // the claws bite, then the tail drops: from here on it cannot turn
    e.Moves[1] = Move("move.roller.tail_lash", CombatShape::Burst, 48, 6, 40, 2360, 22000); // to 2.7 m, where the charge begins
    return e;
}
// Chosen here, not in the plan: plating of half (ridge) and a quarter (weir) makes the authored weak
// points the quick way to win and leaves plain striking a slow one. Two ridge openings, or one pawl.
// The pylon has one move: its three bells are one long tell. That is the needed exception to "never
// the same move three times". Both pylons keep quiet for the whole blind arc.
constexpr std::array<EncounterDef, 11> Encounters{{
    Coach("encounter.club.bout_easy", 48, false), Coach("encounter.club.bout_fair", 36, false),
    Coach("encounter.club.bout_sharp", 24, true), Ridge("encounter.tower.ridge_sentinel", false),
    Ridge("encounter.tower.ridge_pair", true), Weir("encounter.tower.weir_pylon", false),
    Weir("encounter.tower.weir_pair", true),
    HallRunner(), HallRam(), HallPair(), HallRoller()}};
}
std::int32_t CombatAngle(std::int32_t angle) noexcept
{
    const auto a = angle % 3600;
    return a < 0 ? a + 3600 : a;
}
CombatPoint CombatDirection(std::int32_t angle) noexcept
{
    angle = CombatAngle(angle);
    return {Sin(CombatAngle(angle + 900)), Sin(angle)};
}
std::int32_t CombatFacing(CombatPoint from, CombatPoint to) noexcept
{
    const auto x = static_cast<std::int64_t>(to.XMm) - from.XMm;
    const auto y = static_cast<std::int64_t>(to.YMm) - from.YMm;
    if (x == 0 && y == 0) return 0;
    const auto ax = x < 0 ? -x : x, ay = y < 0 ? -y : y;
    std::int32_t lo = 0, hi = 900;
    while (lo < hi)
    {
        const auto mid = (lo + hi) / 2;
        const auto d = CombatDirection(mid);
        if (ax * d.YMm < ay * d.XMm) lo = mid + 1; else hi = mid;
    }
    return CombatAngle(x >= 0 ? (y >= 0 ? lo : -lo) : (y >= 0 ? 1800 - lo : 1800 + lo));
}
bool CombatInArc(CombatPoint from, CombatPoint to, std::int32_t facing,
    std::int32_t width, std::int32_t reach) noexcept
{
    // Public helper also bounds arbitrary int32 points before squaring them.
    const auto x = static_cast<std::int64_t>(to.XMm) - from.XMm;
    const auto y = static_cast<std::int64_t>(to.YMm) - from.YMm;
    if (reach < 0 || reach > CombatArenaMm + CombatArenaMm || x < -reach || x > reach || y < -reach || y > reach) return false;
    if (x * x + y * y > static_cast<std::int64_t>(reach) * reach || width < 0) return false;
    if (width >= 3600 || (x == 0 && y == 0)) return true;
    const auto d = CombatDirection(facing), edge = CombatDirection(width / 2);
    const auto dot = x * d.XMm + y * d.YMm;
    const auto cross = x * d.YMm - y * d.XMm;
    const auto side = cross < 0 ? -cross : cross;
    return width <= 1800 ? dot >= 0 && side * edge.XMm <= dot * edge.YMm
                         : dot >= 0 || side * -edge.XMm >= -dot * edge.YMm;
}
const CombatMoveDef& PlayerCombatMove(std::size_t index) noexcept { return PlayerMoves[index < 4 ? index : 0]; }
const EncounterDef* FindEncounter(std::string_view id) noexcept
{
    for (const auto& e : Encounters) if (e.Id == id) return &e;
    return nullptr;
}
bool IsEncounterValid(const EncounterDef& e) noexcept
{
    if (e.Id.empty() || e.MoveCount < 1 || e.MoveCount > CombatMoveLimit || e.OpponentCount < 1 || e.OpponentCount > 2 ||
        e.OpponentResolveMilli < 1 || e.OpponentResolveMilli > CombatMeterMax || e.OpponentBalanceMilli < 1 ||
        e.OpponentBalanceMilli > CombatMeterMax || e.MaxTicks < 1 || e.MaxTicks > CombatLongestTicks ||
        e.TouchesToWin < 1 || e.TouchesToWin > 5 || e.LatchesToStandby < 1 || e.LatchesToStandby > 5 ||
        e.WeakTicks < 1 || e.WeakTicks > 500 || e.WeakWidthDeci < 1 || e.WeakWidthDeci > 3600 ||
        e.WeakOffsetDeci < -3600 || e.WeakOffsetDeci > 3600 || e.IdleTicks < 1 || e.IdleTicks > 500 ||
        e.WalkMmPerSecond < 0 || e.WalkMmPerSecond > 5000 || e.TurnDeciPerTick < 1 || e.TurnDeciPerTick > 1800 ||
        e.BlockerCount > CombatBlockerLimit || e.RingHalfMm < 1 || e.RingHalfMm > CombatArenaMm ||
        e.RingOutTicks < 1 || e.RingOutTicks > 500 || e.HitPushMm < 0 || e.HitPushMm > 3000 ||
        e.BlindTicks < 1 || e.BlindTicks > 500 ||
        e.SweepsPerBlind < 1 || e.SweepsPerBlind > 10 || e.ExitXMm < -CombatArenaMm || e.ExitXMm > CombatArenaMm ||
        e.ExitMinYMm < -CombatArenaMm || e.ExitMaxYMm > CombatArenaMm || e.ExitMinYMm > e.ExitMaxYMm ||
        (e.TouchBout && e.OpponentCount != 1)) return false;
    if (e.ArenaMin.XMm < -CombatArenaMm || e.ArenaMin.YMm < -CombatArenaMm ||
        e.ArenaMax.XMm > CombatArenaMm || e.ArenaMax.YMm > CombatArenaMm ||
        e.ArenaMin.XMm >= e.ArenaMax.XMm || e.ArenaMin.YMm >= e.ArenaMax.YMm ||
        e.PlatePermille < 1 || e.PlatePermille > 1000 ||
        e.PlayerStart.XMm < e.ArenaMin.XMm || e.PlayerStart.XMm > e.ArenaMax.XMm ||
        e.PlayerStart.YMm < e.ArenaMin.YMm || e.PlayerStart.YMm > e.ArenaMax.YMm ||
        e.NarrowsMinXMm < -CombatArenaMm || e.NarrowsMinXMm > CombatArenaMm) return false;
    for (std::size_t i = 0; i < e.BlockerCount; ++i)
    {
        const auto& b = e.Blockers[i];
        if (b.Shape > CombatBlockerShape::Square || b.RadiusMm < 1 || b.RadiusMm > 3000 ||
            b.Centre.XMm < e.ArenaMin.XMm || b.Centre.XMm > e.ArenaMax.XMm ||
            b.Centre.YMm < e.ArenaMin.YMm || b.Centre.YMm > e.ArenaMax.YMm) return false;
    }
    for (const auto p : e.Spawn) if (p.XMm < -CombatArenaMm || p.XMm > CombatArenaMm || p.YMm < -CombatArenaMm || p.YMm > CombatArenaMm) return false;
    for (const auto& o : e.Opponents)
        if (o.BodyMm < 100 || o.BodyMm > 1500 || o.ResolveMilli < 0 || o.ResolveMilli > CombatMeterMax || o.BalanceMilli < 0 ||
            o.BalanceMilli > CombatMeterMax || o.PlatePermille < 0 || o.PlatePermille > 1000 || o.WalkMmPerSecond < -1 ||
            o.WalkMmPerSecond > 5000 || o.TurnDeciPerTick < 0 || o.TurnDeciPerTick > 1800 || o.Latches < 0 || o.Latches > 5 ||
            o.WeakTicks < 0 || o.WeakTicks > 500 || o.WeakWidthDeci < 0 || o.WeakWidthDeci > 3600 || o.WeakOffsetDeci < -3600 ||
            o.WeakOffsetDeci > 3600 || o.HeavyLatches < 1 || o.HeavyLatches > 5 || o.StandoffMm < 0 || o.StandoffMm > CombatArenaMm ||
            o.PatienceTicks < 1 || o.PatienceTicks > 149 || o.IdleSpreadTicks < 0 || o.IdleSpreadTicks > 200 || o.WedgeNoseMm < 0 || o.WedgeNoseMm > 3000 || o.WedgedTicks < 1 ||
            o.WedgedTicks > 500 || o.LateLatches < 0 || o.LateLatches > 5 || o.LateTellPermille < 250 || o.LateTellPermille > 1000) return false;
    for (std::size_t i = 0; i < e.OpponentCount; ++i)
    {
        const auto inset = e.Opponents[i].BodyMm - CombatBodyMm;
        const auto own = e.Opponents[i].MoveMask & ((1u << e.MoveCount) - 1u);
        if (own == 0 || (inset > 0 && (e.Spawn[i].XMm < e.ArenaMin.XMm + inset || e.Spawn[i].XMm > e.ArenaMax.XMm - inset ||
            e.Spawn[i].YMm < e.ArenaMin.YMm + inset || e.Spawn[i].YMm > e.ArenaMax.YMm - inset))) return false;
    }
    for (std::size_t i = 0; i < e.MoveCount; ++i)
    {
        const auto& m = e.Moves[i];
        if (m.Id.empty() || m.Shape > CombatShape::Burst || m.TellTicks < 24 || m.TellTicks > 500 ||
            m.ActiveTicks < 1 || m.ActiveTicks > 100 || m.RecoveryTicks < 1 || m.RecoveryTicks > 500 ||
            m.ReachMm < 1 || m.ReachMm > CombatArenaMm || m.DamageMilli < 0 || m.DamageMilli > CombatMeterMax ||
            m.StaminaMilli < 0 || m.StaminaMilli > CombatMeterMax ||
            m.LungeMm < 0 || m.LungeMm > 3000 ||
            m.SweepStartDeci < -1800 || m.SweepEndDeci > 1800 || m.SweepStartDeci > m.SweepEndDeci ||
            m.HalfWidthDeci < 0 || m.HalfWidthDeci > 900 || m.LineHalfWidthMm < 1 || m.LineHalfWidthMm > 2000 ||
            m.TellBells < 1 || m.TellBells > 3 || m.MinRangeMm < 0 || m.MinRangeMm > CombatArenaMm ||
            m.AimLockTicks < CombatAimLockTicks || m.AimLockTicks > m.TellTicks || m.ChargeMm < 0 || m.ChargeMm > 2 * CombatArenaMm ||
            m.ChargeMmPerTick < 20 || m.ChargeMmPerTick > 250 || m.BrakeTicks < 0 || m.BrakeTicks > 100 ||
            (m.ChargeMm > 0 && (e.FixedInPlace || e.TouchBout || m.Feint || m.ReachMm < m.ChargeMmPerTick / 4 + 10))) return false;
        for (std::size_t j = 0; j < i; ++j) if (m.Id == e.Moves[j].Id) return false;
    }
    return true;
}
} // namespace PerfectWorld
