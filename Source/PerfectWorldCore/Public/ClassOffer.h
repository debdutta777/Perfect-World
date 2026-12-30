#pragma once

#include "Awakening.h"
#include "ClassContent.h"
#include "ClassProgress.h"
#include "ConductLedger.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * Which classes the awakening offers (order SP-5; CLASSES_AND_STATUS.md 3.1 to
 * 3.3). A pure integer function of the readings ResolveAwakening gives, the
 * Tattva affinity, the wish and the world seed.
 *
 * The rule asks what stands out in this life, not how good the life was. The
 * offer is the two best fits, the best fit from another family, and the wish.
 * Any class may still be chosen; a fit changes only the head start.
 *
 * Household, stream, money, religion, language, sex and appearance are not
 * inputs. A person nobody saw on the day is read from the eight latent signals
 * alone: a missing conduct signal is left out, never counted as zero.
 *
 * TWO READINGS OF ONE LIFE. The fit's arithmetic is the script's, for thirteen
 * readings that are spread alike. The real ones are not (see
 * ClassOfferTypical), so an offer first says how each one compares with what is
 * usual for it, then uses the same arithmetic. What a card gives as its reason
 * comes from the real readings only (ClassOfferInput::Evidence).
 */

constexpr std::int32_t ClassFitMax = 1'000;
constexpr std::int32_t ClassFitShapePercent = 80;
constexpr std::int32_t ClassFitTattvaPercent = 20;
constexpr std::int32_t ClassFitCloseFrom = 600;
constexpr std::int32_t ClassFitWithinReachFrom = 450;

using ClassReadings = std::array<std::int32_t, AwakeningSignalCount>;

struct ClassOfferInput
{
    /** The thirteen readings, 0..1000, in AwakeningSignal order. */
    ClassReadings Readings{};
    /** What was really recorded, 0..1000, before any comparison. Only the causes on the cards come from it, never the fit. */
    ClassReadings Evidence{};
    /** False leaves the five conduct readings out altogether. */
    bool ConductObserved = false;
    std::array<std::int32_t, TattvaCount> TattvaPercent{};
    /** Used only to break ties, by the keyed draw the awakening uses. */
    std::uint64_t WorldSeed = 0;
    /** The class written down the evening before, or empty for "I do not know". */
    std::string WishId;
};

/** round(1200 * total / sqrt(sum of squares)): narrow and broad classes get an equal chance. Zero for no weights. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassFitSpread(std::int32_t weightTotal, std::int32_t weightSquares) noexcept;
/** 0..1000. The script's `fit`, exactly. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassFit(const AwakenedClassDef& def, const ClassOfferInput& input) noexcept;

enum class ClassFitBand : std::uint8_t
{
    NewGround = 0,
    WithinReach,
    CloseToYourLife
};
[[nodiscard]] PERFECTWORLDCORE_API ClassFitBand ClassFitBandFor(std::int32_t fit) noexcept;
/** "Close to your life", "Within reach", "New ground". Never a warning. */
[[nodiscard]] PERFECTWORLDCORE_API std::string_view ClassFitBandText(ClassFitBand band) noexcept;
/** Rank 3, 2 or 1 of the first signature skill; new ground also learns 10% faster until level 10. */
[[nodiscard]] PERFECTWORLDCORE_API ClassHeadStart ClassHeadStartFor(ClassFitBand band) noexcept;

struct ClassOfferRow
{
    std::string ClassId;
    std::int32_t Fit = 0;
    ClassFitBand Band = ClassFitBand::NewGround;
    /**
     * The signals with real evidence that this class asks for, strongest first
     * (weight times real reading), at most three. EMPTY when nothing recorded
     * speaks for it: the card then says so and gives no reason. Never invented.
     */
    std::vector<AwakeningSignal> Causes;
};

struct ClassOffer
{
    /** Empty on success. */
    std::string Error;
    /** Three cards, or four when the wish was not among them. In the order shown. */
    std::vector<ClassOfferRow> Cards;
    /** Every class, best fit first: the list behind "See all 24 classes", all of it free to choose. */
    std::vector<ClassOfferRow> All;

    [[nodiscard]] bool Ok() const { return Error.empty(); }
    [[nodiscard]] PERFECTWORLDCORE_API const ClassOfferRow* Find(std::string_view classId) const;
};

/** Refuses an unknown wish, readings outside 0..1000, an affinity of more than 100 in all, and content with one family only. */
[[nodiscard]] PERFECTWORLDCORE_API ClassOffer ResolveClassOffer(const AwakenedClassSet& classes, const ClassOfferInput& input);

/**
 * What is usual for each reading ResolveAwakening gives, at eighteen after two
 * school years: the middle, and how far a life usually lies from it.
 *
 * WHY. The thirteen readings are means of different inputs. Study counts the
 * academics every student brings, and is high for everybody; bodywork and senses
 * rest on attributes nothing raises yet, and are low for everybody. With the plain
 * readings one class came first for almost nobody and another for one life in six.
 *
 * WHERE THE NUMBERS COME FROM. Tuning data, not measurements of players. The
 * invented lives of Tests/ClassOfferLives.h went through the real ResolveAwakening;
 * a search began at each reading's mean and deviation and moved them (a middle by up
 * to about half a deviation, a spread by up to about a third) until no class was rare
 * or common in any group. PerfectWorldClassOfferTests checks the
 * result with other lives than the search saw. They must be worked out again when
 * attribute growth, the practice hall or the lived school days change what a life
 * at eighteen looks like.
 */
struct ClassTypicalReading
{
    std::int32_t Middle = 0;
    std::int32_t Spread = 1;
};
[[nodiscard]] PERFECTWORLDCORE_API const std::array<ClassTypicalReading, AwakeningSignalCount>& ClassOfferTypical() noexcept;
/** One usual distance above or below the middle is worth this much; 500 is the middle. */
constexpr std::int32_t ClassComparedStep = 200;
/**
 * THIN EVIDENCE SAYS NOTHING ABOUT THE PERSON. "Unusually low" is only meant for
 * a life of which something is known. So what sets a reading apart from the
 * others counts in proportion to the evidence there is, from nothing at
 * ClassLifeEvidenceNone to all of it at ClassLifeEvidenceFull (sums of the eight
 * life readings; the five of conduct start from zero). With nothing recorded,
 * every class fits alike and the world seed draws. Tuning data, like the table.
 */
constexpr std::int32_t ClassLifeEvidenceNone = 200; // the academics skill starts full for everybody: study 200, the rest zero
constexpr std::int32_t ClassLifeEvidenceFull = 600; // 99 of 100 invented quiet lives have more
constexpr std::int32_t ClassConductEvidenceFull = 490; // one test of the dungeon gives about 499, one school mark about 300
struct ClassEvidenceWeights
{
    /** 0..1000 each. The Tattvas come from life and conduct, 60 to 40, and are weighed in the same way. */
    std::int32_t Life = 0;
    std::int32_t Conduct = 0;
    std::int32_t Tattva = 0;
};
[[nodiscard]] PERFECTWORLDCORE_API ClassEvidenceWeights ClassEvidenceWeightsFor(const ClassReadings& readings, bool conductObserved) noexcept;
/**
 * The readings as the offer uses them, 0..1000. The life lived and the way the
 * person acted are each set around 500 by themselves, so a quiet life is not
 * pushed towards the classes of conduct, nor a busy one away from them, and each
 * is weighed by its own evidence. Conduct that nobody saw stays zero and is not
 * used.
 */
[[nodiscard]] PERFECTWORLDCORE_API ClassReadings ClassComparedReadings(const ClassReadings& readings, bool conductObserved) noexcept;

/** The offer's input from a real awakening: compared and real readings, weighed affinity, seed and wish. The result must be Ok(). */
[[nodiscard]] PERFECTWORLDCORE_API ClassOfferInput ClassOfferInputFrom(const AwakeningResult& result, std::uint64_t worldSeed,
                                                                      std::string_view wishId);

// ---- Conduct from the year and the dungeon ------------------------------------------------------
/** A full year (five marks) then carries the same evidence as a full dungeon (three tests). */
constexpr std::int32_t ClassYearConductDimensionCap = ConductDimensionCap * 5 / 3;
/** The school year's ledger, read against its own cap. */
[[nodiscard]] PERFECTWORLDCORE_API ConductSummary SummariseClassYearConduct(const ConductLedger& year);
/**
 * Equal, bounded shares (owner, 9 December 2026): each source that was observed
 * owns half of every reading; one alone speaks alone. This is the formula frozen
 * for Phase 6 (`CombineConductSummaries` of PHASE6_CONTRACT section 3, not in
 * this branch), under a name of its own so that both can be merged; Phase 6's
 * should replace it. The result goes into AwakeningInput::Conduct.
 */
[[nodiscard]] PERFECTWORLDCORE_API ConductSummary ShareClassConduct(const ConductSummary& dungeon, const ConductSummary& year);
} // namespace PerfectWorld
