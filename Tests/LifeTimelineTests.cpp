#include "LifeTimeline.h"

#include "AwakeningInputs.h"
#include "CountdownContent.h"
#include "P2CTestSupport.h"
#include "SaveSlotSummary.h"
#include "WorldExamSittings.h"

#include <chrono>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <map>
#include <optional>
#include <string>
#include <vector>

// SP-2. std::chrono is the second opinion on every date: the core's own calendar never checks itself here.
using namespace PerfectWorld;

namespace
{
namespace ch = std::chrono;
int SP2Checks = 0;

void SP2Check(bool condition, std::string_view message)
{
    ++SP2Checks;
    if (!condition)
    {
        std::cerr << "SP2 failure: " << message << '\n';
        std::exit(1);
    }
}

ch::sys_days SP2Day(int year, unsigned month, unsigned day)
{
    return ch::sys_days{ch::year{year} / ch::month{month} / ch::day{day}};
}

/** Minutes since Monday 2 June 2042 06:00, worked out by std::chrono. */
GameInstant SP2Instant(ch::sys_days day, int hour, int minute = 0)
{
    return static_cast<GameInstant>((day - SP2Day(2042, 6, 2)).count()) * 1440 + (hour - 6) * 60 + minute;
}

/** Whole years by comparing (month, day), independent of AgeOnInstant. */
int SP2Age(const DateOfBirth& birth, ch::sys_days on)
{
    const ch::year_month_day at{on};
    const int monthDay = static_cast<int>(unsigned(at.month()) * 100 + unsigned(at.day()));
    return int(at.year()) - birth.Year - (birth.Month * 100 + birth.Day > monthDay ? 1 : 0);
}

DateOfBirth SP2Birth(ch::sys_days day)
{
    const ch::year_month_day at{day};
    return {int(at.year()), static_cast<std::int32_t>(unsigned(at.month())), static_cast<std::int32_t>(unsigned(at.day()))};
}

std::vector<DateOfBirth> SP2AllowedBirths()
{
    std::vector<DateOfBirth> out;
    for (auto day = SP2Day(2025, 1, 1); day <= SP2Day(2026, 12, 31); day += ch::days{1})
        if (DescribeDateOfBirthProblem(SP2Birth(day)).empty())
            out.push_back(SP2Birth(day));
    return out;
}

void SP2Records()
{
    SP2Check(LifeTimelineUnified2043Id == "timeline.unified_2043" && LifeTimelineUnified2044Id == "timeline.unified_2044",
             "the two IDs are permanent");
    const auto all = AllLifeTimelines();
    SP2Check(all.size() == 2 && all[0].Id == LifeTimelineUnified2043Id && all[1].Id == LifeTimelineUnified2044Id, "both records");
    SP2Check(FindLifeTimeline(LifeTimelineUnified2043Id) == &all[0] && FindLifeTimeline(LifeTimelineUnified2044Id) == &all[1],
             "each record is found by its ID");
    SP2Check(!all[0].Provisional, "2043 is settled for ever");
    SP2Check(all[1].Provisional, "2044 is provisional until D1 is answered");

    SP2Check(LifeTimelineForWorldSave(std::nullopt) == &all[0], "a save without a timeline lives in 2043");
    SP2Check(LifeTimelineForWorldSave(LifeTimelineUnified2043Id) == &all[0], "a save may name 2043");
    SP2Check(LifeTimelineForWorldSave(LifeTimelineUnified2044Id) == &all[1], "a save may name 2044");
    for (const std::string_view bad : {"", "timeline.unified_2045", "timeline.unified_204", "Timeline.unified_2043", "timeline.unified_2043 "})
        SP2Check(FindLifeTimeline(bad) == nullptr && LifeTimelineForWorldSave(bad) == nullptr, "a damaged ID is refused, not guessed");
}

void SP2Weekdays()
{
    for (auto day = SP2Day(2042, 1, 1); day <= SP2Day(2046, 12, 31); day += ch::days{1})
    {
        const DateOfBirth d = SP2Birth(day);
        const GameInstant at = GameClock::FromCalendar(d.Year, d.Month, d.Day, 9, 0);
        SP2Check(at == SP2Instant(day, 9), "the core counts the same days as std::chrono");
        SP2Check(static_cast<unsigned>(GameClock::ToCalendar(at).DayOfWeek) == ch::weekday{day}.c_encoding(), "every weekday 2042 to 2046");
    }

    for (int year = 2036; year <= 2100; ++year)
        for (unsigned month = 1; month <= 12; ++month)
            for (unsigned weekday = 0; weekday < 7; ++weekday)
                for (unsigned nth = 1; nth <= 5; ++nth)
                {
                    const auto named = ch::year{year} / ch::month{month} / ch::weekday{weekday}[nth];
                    const auto got = NthWeekdayOfMonth(year, static_cast<std::int32_t>(month), static_cast<Weekday>(weekday),
                                                       static_cast<std::int32_t>(nth));
                    SP2Check(got.has_value() == named.ok(), "a fifth weekday exists only when the calendar has one");
                    SP2Check(!got || SP2Day(year, month, static_cast<unsigned>(*got)) == ch::sys_days{named}, "nth weekday of a month");
                }
    SP2Check(!NthWeekdayOfMonth(2044, 0, Weekday::Friday, 2) && !NthWeekdayOfMonth(2044, 13, Weekday::Friday, 2) &&
                 !NthWeekdayOfMonth(2044, 6, Weekday::Friday, 0) && !NthWeekdayOfMonth(2044, 6, Weekday::Friday, 6) &&
                 !NthWeekdayOfMonth(2044, 6, static_cast<Weekday>(7), 2) && !NthWeekdayOfMonth(0, 6, Weekday::Friday, 2) &&
                 !NthWeekdayOfMonth(10000, 6, Weekday::Friday, 2),
             "senseless questions have no answer");
}

/** The 2043 record equals the constants the game runs on today. */
void SP2MatchesTodaysCode(const LifeTimeline& t, const char* contentRoot)
{
    const AwakeningState today;
    SP2Check(LifeFirstAwakeningAt(t) == today.AppointmentAt && LifeSittingAt(t, 0) == today.ExaminationAt, "AwakeningState defaults");
    SP2Check(LifeCountdownStartAt(t) == CountdownStartInstant() && LifeSittingAt(t, 0) == CountdownEndInstant(), "the countdown's ends");
    SP2Check(t.FirstYear == P409FirstSittingYear && t.ExaminationAgeLimit == P409AgeLimitYears && LifeLastSitting(t) == P409MaxSitting,
             "the sitting constants");
    SP2Check(t.DaysToExamination == CountdownDays && t.DaysToExamination == CalendarAwakeningToExamDays, "ten days");
    for (std::uint32_t k = 0; k <= 120; ++k)
        SP2Check(LifeSittingAt(t, k) == P409SittingAt(k), "every sitting");
    SP2Check(LifeSittingAt(t, std::numeric_limits<std::uint32_t>::max()) == P409SittingAt(std::numeric_limits<std::uint32_t>::max()),
             "an absurd sitting index");
    for (auto day = SP2Day(2020, 1, 1); day <= SP2Day(2030, 12, 31); day += ch::days{1})
    {
        const DateOfBirth birth = SP2Birth(day);
        for (std::uint32_t k = 0; k <= 6; ++k)
            SP2Check(LifeSittingAllowsAge(t, k, birth) == P409SittingAllowsAge(k, &birth), "the age limit of every sitting");
        SP2Check(LifeRegisterLists(t, birth, false, 2043) && !LifeRegisterLists(t, birth, true, 2043), "2043 has no register rule");
    }

    SP2Check(LifeFirstAwakeningAt(t) == SP2Instant(SP2Day(2043, 1, 23), 9), "Friday 23 January 2043 09:00");
    SP2Check(LifeSittingAt(t, 0) == SP2Instant(SP2Day(2043, 2, 2), 6), "Monday 2 February 2043 06:00");
    for (std::int32_t year = 2036; year <= 2060; ++year)
        SP2Check(LifeAwakeningAt(t, year).has_value() == (year == 2043) && LifeRegisterLists(t, {2026, 1, 1}, false, year) == (year == 2043),
                 "the 2043 timeline has one Awakening");
    SP2Check(LifeAwakeningAt(t, 2043) == LifeFirstAwakeningAt(t), "and it is that one");

    const P2CFixture content(contentRoot);
    const auto* calendar = content.Calendars.FindById("calendar.nabapara_2042_43");
    SP2Check(calendar != nullptr, "the 2042-43 calendar");
    const auto dayOf = [](GameInstant at) { return GameClock::DayNumber(at) - GameClock::DayNumber(0); };
    SP2Check(dayOf(LifeFirstAwakeningAt(t)) == calendar->AwakeningDay && dayOf(LifeSittingAt(t, 0)) == calendar->ExaminationDay,
             "the 2043 calendar content holds the same days");
}

void SP2Dates2044(const LifeTimeline& t, const LifeTimeline& old)
{
    struct SP2Year
    {
        int Year;
        unsigned Awakening;
        unsigned Examination;
    };
    for (const SP2Year& row : {SP2Year{2042, 13, 23}, {2043, 12, 22}, {2044, 10, 20}, {2045, 9, 19}, {2046, 8, 18}})
    {
        const auto awakening = SP2Day(row.Year, 6, row.Awakening);
        SP2Check(ch::weekday{awakening} == ch::Friday && ch::weekday{SP2Day(row.Year, 6, row.Examination)} == ch::Monday, "Friday and Monday");
        SP2Check(LifeAwakeningAt(t, row.Year) == SP2Instant(awakening, 9), "the document's Awakening Days");
        if (row.Year >= 2044)
            SP2Check(LifeSittingAt(t, static_cast<std::uint32_t>(row.Year - 2044)) == SP2Instant(SP2Day(row.Year, 6, row.Examination), 6),
                     "the document's examination days");
    }
    for (int year = 2036; year <= 2100; ++year)
        SP2Check(LifeAwakeningAt(t, year) == SP2Instant(ch::sys_days{ch::year{year} / ch::June / ch::Friday[2]}, 9),
                 "always the second Friday of June");
    SP2Check(!LifeAwakeningAt(t, 0) && !LifeAwakeningAt(t, 10000) && !LifeAwakeningAt(t, std::numeric_limits<std::int32_t>::max()) &&
                 !LifeAwakeningAt(t, std::numeric_limits<std::int32_t>::min()),
             "years outside the calendar have no Awakening");
    SP2Check(LifeFirstAwakeningAt(t) == LifeAwakeningAt(t, 2044), "the first is in 2044");
    SP2Check(LifeCountdownStartAt(t) == SP2Instant(SP2Day(2044, 6, 10), 18), "the ten days open that evening");

    const GameInstant shift = 504 * MinutesPerDay;
    SP2Check(LifeFirstAwakeningAt(t) - LifeFirstAwakeningAt(old) == shift && LifeCountdownStartAt(t) - LifeCountdownStartAt(old) == shift &&
                 LifeSittingAt(t, 0) - LifeSittingAt(old, 0) == shift,
             "Awakening, countdown and examination all move by exactly 504 days");
    SP2Check(504 % 7 == 0, "which is 72 whole weeks, so every weekday stays");
}

std::map<int, int> SP2AgeCounts(const std::vector<DateOfBirth>& births, GameInstant at, ch::sys_days day)
{
    std::map<int, int> out;
    for (const DateOfBirth& birth : births)
    {
        const auto age = static_cast<int>(AgeOnInstant(birth, at));
        SP2Check(age == SP2Age(birth, day), "the core's age equals the separate count");
        ++out[age];
    }
    return out;
}

void SP2Ages(const LifeTimeline& old, const LifeTimeline& t)
{
    const auto births = SP2AllowedBirths();
    using Counts = std::map<int, int>;
    SP2Check(births.size() == 365 && births.front() == EarliestDateOfBirth && births.back() == LatestDateOfBirth, "365 allowed births");
    SP2Check(SP2AgeCounts(births, LifeFirstAwakeningAt(old), SP2Day(2043, 1, 23)) == Counts{{16, 130}, {17, 235}}, "ages on 23 January 2043");
    SP2Check(SP2AgeCounts(births, *LifeAwakeningAt(t, 2042), SP2Day(2042, 6, 13)) == Counts{{16, 354}, {17, 11}}, "ages on 13 June 2042");
    SP2Check(SP2AgeCounts(births, *LifeAwakeningAt(t, 2043), SP2Day(2043, 6, 12)) == Counts{{17, 355}, {18, 10}}, "ages on 12 June 2043");
    SP2Check(SP2AgeCounts(births, LifeFirstAwakeningAt(t), SP2Day(2044, 6, 10)) == Counts{{18, 357}, {19, 8}}, "ages on 10 June 2044");
    SP2Check(SP2AgeCounts(births, *LifeAwakeningAt(t, 2045), SP2Day(2045, 6, 9)) == Counts{{19, 358}, {20, 7}}, "ages on 9 June 2045");
    SP2Check(SP2AgeCounts(births, *LifeAwakeningAt(t, 2046), SP2Day(2046, 6, 8)) == Counts{{20, 359}, {21, 6}}, "ages on 8 June 2046");

    const auto allowed = [&births](const LifeTimeline& timeline, std::uint32_t sitting) {
        return std::count_if(births.begin(), births.end(), [&](const auto& b) { return LifeSittingAllowsAge(timeline, sitting, b); });
    };
    SP2Check(LifeLastSitting(t) == 2 && t.FirstYear + 2 == 2046, "the last possible sitting is 2046");
    SP2Check(allowed(t, 0) == 365 && allowed(t, 1) == 365 && allowed(t, 2) == 349 && allowed(t, 3) == 0, "who may sit in 2044 to 2047");
    SP2Check(SP2AgeCounts(births, LifeSittingAt(t, 3), SP2Day(2047, 6, 24)).begin()->first == 21, "in 2047 everybody is over twenty");
    SP2Check(LifeLastSitting(old) == 4 && allowed(old, 0) == 365 && allowed(old, 4) == 120 && allowed(old, 5) == 0, "2043's last sitting is 2047");
    SP2Check(!LifeSittingAllowsAge(t, 0, {2026, 2, 30}) && !LifeSittingAllowsAge(t, std::numeric_limits<std::uint32_t>::max(), births.back()),
             "no sitting for a date that does not exist or an absurd index");

    for (const DateOfBirth& birth : births)
    {
        SP2Check(!LifeRegisterLists(t, birth, false, 2042) && !LifeRegisterLists(t, birth, false, 2043), "no player is listed early");
        SP2Check(LifeRegisterLists(t, birth, false, 2044), "every player is on the 2044 register");
        SP2Check(!LifeRegisterLists(t, birth, true, 2044) && !LifeRegisterLists(t, birth, true, 2045), "nobody awakens twice");
        SP2Check(LifeRegisterLists(t, birth, false, 2045) && LifeRegisterLists(t, birth, false, 2046), "whoever was missed stays on the list");
    }
}

void SP2Register(const LifeTimeline& t)
{
    SP2Check(LifeRegisterLists(t, {2026, 6, 2}, false, 2044), "eighteen on 2 June itself is listed");
    for (const DateOfBirth late : {DateOfBirth{2026, 6, 3}, {2026, 6, 9}, {2026, 6, 10}, {2026, 6, 11}, {2026, 12, 31}})
        SP2Check(!LifeRegisterLists(t, late, false, 2044) && LifeRegisterLists(t, late, false, 2045),
                 "eighteen after 2 June waits a year, even with a birthday on Awakening Day");
    SP2Check(!LifeRegisterLists(t, {2028, 2, 29}, false, 2045) && LifeRegisterLists(t, {2028, 2, 29}, false, 2046), "a leap-day birth");
    SP2Check(LifeRegisterLists(t, {1990, 1, 1}, false, 2044), "the register has no upper age");
    SP2Check(!LifeRegisterLists(t, {2026, 2, 29}, false, 2044) && !LifeRegisterLists(t, {2026, 13, 1}, false, 2044) &&
                 !LifeRegisterLists(t, {2050, 1, 1}, false, 2044) && !LifeRegisterLists(t, {2020, 1, 1}, false, 0),
             "impossible, unborn and yearless are not listed");
    for (auto day = SP2Day(2020, 1, 1); day <= SP2Day(2030, 12, 31); day += ch::days{1})
        for (int year = 2042; year <= 2046; ++year)
            SP2Check(LifeRegisterLists(t, SP2Birth(day), false, year) == (SP2Age(SP2Birth(day), SP2Day(year, 6, 2)) >= 18),
                     "the register equals the separate count for every birth from 2020 to 2030");
}
} // namespace

int main(int argc, char** argv)
{
    SP2Check(argc == 2, "content root argument");
    SP2Records();
    const LifeTimeline& old = AllLifeTimelines()[0];
    const LifeTimeline& next = AllLifeTimelines()[1];
    SP2Weekdays();
    SP2MatchesTodaysCode(old, argv[1]);
    SP2Dates2044(next, old);
    SP2Ages(old, next);
    SP2Register(next);
    std::cout << "SP2 life timeline passed: " << SP2Checks << " checks\n";
}
