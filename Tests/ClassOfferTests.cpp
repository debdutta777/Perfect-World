// SP-5: the class offer against the script, on the real ResolveAwakening, and the class content's refusals.
#include "ClassTestSupport.h"

#include "ClassOfferLives.h"

#include <iomanip>
#include <set>

using namespace PerfectWorld;

namespace
{
const AwakenedClassSet* Classes = nullptr;

// ---- 1. The script's offers ---------------------------------------------------------------------

void TestScriptOffers(const std::vector<VectorRow>& rows)
{
    int lives = 0;
    int tied = 0;
    for (const VectorRow& row : rows)
    {
        if (row.Words[0] != "life")
            continue;
        ++lives;
        ClassOfferInput input;
        input.ConductObserved = row.Int(1) == 1;
        for (std::size_t s = 0; s < AwakeningSignalCount; ++s)
            input.Readings[s] = static_cast<std::int32_t>(row.Int(2 + s));
        for (std::size_t t = 0; t < TattvaCount; ++t)
            input.TattvaPercent[t] = static_cast<std::int32_t>(row.Int(15 + t));
        input.Evidence = input.Readings;
        input.WishId = "class." + row.Words[20];
        input.WorldSeed = static_cast<std::uint64_t>(lives);
        for (std::size_t c = 0; c < ClassStartingCount; ++c)
            SameNumber(ClassFit(Classes->Classes[c], input), row.Int(22 + c), row, "a class's fit");
        const ClassOffer offer = ResolveClassOffer(*Classes, input);
        Check(offer.Ok() && offer.All.size() == ClassStartingCount, "every class is in the list");
        if (row.Int(21) == 1)
        {
            ++tied;
            continue;
        }
        const std::size_t cards = static_cast<std::size_t>(row.Int(46));
        SameNumber(static_cast<std::int64_t>(offer.Cards.size()), row.Int(46), row, "number of cards");
        for (std::size_t i = 0; i < cards; ++i)
            Check(offer.Cards[i].ClassId == "class." + row.Words[47 + i], "the same cards as the script, in the same order");
    }
    Check(lives == 600 && tied < 200, "600 lives of the script, most without a tie");
    std::cout << "script offers: " << lives << " lives, all 24 fits equal; cards compared for " << lives - tied << ", " << tied << " had a tie\n";
}

// ---- 2. Lives through the real awakening --------------------------------------------------------

/** Every cause is a signal the class asks for with something really recorded, strongest first; none is left out while there is room. */
void CheckCauses(const ClassOffer& offer, const AwakeningResult& result)
{
    for (const ClassOfferRow& row : offer.All)
    {
        const AwakenedClassDef& def = *Classes->Find(row.ClassId);
        const auto worth = [&](std::size_t s) { return std::int64_t{def.SignalWeights[s]} * result.Signals[s]; };
        std::size_t real = 0;
        for (std::size_t s = 0; s < AwakeningSignalCount; ++s)
            real += worth(s) > 0 ? 1 : 0;
        Check(row.Causes.size() == std::min<std::size_t>(real, 3), "as many causes as there is evidence, at most three");
        std::int64_t last = 1'000'000;
        for (const AwakeningSignal cause : row.Causes)
        {
            const std::int64_t value = worth(static_cast<std::size_t>(cause));
            Check(value > 0 && value <= last, "no cause has a real reading of 0, and the strongest comes first");
            Check(result.ConductObserved || !AwakeningSignalIsConduct(cause), "conduct nobody saw is never a reason");
            last = value;
        }
    }
}

struct Shares
{
    std::map<std::string, int> First;
    int Lives = 0;

    std::pair<double, double> Ends() const
    {
        double low = 100.0;
        double high = 0.0;
        for (const AwakenedClassDef& def : Classes->Classes)
        {
            const auto found = First.find(def.Id);
            const double share = found == First.end() ? 0.0 : 100.0 * found->second / Lives;
            low = std::min(low, share);
            high = std::max(high, share);
        }
        return {low, high};
    }
};

void Print(const char* what, const char* group, const Shares& shares)
{
    const auto [low, high] = shares.Ends();
    std::cout << what << ' ' << std::left << std::setw(13) << group << std::fixed << std::setprecision(2) << low << "% to " << high << "%\n";
}

void TestRealAwakening()
{
    constexpr int LivesEach = 5'000;
    // The search for ClassOfferTypical used seeds 1 to 6000.
    constexpr std::uint32_t UnseenSeeds = 1'000'000;
    std::set<std::string> everFirst;
    bool within = true;
    for (const LifeGroup group : AllLifeGroups)
    {
        Shares offered;
        Shares plain;
        Shares grown;
        for (int i = 0; i < LivesEach; ++i)
        {
            const std::uint64_t seed = UnseenSeeds + static_cast<std::uint64_t>(i);
            AwakeningInput input = LifeMaker(group, UnseenSeeds + static_cast<std::uint32_t>(i)).Make(seed);
            const AwakeningResult result = ResolveAwakening(input, TestWorld->Recipes);
            Check(result.Ok(), "the real awakening resolves an invented life");
            Check(result.ConductObserved == (group != LifeGroup::Absent), "only the absent have no conduct");
            const std::string& wish = Classes->Classes[static_cast<std::size_t>(i) % ClassStartingCount].Id;
            const ClassOfferInput asked = ClassOfferInputFrom(result, seed, wish);
            const ClassOffer offer = ResolveClassOffer(*Classes, asked);
            Check(offer.Ok() && (offer.Cards.size() == 3 || offer.Cards.size() == 4), "three cards or four");
            std::set<ClassFamily> families;
            std::set<std::string> ids;
            for (const ClassOfferRow& card : offer.Cards)
            {
                families.insert(Classes->Find(card.ClassId)->Family);
                ids.insert(card.ClassId);
            }
            CheckCauses(offer, result);
            Check(families.size() >= 2 && ids.size() == offer.Cards.size() && ids.count(wish) == 1, "two families at least, no card twice, the wish always there");
            Check(offer.Cards[0].Fit >= offer.Cards[1].Fit && offer.All.front().ClassId == offer.Cards[0].ClassId, "the best fit comes first");
            ++offered.First[offer.Cards[0].ClassId];
            ++offered.Lives;
            everFirst.insert(offer.Cards[0].ClassId);
            if (i < 50)
            {
                ClassOfferInput open = asked;
                open.WishId.clear();
                const ClassOffer again = ResolveClassOffer(*Classes, open);
                Check(again.Cards.size() == 3 && again.Cards[2].ClassId == offer.Cards[2].ClassId, "\"I do not know\" gives the same three");
                Check(ResolveClassOffer(*Classes, asked).Cards[1].ClassId == offer.Cards[1].ClassId, "asking again gives the same offer");
            }
            // For the record, no limit asked: the plain readings, and a future in which attributes grow.
            ClassOfferInput raw = asked;
            std::copy(result.Signals.begin(), result.Signals.end(), raw.Readings.begin());
            ++plain.First[ResolveClassOffer(*Classes, raw).Cards[0].ClassId];
            ++plain.Lives;
            for (std::size_t a = 0; a < AttributeCount; ++a)
                input.Stats.Attributes[a] += static_cast<std::int32_t>((seed * 7919 + a * 104'729) % 12'001);
            const AwakeningResult later = ResolveAwakening(input, TestWorld->Recipes);
            ++grown.First[ResolveClassOffer(*Classes, ClassOfferInputFrom(later, seed, {})).Cards[0].ClassId];
            ++grown.Lives;
        }
        Print("first offer:          ", LifeGroupName(group), offered);
        Print("  (plain readings)    ", LifeGroupName(group), plain);
        Print("  (attributes growing)", LifeGroupName(group), grown);
        const auto [low, high] = offered.Ends();
        within = within && low >= 1.0 && high <= 12.0;
    }
    Check(within, "in every group each class comes first for at least 1% and at most 12%");
    Check(everFirst.size() == ClassStartingCount, "every class comes first for somebody");
}

/**
 * Lives of which little is known. Not the order's groups and not held to its 1-12%: with only conduct seen, only the classes
 * that ask for conduct can stand out. But missing evidence must never read as one direction for everybody.
 */
void TestThinEvidence()
{
    constexpr int LivesEach = 2'000;
    constexpr std::uint32_t UnseenSeeds = 3'000'000;
    TraitRankArray none{};
    const LatentStatsResult start = ComputeStartingStats(TestWorld->Content.Db, none);
    Check(start.Ok(), "a creation with no traits gives stats");
    for (const LifeGroup group : AllLifeGroups)
    {
        std::array<Shares, 4> shares;
        for (int i = 0; i < LivesEach; ++i)
        {
            const std::uint64_t seed = UnseenSeeds + static_cast<std::uint64_t>(i);
            const AwakeningInput full = LifeMaker(group, UnseenSeeds + static_cast<std::uint32_t>(i)).Make(seed);
            std::array<AwakeningInput, 4> inputs = {full, full, full, full};
            for (const std::size_t v : {0, 1, 2})
                inputs[v].Projection = AptitudeProject(AptitudeOf(Life{}));
            for (const std::size_t v : {1, 2})
                inputs[v].Stats.Skills = start.Stats.Skills;
            for (const std::size_t v : {2, 3})
                inputs[v].Conduct = SummariseConduct(ConductLedger{});
            for (std::size_t v = 0; v < inputs.size(); ++v)
            {
                const AwakeningResult result = ResolveAwakening(inputs[v], TestWorld->Recipes);
                const ClassOfferInput asked = ClassOfferInputFrom(result, seed, {});
                const ClassOffer offer = ResolveClassOffer(*Classes, asked);
                Check(result.Ok() && offer.Ok(), "a thin life gets an offer");
                CheckCauses(offer, result);
                if (v == 2)
                    Check(offer.All.front().Fit == offer.All.back().Fit, "creation alone, and nobody saw the day: every class fits alike");
                for (std::size_t s = 0; s < AwakeningSignalCount; ++s)
                    Check(result.Signals[s] > 0 || asked.Readings[s] <= 500, "nothing recorded never stands out");
                ++shares[v].First[offer.Cards[0].ClassId];
                ++shares[v].Lives;
            }
        }
        constexpr std::array<const char*, 4> Names = {"  no facets           ", "  creation only       ", "  creation, not seen  ", "  not seen            "};
        // Each limit is what "nearly all lives alike" can never reach; the last two are close to the order's own.
        constexpr std::array<double, 4> Most = {18.0, 45.0, 12.0, 12.0};
        for (std::size_t v = 0; v < shares.size(); ++v)
        {
            Print(Names[v], LifeGroupName(group), shares[v]);
            Check(shares[v].Ends().second <= Most[v], "no class takes the lives of which little is known");
        }
        Check(shares[2].Ends().first >= 1.0, "with nothing recorded every class comes first for somebody");
    }

    // Nothing at all, on the day or before it: no reasons, and no crash.
    AwakeningResult empty;
    empty.TattvaPercent = {20, 20, 20, 20, 20};
    const ClassOffer offer = ResolveClassOffer(*Classes, ClassOfferInputFrom(empty, 7, "class.bastukar"));
    Check(offer.Ok() && offer.Find("class.bastukar")->Causes.empty() && offer.Cards[0].Causes.empty(), "an empty life gets cards without a reason");
    // The weights grow with the evidence and never jump.
    ClassReadings readings{};
    readings[0] = ClassLifeEvidenceNone;
    Check(ClassEvidenceWeightsFor(readings, false).Life == 0 && ClassEvidenceWeightsFor(readings, false).Tattva == 0, "academics alone, which everybody has, is no evidence");
    readings[4] = 200;
    Check(ClassEvidenceWeightsFor(readings, false).Life == 500, "half way");
    readings[4] = 400;
    readings[8] = 490;
    Check(ClassEvidenceWeightsFor(readings, true).Life == 1000 && ClassEvidenceWeightsFor(readings, true).Tattva == 1000, "all of it");
    Check(ClassEvidenceWeightsFor(readings, false).Conduct == 0, "conduct nobody saw weighs nothing");
}

/** Household is no input: two people who did the same things are offered the same, whatever home they had. */
void TestFairness()
{
    const auto& traits = CharacterCreator::TraitDefinitions();
    for (std::uint32_t seed = 1; seed <= 200; ++seed)
    {
        const AwakeningInput input = LifeMaker(LifeGroup::Ordinary, seed).Make(seed);
        std::string first;
        for (std::int32_t home = 0; home <= 4; ++home)
        {
            TraitRankArray ranks{};
            for (std::size_t t = 0; t < TraitCount; ++t)
            {
                if (traits[t].Id == "household_resources")
                    ranks[t] = home;
            }
            AwakeningInput same = input;
            const LatentStatsResult start = ComputeStartingStats(TestWorld->Content.Db, ranks);
            Check(start.Ok() && start.Stats.Attributes == same.Stats.Attributes, "a home gives no attribute");
            for (std::size_t s = 0; s < start.Stats.Skills.size(); ++s)
                same.Stats.Skills[s].LevelMilli = start.Stats.Skills[s].LevelMilli + 1'000 * static_cast<std::int32_t>((seed * (s + 3)) % 60);
            const AwakeningResult result = ResolveAwakening(same, TestWorld->Recipes);
            std::string cards;
            for (const ClassOfferRow& row : ResolveClassOffer(*Classes, ClassOfferInputFrom(result, seed, {})).All)
                cards += row.ClassId + std::to_string(row.Fit);
            Check(home == 0 || cards == first, "care home to rank 4: the same offer");
            first = cards;
        }
    }
}

void TestBandsAndRefusals()
{
    Check(ClassFitBandFor(600) == ClassFitBand::CloseToYourLife && ClassFitBandFor(599) == ClassFitBand::WithinReach &&
              ClassFitBandFor(450) == ClassFitBand::WithinReach && ClassFitBandFor(449) == ClassFitBand::NewGround,
          "the three bands");
    Check(ClassHeadStartFor(ClassFitBand::CloseToYourLife).FirstSkillRank == 3 && ClassHeadStartFor(ClassFitBand::WithinReach).FirstSkillRank == 2 &&
              ClassHeadStartFor(ClassFitBand::NewGround).FirstSkillRank == 1 && ClassHeadStartFor(ClassFitBand::NewGround).NewGround,
          "and what each gives once");
    Check(ClassFitBandText(ClassFitBand::NewGround) == "New ground", "never a warning");

    ClassOfferInput flat;
    flat.Readings.fill(400);
    flat.TattvaPercent = {20, 20, 20, 20, 20};
    ClassOffer offer = ResolveClassOffer(*Classes, flat);
    Check(offer.Ok() && offer.All.front().Fit == offer.All.back().Fit, "a life with nothing standing out fits every class alike");
    std::set<std::string> winners;
    for (std::uint64_t seed = 0; seed < 400; ++seed)
    {
        flat.WorldSeed = seed;
        winners.insert(ResolveClassOffer(*Classes, flat).Cards[0].ClassId);
    }
    Check(winners.size() == ClassStartingCount, "and the world seed draws among them all");

    // Tower and life do not matter to a class of which nothing was seen: 400, not zero.
    AwakenedClassDef unseen = Classes->Classes[0];
    unseen.SignalWeights.fill(0);
    unseen.SignalWeights[8] = 10;
    Check(ClassFit(unseen, flat) == 400, "nothing seen of a class is neither near nor far");

    ClassOfferInput bad = flat;
    bad.WishId = "class.nobody";
    Check(!ResolveClassOffer(*Classes, bad).Ok(), "an unknown wish is refused");
    bad = flat;
    bad.Readings[0] = 1001;
    Check(!ResolveClassOffer(*Classes, bad).Ok(), "a reading outside its range is refused");
    bad = flat;
    bad.TattvaPercent[0] = 60;
    Check(!ResolveClassOffer(*Classes, bad).Ok(), "an affinity above 100 is refused");
    Check(!ResolveClassOffer(AwakenedClassSet{}, flat).Ok(), "no classes, no offer");
}

// ---- 3. Conduct from the year and the dungeon ---------------------------------------------------

ConductLedger Ledger(const char* prefix, const std::vector<ConductAction>& actions)
{
    ConductLedger ledger;
    for (std::size_t i = 0; i < actions.size(); ++i)
    {
        ConductRecord record;
        record.TestId = prefix + std::to_string(i);
        record.ChoiceId = "choice";
        record.Action = actions[i];
        record.Stakes = 2;
        Check(RecordConduct(ledger, record).Ok(), "a mark is recorded");
    }
    return ledger;
}

void TestConductShares()
{
    using A = ConductAction;
    const ConductSummary dungeon = SummariseConduct(Ledger("dungeon_", {A::Assist, A::Assist, A::Assist}));
    const ConductSummary year = SummariseClassYearConduct(Ledger("year_", {A::Observe, A::Observe, A::Observe, A::Observe, A::Observe}));
    const std::size_t care = static_cast<std::size_t>(ConductDimension::Care);
    const std::size_t attention = static_cast<std::size_t>(ConductDimension::Attentiveness);
    Check(dungeon.Dimensions[care].Milli == 1000 && year.Dimensions[attention].Milli == 1000, "a full dungeon and a full year both read full");
    const ConductSummary both = ShareClassConduct(dungeon, year);
    Check(both.Dimensions[care].Milli == 500 && both.Dimensions[attention].Milli == 500 && both.TestsRecorded == 8, "each owns half");
    Check(!both.Dimensions[care].Evidence.empty() && both.Dimensions[care].Evidence.size() <= ConductTopEvidenceCount, "the evidence is named");
    const ConductSummary none = SummariseConduct(ConductLedger{});
    Check(ShareClassConduct(dungeon, none).Dimensions[care].Milli == 1000 && ShareClassConduct(none, year).Dimensions[attention].Milli == 1000,
          "one alone speaks alone");
    Check(ShareClassConduct(none, none).TestsRecorded == 0, "none is none");
    Check(ShareClassConduct(year, dungeon).Dimensions[care].Milli == both.Dimensions[care].Milli, "the shares are equal both ways");
}

// ---- 4. The content's refusals ------------------------------------------------------------------

void TestContentRefusals()
{
    std::vector<ContentFile> files;
    for (const ContentFile& file : TestWorld->Files)
    {
        if (file.Path.find("/awakened_class/") != std::string::npos)
            files.push_back(file);
    }
    Check(files.size() == ClassStartingCount, "one file a class");
    const auto refused = [&](const std::string& file, const std::string& from, const std::string& to, const std::string& why) {
        std::vector<ContentFile> changed = files;
        bool done = false;
        for (ContentFile& item : changed)
        {
            if (item.Path.find("class." + file + ".json") == std::string::npos)
                continue;
            const std::size_t at = item.Text.find(from);
            if (at != std::string::npos)
            {
                item.Text.replace(at, from.size(), to);
                done = true;
            }
        }
        if (!done)
            std::cerr << "not found in " << file << ": " << from << '\n';
        Check(done, "the text to spoil is in the file");
        std::string said;
        for (const ContentIssue& issue : LoadContent(changed).Issues)
        {
            said += issue.Message + '\n';
        }
        if (said.find(why) == std::string::npos)
            std::cerr << "wanted \"" << why << "\", got:\n" << said;
        Check(said.find(why) != std::string::npos, "a spoiled class is refused for the reason it was spoiled");
    };
    refused("bastukar", "\"output\": 6", "\"output\": 7", "36 points a level");
    refused("bastukar", "\"output\": 6", "\"output\": 9", "output");
    refused("bastukar", "\"weight\": 4", "\"weight\": 5", "do not sum to 10");
    refused("bastukar", "\"signal\": \"study\"", "\"signal\": \"craft\"", "repeated");
    refused("bastukar", "\"signal\": \"study\"", "\"signal\": \"money\"", "signal");
    refused("bastukar", "\"family\": \"class_family.karigar\"", "\"family\": \"class_family.vidya\"", "stitch is not its family's");
    refused("bastukar", "\"prithvi\"", "\"akasha\"", "two different Tattvas");
    refused("bastukar", "\"cooldownTicks\": 400", "\"cooldownTicks\": 30", "ready again before it has ended");
    refused("bastukar", "\"cooldownTicks\": 400", "\"cooldownTicks\": 300", "outside the budget");
    refused("bastukar", "\"startupTicks\": 12", "\"startupTicks\": 7", "startupTicks");
    refused("bastukar", "\"bossFloor\": 10", "\"bossFloor\": 9", "does not open where every class's does");
    refused("bastukar", "\"freePointsPerLevel\": 12", "\"freePointsPerLevel\": 13", "freePointsPerLevel");
    refused("bastukar", "\"rarity\": \"starting\"", "\"rarity\": \"starting\", \"price\": 5", "price");
    refused("bastukar", "\"name\": \"Bastukar\"", "\"name\": \"Taritkar\"", "two classes are called");
    refused("bastukar", "\"name\": \"Bastukar\"", "\"name\": \"\"", "empty");
    refused("ispatkar", "\"chainDamage\": 56000", "\"chainDamage\": 70000", "differ by more than 1.15");
    refused("ispatkar", "class_branch.ispatkar.road1.", "class_branch.taritkar.road1.", "must start with");
    refused("ispatkar", "\"id\": \"class_skill.ispatkar.temper\"", "\"id\": \"class_skill.taritkar.grounded\"", "duplicate ID");
}
} // namespace

int main(int argc, char** argv)
{
    Check(argc == 3, "usage: PerfectWorldClassOfferTests <Data/Content> <class_growth_vectors.txt>");
    AwakeningWorld world;
    const AwakenedClassSet classes = LoadTestClasses(world, argv[1]);
    Classes = &classes;
    AbilityRecipeLoad recipes = LoadAbilityRecipes(world.Content.Db);
    Check(recipes.Ok(), "the ability recipes load");
    world.Recipes = std::move(recipes.Set);
    TestScriptOffers(ReadVectors(argv[2]));
    TestBandsAndRefusals();
    TestConductShares();
    TestContentRefusals();
    TestFairness();
    TestThinEvidence();
    TestRealAwakening();
    std::cout << "ClassOfferTests: " << AwakeningTestChecks << " checks passed\n";
    return 0;
}
