#include "LifeTimeline.h"

#include "SaveSlotSummary.h"

#include <algorithm>
#include <array>

namespace PerfectWorld
{
namespace
{
constexpr std::array<LifeTimeline, 2> SP2Timelines{{
    // FROZEN. Every existing world save lives by these dates, and its save rules check them exactly.
    {
        .Id = LifeTimelineUnified2043Id,
        .Provisional = false,
        .FirstYear = 2043,
        .AwakensEveryYear = false,
        .AwakeningMonth = 1,
        .AwakeningDay = 23,
        .AwakeningHour = 9,
        .CountdownHour = 18,
        .DaysToExamination = 10, // 2 February, in every year
        .ExaminationHour = 6,
        .ExaminationAgeLimit = 20,
        .RegisterAge = 0,
    },
    // PROVISIONAL until the owner answers D1. This is the only place that holds the 2044 dates; when they are settled,
    // change them here and in Tests/LifeTimelineTests.cpp, then clear Provisional. After a save has named this timeline
    // the record is as frozen as the one above.
    {
        .Id = LifeTimelineUnified2044Id,
        .Provisional = true,
        .FirstYear = 2044,
        .AwakensEveryYear = true,
        .AwakeningMonth = 6,
        .AwakeningDay = 0, // by weekday: the second Friday
        .AwakeningWeekday = Weekday::Friday,
        .AwakeningNth = 2,
        .AwakeningHour = 9,
        .CountdownHour = 18,
        .DaysToExamination = 10,
        .ExaminationHour = 6,
        .ExaminationAgeLimit = 20,
        .RegisterAge = 18,
        .RegisterMonth = 6,
        .RegisterDay = 2,
    },
}};

constexpr std::uint32_t SP2SittingIndexCap = 100;

/** 00:00 on the day the Awakening rule gives in `year`, whether or not this timeline awakens anybody then. */
GameInstant SP2RuleDay(const LifeTimeline& timeline, std::int32_t year) noexcept
{
    const std::int32_t day = timeline.AwakeningDay != 0
        ? timeline.AwakeningDay
        : NthWeekdayOfMonth(year, timeline.AwakeningMonth, timeline.AwakeningWeekday, timeline.AwakeningNth).value_or(1);
    return GameClock::FromCalendar(year, timeline.AwakeningMonth, day, 0, 0);
}

bool SP2AgeFits(const LifeTimeline& timeline, std::uint32_t sitting, const DateOfBirth& birth) noexcept
{
    return AgeOnInstant(birth, LifeSittingAt(timeline, sitting)) <= timeline.ExaminationAgeLimit;
}
} // namespace

std::span<const LifeTimeline> AllLifeTimelines() noexcept
{
    return SP2Timelines;
}

const LifeTimeline* FindLifeTimeline(std::string_view id) noexcept
{
    const auto found = std::find_if(SP2Timelines.begin(), SP2Timelines.end(), [id](const LifeTimeline& t) { return t.Id == id; });
    return found != SP2Timelines.end() ? &*found : nullptr;
}

const LifeTimeline* LifeTimelineForWorldSave(std::optional<std::string_view> field) noexcept
{
    return FindLifeTimeline(field.value_or(LifeTimelineUnified2043Id));
}

std::optional<std::int32_t> NthWeekdayOfMonth(std::int32_t year, std::int32_t month, Weekday weekday, std::int32_t nth) noexcept
{
    const auto wanted = static_cast<std::int32_t>(weekday);
    if (year < 1 || year > 9999 || !IsValidCivilDate(year, month, 1) || wanted < 0 || wanted > 6 || nth < 1 || nth > 5)
        return std::nullopt;
    const auto first = static_cast<std::int32_t>(GameClock::ToCalendar(GameClock::FromCalendar(year, month, 1, 0, 0)).DayOfWeek);
    const std::int32_t day = 1 + (wanted - first + 7) % 7 + 7 * (nth - 1);
    if (!IsValidCivilDate(year, month, day))
        return std::nullopt;
    return day;
}

std::optional<GameInstant> LifeAwakeningAt(const LifeTimeline& timeline, std::int32_t year) noexcept
{
    if (year < 1 || year > 9999 || (!timeline.AwakensEveryYear && year != timeline.FirstYear))
        return std::nullopt;
    return SP2RuleDay(timeline, year) + timeline.AwakeningHour * MinutesPerHour;
}

GameInstant LifeFirstAwakeningAt(const LifeTimeline& timeline) noexcept
{
    return SP2RuleDay(timeline, timeline.FirstYear) + timeline.AwakeningHour * MinutesPerHour;
}

GameInstant LifeCountdownStartAt(const LifeTimeline& timeline) noexcept
{
    return SP2RuleDay(timeline, timeline.FirstYear) + timeline.CountdownHour * MinutesPerHour;
}

GameInstant LifeSittingAt(const LifeTimeline& timeline, std::uint32_t sitting) noexcept
{
    const std::int32_t year = timeline.FirstYear + static_cast<std::int32_t>(std::min(sitting, SP2SittingIndexCap));
    return SP2RuleDay(timeline, year) + timeline.DaysToExamination * MinutesPerDay + timeline.ExaminationHour * MinutesPerHour;
}

std::uint32_t LifeLastSitting(const LifeTimeline& timeline) noexcept
{
    // The youngest legal player is the last one still under the limit.
    std::uint32_t last = 0;
    while (last < SP2SittingIndexCap && SP2AgeFits(timeline, last + 1, LatestDateOfBirth))
        ++last;
    return last;
}

bool LifeSittingAllowsAge(const LifeTimeline& timeline, std::uint32_t sitting, const DateOfBirth& birth) noexcept
{
    return IsValidCivilDate(birth.Year, birth.Month, birth.Day) && sitting <= LifeLastSitting(timeline) &&
           SP2AgeFits(timeline, sitting, birth);
}

bool LifeRegisterLists(const LifeTimeline& timeline, const DateOfBirth& birth, bool alreadyAwakened, std::int32_t year) noexcept
{
    if (alreadyAwakened || !IsValidCivilDate(birth.Year, birth.Month, birth.Day) || !LifeAwakeningAt(timeline, year))
        return false;
    if (timeline.RegisterAge == 0)
        return true;
    return AgeOnInstant(birth, GameClock::FromCalendar(year, timeline.RegisterMonth, timeline.RegisterDay, 0, 0)) >=
           timeline.RegisterAge;
}
} // namespace PerfectWorld
