#include "ClassOffer.h"

#include "AwakeningInternal.h"

#include <algorithm>

namespace PerfectWorld
{
namespace
{
static_assert(ConductDimensionCap * 5 % 3 == 0, "a full year must equal a full dungeon exactly");
constexpr std::size_t CoCauseCount = 3;

std::int64_t CoFloorDivide(std::int64_t value, std::int64_t by)
{
    const std::int64_t quotient = value / by;
    return value % by < 0 ? quotient - 1 : quotient;
}

/** The mean of what was observed, rounded down as the script does. */
std::int64_t CoMean(const ClassOfferInput& input)
{
    const std::size_t seen = input.ConductObserved ? AwakeningSignalCount : AwakeningLatentSignalCount;
    std::int64_t sum = 0;
    for (std::size_t s = 0; s < seen; ++s)
        sum += input.Readings[s];
    return sum / static_cast<std::int64_t>(seen);
}

std::vector<AwakeningSignal> CoCauses(const AwakenedClassDef& def, const ClassOfferInput& input)
{
    const std::size_t seen = input.ConductObserved ? AwakeningSignalCount : AwakeningLatentSignalCount;
    std::vector<std::pair<std::int64_t, std::size_t>> worth;
    for (std::size_t s = 0; s < seen; ++s)
    {
        // The real reading, not the compared one: what nobody recorded is never a reason, and there may be none at all.
        const std::int64_t value = std::int64_t{def.SignalWeights[s]} * input.Evidence[s];
        if (value > 0)
            worth.push_back({value, s});
    }
    std::stable_sort(worth.begin(), worth.end(), [](const auto& a, const auto& b) { return a.first > b.first; });
    std::vector<AwakeningSignal> causes;
    for (std::size_t i = 0; i < worth.size() && i < CoCauseCount; ++i)
        causes.push_back(static_cast<AwakeningSignal>(worth[i].second));
    return causes;
}

std::string CoIssue(const AwakenedClassSet& classes, const ClassOfferInput& input)
{
    if (!input.WishId.empty() && classes.Find(input.WishId) == nullptr)
        return "class_offer.unknown_wish";
    for (std::size_t s = 0; s < AwakeningSignalCount; ++s)
    {
        if (std::min(input.Readings[s], input.Evidence[s]) < 0 || std::max(input.Readings[s], input.Evidence[s]) > AwakeningReadingMax)
            return "class_offer.bad_reading";
    }
    std::int64_t affinity = 0;
    for (const std::int32_t percent : input.TattvaPercent)
    {
        if (percent < 0 || percent > 100)
            return "class_offer.bad_affinity";
        affinity += percent;
    }
    if (affinity > 100)
        return "class_offer.bad_affinity";
    const bool oneFamily = std::all_of(classes.Classes.begin(), classes.Classes.end(), [&](const AwakenedClassDef& def) {
        return def.Family == classes.Classes.front().Family;
    });
    return classes.Classes.size() < 3 || oneFamily ? "class_offer.too_few_classes" : std::string();
}
} // namespace

std::int32_t ClassFitSpread(std::int32_t weightTotal, std::int32_t weightSquares) noexcept
{
    if (weightTotal <= 0 || weightSquares <= 0)
        return 0;
    // The largest v with v - 1/2 <= 1200 t / sqrt(n), that is (2v - 1)^2 n <= (2400 t)^2, found from below by halving.
    const std::int64_t target = std::int64_t{2'400} * weightTotal * 2'400 * weightTotal;
    std::int64_t low = 0;
    std::int64_t high = std::int64_t{1'200} * weightTotal + 1;
    while (low < high)
    {
        const std::int64_t middle = (low + high + 1) / 2;
        if ((2 * middle - 1) * (2 * middle - 1) * weightSquares <= target)
            low = middle;
        else
            high = middle - 1;
    }
    return static_cast<std::int32_t>(low);
}

std::int32_t ClassFit(const AwakenedClassDef& def, const ClassOfferInput& input) noexcept
{
    const std::size_t seen = input.ConductObserved ? AwakeningSignalCount : AwakeningLatentSignalCount;
    std::int64_t total = 0;
    std::int64_t squares = 0;
    std::int64_t reading = 0;
    for (std::size_t s = 0; s < seen; ++s)
    {
        const std::int64_t weight = def.SignalWeights[s];
        total += weight;
        squares += weight * weight;
        reading += weight * input.Readings[s];
    }
    // A class nobody could have seen anything of is neither near nor far, and its Tattvas say nothing either.
    if (total == 0)
        return 500 * ClassFitShapePercent / 100;
    const std::int64_t spread = ClassFitSpread(static_cast<std::int32_t>(total), static_cast<std::int32_t>(squares));
    const std::int64_t shape =
        std::clamp<std::int64_t>(500 + CoFloorDivide((reading / total - CoMean(input)) * spread, 1000), 0, ClassFitMax);
    const std::int64_t tattva = std::min<std::int64_t>(
        ClassFitMax, (std::int64_t{2} * input.TattvaPercent[static_cast<std::size_t>(def.Tattvas[0])] +
                      input.TattvaPercent[static_cast<std::size_t>(def.Tattvas[1])]) * 10);
    return static_cast<std::int32_t>(shape * ClassFitShapePercent / 100 + tattva * ClassFitTattvaPercent / 100);
}

ClassFitBand ClassFitBandFor(std::int32_t fit) noexcept
{
    return fit >= ClassFitCloseFrom         ? ClassFitBand::CloseToYourLife
           : fit >= ClassFitWithinReachFrom ? ClassFitBand::WithinReach
                                            : ClassFitBand::NewGround;
}

std::string_view ClassFitBandText(ClassFitBand band) noexcept
{
    switch (band)
    {
    case ClassFitBand::CloseToYourLife: return "Close to your life";
    case ClassFitBand::WithinReach: return "Within reach";
    default: return "New ground";
    }
}

ClassHeadStart ClassHeadStartFor(ClassFitBand band) noexcept
{
    return band == ClassFitBand::CloseToYourLife ? ClassHeadStart{3, false}
           : band == ClassFitBand::WithinReach   ? ClassHeadStart{2, false}
                                                 : ClassHeadStart{1, true};
}

const ClassOfferRow* ClassOffer::Find(std::string_view classId) const
{
    const auto found = std::find_if(All.begin(), All.end(), [&](const ClassOfferRow& row) { return row.ClassId == classId; });
    return found != All.end() ? &*found : nullptr;
}

ClassOffer ResolveClassOffer(const AwakenedClassSet& classes, const ClassOfferInput& input)
{
    ClassOffer offer;
    offer.Error = CoIssue(classes, input);
    if (!offer.Ok())
        return offer;
    struct Ranked
    {
        const AwakenedClassDef* Def;
        std::int32_t Fit;
        std::uint64_t Draw;
    };
    std::vector<Ranked> ranked;
    for (const AwakenedClassDef& def : classes.Classes)
        ranked.push_back({&def, ClassFit(def, input), AwakeningDetail::TieDraw(input.WorldSeed, "class_offer:" + def.Id)});
    std::sort(ranked.begin(), ranked.end(), [](const Ranked& a, const Ranked& b) {
        if (a.Fit != b.Fit)
            return a.Fit > b.Fit;
        return a.Draw != b.Draw ? a.Draw > b.Draw : a.Def->Id < b.Def->Id;
    });
    for (const Ranked& row : ranked)
        offer.All.push_back({row.Def->Id, row.Fit, ClassFitBandFor(row.Fit), CoCauses(*row.Def, input)});
    offer.Cards = {offer.All[0], offer.All[1]};
    for (std::size_t i = 2; i < ranked.size(); ++i)
    {
        if (ranked[i].Def->Family != ranked[0].Def->Family && ranked[i].Def->Family != ranked[1].Def->Family)
        {
            offer.Cards.push_back(offer.All[i]);
            break;
        }
    }
    const auto shown = [&](const std::string& id) {
        return std::any_of(offer.Cards.begin(), offer.Cards.end(), [&](const ClassOfferRow& card) { return card.ClassId == id; });
    };
    // Only two families in the content, one in each of the first two cards: the third card is simply the next best.
    for (std::size_t i = 2; offer.Cards.size() < 3 && i < offer.All.size(); ++i)
        offer.Cards.push_back(offer.All[i]);
    if (!input.WishId.empty() && !shown(input.WishId))
        offer.Cards.push_back(*offer.Find(input.WishId));
    return offer;
}

const std::array<ClassTypicalReading, AwakeningSignalCount>& ClassOfferTypical() noexcept
{
    static constexpr std::array<ClassTypicalReading, AwakeningSignalCount> Typical = {{
        {439, 128}, // study
        {454, 232}, // craft
        {207, 113}, // bodywork
        {357, 190}, // people
        {305, 248}, // order
        {459, 324}, // making
        {253, 160}, // resolve
        {263, 163}, // senses
        {221, 228}, // care
        {229, 238}, // steadfastness
        {430, 207}, // restraint
        {253, 217}, // resourcefulness
        {231, 221}, // attentiveness
    }};
    return Typical;
}

ClassEvidenceWeights ClassEvidenceWeightsFor(const ClassReadings& readings, bool conductObserved) noexcept
{
    const auto weigh = [&](std::size_t from, std::size_t to, std::int32_t none, std::int32_t full) {
        std::int64_t sum = 0;
        for (std::size_t s = from; s < to; ++s)
            sum += readings[s];
        return static_cast<std::int32_t>(std::clamp<std::int64_t>((sum - none) * 1000 / (full - none), 0, 1000));
    };
    ClassEvidenceWeights weights;
    weights.Life = weigh(0, AwakeningLatentSignalCount, ClassLifeEvidenceNone, ClassLifeEvidenceFull);
    weights.Conduct = conductObserved ? weigh(AwakeningLatentSignalCount, AwakeningSignalCount, 0, ClassConductEvidenceFull) : 0;
    weights.Tattva = conductObserved
                         ? (weights.Life * AwakeningLatentSharePercent + weights.Conduct * AwakeningConductSharePercent) / 100
                         : weights.Life;
    return weights;
}

ClassReadings ClassComparedReadings(const ClassReadings& readings, bool conductObserved) noexcept
{
    ClassReadings compared{};
    const ClassEvidenceWeights weights = ClassEvidenceWeightsFor(readings, conductObserved);
    const auto compare = [&](std::size_t from, std::size_t to, std::int32_t weight) {
        std::int64_t sum = 0;
        for (std::size_t s = from; s < to; ++s)
        {
            const ClassTypicalReading& typical = ClassOfferTypical()[s];
            compared[s] = static_cast<std::int32_t>(
                500 + CoFloorDivide((std::int64_t{readings[s]} - typical.Middle) * ClassComparedStep, typical.Spread));
            sum += compared[s];
        }
        const std::int64_t mean = CoFloorDivide(sum, static_cast<std::int64_t>(to - from));
        for (std::size_t s = from; s < to; ++s)
        {
            const std::int64_t apart = std::clamp<std::int64_t>(compared[s] - mean, -500, 500);
            compared[s] = static_cast<std::int32_t>(500 + CoFloorDivide(apart * weight, 1000));
            // Nothing recorded can be lower than usual or say nothing. It never stands out.
            if (readings[s] == 0)
                compared[s] = std::min(compared[s], 500);
        }
    };
    compare(0, AwakeningLatentSignalCount, weights.Life);
    if (conductObserved)
        compare(AwakeningLatentSignalCount, AwakeningSignalCount, weights.Conduct);
    return compared;
}

ClassOfferInput ClassOfferInputFrom(const AwakeningResult& result, std::uint64_t worldSeed, std::string_view wishId)
{
    ClassOfferInput input;
    std::copy(result.Signals.begin(), result.Signals.end(), input.Evidence.begin());
    input.Readings = ClassComparedReadings(input.Evidence, result.ConductObserved);
    input.ConductObserved = result.ConductObserved;
    // Thin evidence leaves a slope in the Tattvas too, and the same one for everybody. Rounding down keeps the sum within 100.
    constexpr std::int32_t Even = 100 / static_cast<std::int32_t>(TattvaCount);
    const std::int32_t weight = ClassEvidenceWeightsFor(input.Evidence, result.ConductObserved).Tattva;
    for (std::size_t t = 0; t < TattvaCount; ++t)
        input.TattvaPercent[t] = Even + static_cast<std::int32_t>(CoFloorDivide(std::int64_t{result.TattvaPercent[t] - Even} * weight, 1000));
    input.WorldSeed = worldSeed;
    input.WishId = std::string(wishId);
    return input;
}

ConductSummary SummariseClassYearConduct(const ConductLedger& year)
{
    ConductSummary summary = SummariseConduct(year);
    for (std::size_t d = 0; d < ConductDimensionCount; ++d)
    {
        std::int32_t total = 0;
        for (const ConductEntry& entry : year.Entries)
            total += entry.Points[d];
        ConductDimensionSummary& out = summary.Dimensions[d];
        out.Milli = std::min(total, ClassYearConductDimensionCap) * 1000 / ClassYearConductDimensionCap;
        out.Band = ConductBandFor((out.Milli * ConductDimensionCap + 999) / 1000);
    }
    return summary;
}

ConductSummary ShareClassConduct(const ConductSummary& dungeon, const ConductSummary& year)
{
    if (year.TestsRecorded == 0)
        return dungeon;
    if (dungeon.TestsRecorded == 0)
        return year;
    ConductSummary both;
    both.TestsRecorded = dungeon.TestsRecorded + year.TestsRecorded;
    for (std::size_t d = 0; d < ConductDimensionCount; ++d)
    {
        ConductDimensionSummary& out = both.Dimensions[d];
        out.Milli = (dungeon.Dimensions[d].Milli + year.Dimensions[d].Milli) / 2;
        out.Band = ConductBandFor((out.Milli * ConductDimensionCap + 999) / 1000);
        std::vector<std::pair<std::int32_t, ConductEvidenceRef>> weighed;
        for (const ConductEvidenceRef& item : dungeon.Dimensions[d].Evidence)
            weighed.push_back({item.Points * 1000 / ConductDimensionCap, item});
        for (const ConductEvidenceRef& item : year.Dimensions[d].Evidence)
            weighed.push_back({item.Points * 1000 / ClassYearConductDimensionCap, item});
        std::stable_sort(weighed.begin(), weighed.end(), [](const auto& a, const auto& b) { return a.first > b.first; });
        for (std::size_t i = 0; i < weighed.size() && i < ConductTopEvidenceCount; ++i)
            out.Evidence.push_back(weighed[i].second);
    }
    return both;
}
} // namespace PerfectWorld
