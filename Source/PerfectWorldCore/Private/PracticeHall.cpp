#include "PracticeHall.h"

#include "CombatInternal.h"

#include <algorithm>

namespace PerfectWorld
{
namespace
{
constexpr std::array<std::string_view, HallStageCount> StageIds{{
    "encounter.hall.chalk_runner", "encounter.hall.slate_ram", "encounter.hall.runner_and_ram", "encounter.hall.old_roller"}};

static_assert(HallLimitTicks < CombatLongestTicks, "the bell rings before a fight would start over by itself");

void BeginBreak(HallRun& run) noexcept
{
    run.BreakTicks = HallBreakTicks;
    run.LayTicks = run.WedgeRest = run.LampRest = 0;
}
/** The next fight rises in the half of the yard where the player is not. */
bool BeginStage(HallRun& run, const CombatInput& body) noexcept
{
    const auto* found = FindEncounter(HallEncounterId(run.Stage));
    if (found == nullptr) return false;
    auto d = *found;
    d.PlayerStart = {std::clamp(body.XMm, d.ArenaMin.XMm, d.ArenaMax.XMm), std::clamp(body.YMm, d.ArenaMin.YMm, d.ArenaMax.YMm)};
    if (d.PlayerStart.XMm > 0) for (auto& at : d.Spawn) at.XMm = -at.XMm;
    const auto seed = run.Seed + 0x9e3779b97f4a7c15ull * (run.Tries + 1ull);
    const auto shift = static_cast<std::int32_t>((seed >> 40) % 2001) - 1000; // never quite the same place twice
    for (auto& at : d.Spawn) at.YMm += shift;
    run.Fight = StartCombat(d, run.Envelope, seed);
    ++run.Tries;
    return run.Fight.ValidDefinition;
}
void End(HallRun& run, HallOutcome outcome, HallEvents& out) noexcept
{
    run.Outcome = outcome; run.BreakTicks = 0; run.LayTicks = 0; out.Ended = true;
}
/** The lamp and the wedge. Called after the fight's own tick, which clears the events. */
void UseTools(HallRun& run, const HallInput& in, HallEvents& out) noexcept
{
    auto& f = run.Fight;
    const auto& p = f.Fighters[0];
    const auto struck = p.Phase == CombatPhase::Stagger || f.PushTicksLeft > 0;
    if (run.LayTicks > 0)
    {
        if (struck) { run.LayTicks = 0; return; } // knocked over with the wedge still in the hand
        if (--run.LayTicks > 0) return;
        out.WedgeLaid = LayCombatWedge(f, p.Position);
        if (out.WedgeLaid) run.WedgeRest = HallWedgeRestTicks;
        return;
    }
    if (struck || p.Phase != CombatPhase::Idle || p.PhaseTick < p.PhaseLength - 1) return;
    if (in.Wedge && run.WedgeRest == 0) { run.LayTicks = HallWedgeLayTicks; f.Fighters[0].Guarding = false; return; }
    if (!in.Lamp || run.LampRest != 0) return;
    run.LampRest = HallLampRestTicks; out.LampLit = true;
    for (std::size_t i = 1; i <= f.Definition.OpponentCount; ++i)
        if (CombatInArc(p.Position, f.Fighters[i].Position, p.FacingDeci, HallLampWidthDeci, HallLampReachMm) &&
            CombatInArc(f.Fighters[i].Position, p.Position, f.Fighters[i].FacingDeci, 1200, HallLampReachMm))
            BlindCombatOpponent(f, i, out.Combat); // a light from behind blinds nobody
}
} // namespace

std::string_view HallEncounterId(HallStage stage) noexcept
{
    const auto index = static_cast<std::size_t>(stage);
    return index < HallStageCount ? StageIds[index] : std::string_view{};
}
HallRun StartHall(HallWay way, const CombatEnvelope& envelope, std::uint64_t seed) noexcept
{
    HallRun run;
    if (way > HallWay::Lamp) return run;
    run.Way = way; run.Envelope = envelope; run.Seed = seed; run.Digest = 14695981039346656037ull;
    run.Outcome = HallOutcome::Running;
    BeginBreak(run);
    return run;
}
bool ChooseHallWay(HallRun& run, HallWay way) noexcept
{
    if (run.Outcome != HallOutcome::Running || run.BreakTicks == 0 || way > HallWay::Lamp) return false;
    run.Way = way;
    return true;
}
void StepHall(HallRun& run, const HallInput& in, HallEvents& out) noexcept
{
    out = {};
    if (run.Outcome != HallOutcome::Running) return;
    if (run.BreakTicks > 0)
    {
        if (--run.BreakTicks > 0) return;
        if (!BeginStage(run, in.Body)) { End(run, HallOutcome::Invalid, out); return; }
        out.StageBegan = true;
        return;
    }
    auto body = in.Body;
    const auto lamp = run.Way == HallWay::Lamp;
    if (lamp) body.Light = body.Heavy = false; // there is no stick in the hand
    if (run.LayTicks > 0) body.Guard = body.Dodge = false;
    if (run.WedgeRest > 0) --run.WedgeRest;
    if (run.LampRest > 0) --run.LampRest;

    auto& f = run.Fight;
    const auto hits = f.Metrics.HitsTaken, landed = f.Metrics.HitsLanded;
    const auto resets = f.Resets;
    StepCombat(f, body, out.Combat);
    ++run.FightTicks;
    if (f.Resets == resets) { run.HitsTaken += f.Metrics.HitsTaken - hits; run.HitsLanded += f.Metrics.HitsLanded - landed; }
    if (lamp && f.Outcome == CombatOutcome::Running) UseTools(run, in, out);

    if (f.Outcome == CombatOutcome::Running)
    {
        if (run.FightTicks >= HallLimitTicks) End(run, HallOutcome::BellRang, out);
        return;
    }
    CombatInternal::HashNumber(run.Digest, static_cast<std::uint64_t>(run.Way));
    CombatInternal::HashNumber(run.Digest, f.InputDigest);
    if (f.Outcome == CombatOutcome::Lost)
    {
        out.Fell = true; ++run.Falls; run.FellLast = true;
        if (run.Falls >= HallFallLimit) { End(run, HallOutcome::FellOut, out); return; }
    }
    else
    {
        out.StageCleared = true; ++run.StagesCleared; run.FellLast = false;
        if (run.Stage == HallStage::Roller) { End(run, HallOutcome::Cleared, out); return; }
        run.Stage = static_cast<HallStage>(static_cast<std::uint8_t>(run.Stage) + 1);
    }
    if (run.FightTicks >= HallLimitTicks) { End(run, HallOutcome::BellRang, out); return; }
    BeginBreak(run);
}
bool IsHallFighting(const HallRun& run) noexcept { return run.Outcome == HallOutcome::Running && run.BreakTicks == 0; }
PlayerMotion HallMotion(const HallRun& run) noexcept
{
    if (!IsHallFighting(run)) return {};
    auto motion = run.Fight.Motion;
    if (run.LayTicks > 0) motion.WalkingPermille = 0;
    return motion;
}
HallScore HallScoreOf(const HallRun& run) noexcept
{
    HallScore s;
    const auto stages = std::clamp(run.StagesCleared, 0, static_cast<std::int32_t>(HallStageCount));
    for (std::int32_t i = 0; i < stages; ++i) s.Objective += HallObjectivePoints[static_cast<std::size_t>(i)];
    // Standing still is not control: it counts for the fights that were finished.
    const auto lost = std::min(HallControlPoints, run.Falls * HallFallCost + run.HitsTaken * HallHitCost);
    s.Control = (HallControlPoints - lost) * stages / static_cast<std::int32_t>(HallStageCount);
    if (run.Outcome == HallOutcome::Cleared)
    {
        s.Team = HallSoloTeamPoints;
        const auto late = std::clamp(run.FightTicks, HallParTicks, HallLimitTicks) - HallParTicks;
        s.Time = HallTimePoints - static_cast<std::int32_t>(static_cast<std::uint64_t>(HallTimePoints) * late / (HallLimitTicks - HallParTicks));
    }
    s.Total = s.Objective + s.Team + s.Control + s.Time;
    return s;
}
bool IsHallValid(const HallRun& run) noexcept
{
    const auto cleared = run.Outcome == HallOutcome::Cleared;
    if (run.Outcome > HallOutcome::BellRang || run.Way > HallWay::Lamp || run.Stage > HallStage::Roller ||
        run.StagesCleared != static_cast<std::int32_t>(run.Stage) + (cleared ? 1 : 0) || run.BreakTicks > HallBreakTicks ||
        run.FightTicks > HallLimitTicks || run.Falls < 0 || run.Falls > HallFallLimit ||
        (run.Falls == HallFallLimit) != (run.Outcome == HallOutcome::FellOut) || run.HitsTaken < 0 || run.HitsLanded < 0 ||
        run.LayTicks < 0 || run.LayTicks > HallWedgeLayTicks || run.WedgeRest < 0 || run.WedgeRest > HallWedgeRestTicks ||
        run.LampRest < 0 || run.LampRest > HallLampRestTicks) return false;
    const auto total = HallScoreOf(run).Total;
    return total >= 0 && total <= 1000 && (!IsHallFighting(run) || IsCombatValid(run.Fight));
}
} // namespace PerfectWorld
