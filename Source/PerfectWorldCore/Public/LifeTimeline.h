#pragma once

#include "CreationIdentity.h"
#include "GameClock.h"

#include <cstdint>
#include <optional>
#include <span>
#include <string_view>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * SP-2 (step A2): the timeline of a life (Docs/STORY_AND_AWAKENING.md sections 2.2 and 6.1).
 *
 * A life follows one timeline for good. It says when that life's Awakening and national examination fall and who is on a
 * year's register. Both IDs stay valid permanently, because saves will name them.
 *
 *   timeline.unified_2043  Awakening Fri 23 Jan 2043 09:00, examination Mon 2 Feb 2043 06:00 and then each 2 February, no
 *                          register rule. Every world save written so far, for ever. Its values may never change.
 *   timeline.unified_2044  Awakening on the second Friday of June 09:00 (first 10 June 2044), examination ten days later
 *                          at 06:00, register of everyone 18 by 2 June. PROVISIONAL until the owner answers D1
 *                          (Docs/STORY_POWERS_ORDERS.md section 2). All its numbers stand in one table, in LifeTimeline.cpp.
 *
 * Nothing in the game asks this file yet: SP-10 moves the rules over, SP-11 saves the ID, SP-17 gives it to new lives.
 * Until then every life, a new one included, runs on the 2043 constants in AwakeningInputs.h, CountdownContent.cpp and
 * WorldExamSittings.cpp. The tests prove that the 2043 record equals them.
 *
 * Pure functions of a record, integers only. No content, no saved state.
 */
inline constexpr std::string_view LifeTimelineUnified2043Id = "timeline.unified_2043";
inline constexpr std::string_view LifeTimelineUnified2044Id = "timeline.unified_2044";

struct LifeTimeline
{
    std::string_view Id;
    /** The dates still wait for an owner decision and may move. Never true for a timeline that any save has used. */
    bool Provisional = false;

    /** The year of the first Awakening and of sitting 0. */
    std::int32_t FirstYear = 0;
    /** False: one Awakening only, in FirstYear. True: one every year, by the same rule, before FirstYear too. */
    bool AwakensEveryYear = false;

    /** Awakening Day is this day of AwakeningMonth, or, when AwakeningDay is 0, its AwakeningNth AwakeningWeekday. */
    std::int32_t AwakeningMonth = 0;
    std::int32_t AwakeningDay = 0;
    Weekday AwakeningWeekday = Weekday::Friday;
    std::int32_t AwakeningNth = 0;
    /** The appointment: the tutorial dungeon's start. */
    std::int32_t AwakeningHour = 0;
    /** On Awakening Day, when the days up to the examination open. */
    std::int32_t CountdownHour = 0;

    /** Sitting k is this many days after the Awakening rule's day in FirstYear + k. */
    std::int32_t DaysToExamination = 0;
    std::int32_t ExaminationHour = 0;
    /** A candidate may be at most this old when a sitting opens. */
    std::int32_t ExaminationAgeLimit = 0;

    /** Everyone of RegisterAge on or before this date is on that year's list. RegisterAge 0: no register rule. */
    std::int32_t RegisterAge = 0;
    std::int32_t RegisterMonth = 0;
    std::int32_t RegisterDay = 0;
};

/** Both records, 2043 first. */
[[nodiscard]] PERFECTWORLDCORE_API std::span<const LifeTimeline> AllLifeTimelines() noexcept;
/** The record with exactly this ID, or null. */
[[nodiscard]] PERFECTWORLDCORE_API const LifeTimeline* FindLifeTimeline(std::string_view id) noexcept;
/**
 * The timeline of a WORLD save. No field at all (nullopt) means timeline.unified_2043. A field that is present but empty or
 * unknown gives null: the save is damaged or from a newer game and must be refused, never moved to another timeline.
 */
[[nodiscard]] PERFECTWORLDCORE_API const LifeTimeline* LifeTimelineForWorldSave(std::optional<std::string_view> field) noexcept;

/** The day of the month of the nth (1 to 5) such weekday; nothing when the month has no such day or an input is invalid. */
[[nodiscard]] PERFECTWORLDCORE_API std::optional<std::int32_t> NthWeekdayOfMonth(
    std::int32_t year, std::int32_t month, Weekday weekday, std::int32_t nth) noexcept;

/** That year's Awakening appointment; nothing in a year without one, or outside the years 1 to 9999. */
[[nodiscard]] PERFECTWORLDCORE_API std::optional<GameInstant> LifeAwakeningAt(const LifeTimeline& timeline, std::int32_t year) noexcept;
/** The first Awakening's appointment (AwakeningState::AppointmentAt). */
[[nodiscard]] PERFECTWORLDCORE_API GameInstant LifeFirstAwakeningAt(const LifeTimeline& timeline) noexcept;
/** The evening of the first Awakening when the countdown opens (CountdownStartInstant). */
[[nodiscard]] PERFECTWORLDCORE_API GameInstant LifeCountdownStartAt(const LifeTimeline& timeline) noexcept;
/** The opening of sitting k; sitting 0 also ends the countdown. An index over 100 counts as 100, as in P409SittingAt. */
[[nodiscard]] PERFECTWORLDCORE_API GameInstant LifeSittingAt(const LifeTimeline& timeline, std::uint32_t sitting) noexcept;
/** The last sitting that any date of birth allowed at creation can still take. */
[[nodiscard]] PERFECTWORLDCORE_API std::uint32_t LifeLastSitting(const LifeTimeline& timeline) noexcept;
/** True when the sitting is no later than LifeLastSitting and this person is not over the age limit as it opens. */
[[nodiscard]] PERFECTWORLDCORE_API bool LifeSittingAllowsAge(
    const LifeTimeline& timeline, std::uint32_t sitting, const DateOfBirth& birth) noexcept;

/**
 * The register check: is this person on `year`'s list? Never for someone already awakened, for a date of birth that does not
 * exist, or in a year without an Awakening. There is no upper age: the age limit belongs to the examination. A timeline
 * without a register rule lists everybody else, which is what the 2043 rules do.
 */
[[nodiscard]] PERFECTWORLDCORE_API bool LifeRegisterLists(
    const LifeTimeline& timeline, const DateOfBirth& birth, bool alreadyAwakened, std::int32_t year) noexcept;
} // namespace PerfectWorld
