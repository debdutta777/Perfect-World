#pragma once

// Invented lives for the class offer (order SP-5), built only from what the game really has today: a budget-legal
// creation, ComputeStartingStats, two school years of skill experience, aptitude evidence, year marks and the dungeon's
// tests. Everything then runs through the real ResolveAwakening. They are guesses about players, not measured players.
//
// What is deliberately true of them: attributes do not grow (no rule raises them today), the academics skill starts full
// for everybody (its content gives 100 XP), and a home changes habits a little: more housework and repair with less money,
// more machines and making with more. Household itself never reaches the offer.
#include "AwakeningTestSupport.h"
#include "ClassOffer.h"

#include <random>
#include <string_view>

enum class LifeGroup
{
    Ordinary,
    Rich,
    Poor,
    CareHome,
    /** Not there on the day, and no year marks either: no conduct seen at all. */
    Absent,
    /** Little of anything: one weak habit, few hours. */
    Quiet,
    /** Not there on the day; the school year speaks alone. */
    YearOnly,
    /** The dungeon alone, which is what the game records today. */
    DungeonOnly
};
constexpr std::array<LifeGroup, 8> AllLifeGroups = {LifeGroup::Ordinary, LifeGroup::Rich,  LifeGroup::Poor,     LifeGroup::CareHome,
                                                    LifeGroup::Absent,   LifeGroup::Quiet, LifeGroup::YearOnly, LifeGroup::DungeonOnly};
inline const char* LifeGroupName(LifeGroup group)
{
    constexpr std::array<const char*, 8> Names = {"ordinary", "rich", "poor", "care-home", "absent", "quiet", "year only", "dungeon only"};
    return Names[static_cast<std::size_t>(group)];
}

class LifeMaker
{
public:
    LifeMaker(LifeGroup group, std::uint32_t seed) : Group(group), Draw(seed * 16U + static_cast<std::uint32_t>(group)) {}

    PerfectWorld::AwakeningInput Make(std::uint64_t worldSeed)
    {
        using namespace PerfectWorld;
        AwakeningInput input;
        input.WorldSeed = worldSeed;
        const LatentStatsResult start = ComputeStartingStats(TestWorld->Content.Db, Ranks());
        Check(start.Ok(), "an invented creation gives starting stats");
        input.Stats = start.Stats;
        Live(input);
        const bool dungeon = Group != LifeGroup::Absent && Group != LifeGroup::YearOnly;
        const bool year = Group != LifeGroup::Absent && Group != LifeGroup::DungeonOnly;
        const std::array<int, ConductActionCount> leaning = Leaning();
        const ConductSummary marks = SummariseClassYearConduct(Conduct(year ? 5 : 0, "year_mark_", leaning));
        const ConductSummary tests = SummariseConduct(Conduct(dungeon ? 3 : 0, "dungeon_test_", leaning));
        input.Conduct = ShareClassConduct(tests, marks);
        return input;
    }

private:
    struct Habit
    {
        std::array<std::string_view, 2> Skills;
        std::array<PerfectWorld::AptitudeFacet, 2> Facets;
    };

    int Below(int count) { return static_cast<int>(Draw() % static_cast<std::uint32_t>(count)); }
    int Between(int low, int high) { return low + Below(high - low + 1); }

    /** At most 1,000 points, at most four traits at rank 4, with the household the group asks for. */
    PerfectWorld::TraitRankArray Ranks()
    {
        using namespace PerfectWorld;
        constexpr std::array<int, 5> Cost = {0, 25, 60, 110, 180};
        const auto& traits = CharacterCreator::TraitDefinitions();
        TraitRankArray ranks{};
        std::size_t home = 0;
        while (traits[home].Id != "household_resources")
            ++home;
        ranks[home] = Group == LifeGroup::Rich ? 4 : Group == LifeGroup::Poor ? 1 : Group == LifeGroup::CareHome ? 0 : Between(1, 3);
        int spent = Cost[static_cast<std::size_t>(ranks[home])];
        int top = ranks[home] == 4 ? 1 : 0;
        for (int tries = 0; tries < 60; ++tries)
        {
            const std::size_t at = static_cast<std::size_t>(Below(static_cast<int>(TraitCount)));
            const int rank = ranks[at];
            if (at == home || rank == 4 || (rank == 3 && top == 4))
                continue;
            const int step = Cost[static_cast<std::size_t>(rank) + 1] - Cost[static_cast<std::size_t>(rank)];
            if (spent + step > 1000)
                continue;
            spent += step;
            top += rank == 3 ? 1 : 0;
            ++ranks[at];
        }
        return ranks;
    }

    void Live(PerfectWorld::AwakeningInput& input)
    {
        using namespace PerfectWorld;
        using Facet = AptitudeFacet;
        static const std::array<Habit, 9> Habits = {{
            {{"skill.academics", ""}, {Facet::Analysis, Facet::Interpretation}},
            {{"skill.computing", ""}, {Facet::Analysis, Facet::FaultFinding}},
            {{"skill.practical_repair", ""}, {Facet::HandsOn, Facet::FaultFinding}},
            {{"skill.household_tasks", ""}, {Facet::HandsOn, Facet::Scheduling}},
            {{"skill.fitness", ""}, {Facet::Physical, Facet::Teamwork}},
            {{"skill.communication", ""}, {Facet::Teamwork, Facet::Interpretation}},
            {{"skill.creative", ""}, {Facet::Creative, Facet::Creative}},
            {{"skill.commerce", "skill.logistics"}, {Facet::Accounts, Facet::Scheduling}},
            {{"skill.self_management", ""}, {Facet::Steadiness, Facet::Steadiness}},
        }};
        const bool quiet = Group == LifeGroup::Quiet;
        std::array<int, AptitudeFacetCount> chance;
        chance.fill(quiet ? 12 : 30);
        for (SkillLevel& skill : input.Stats.Skills)
            Learn(skill, quiet ? Between(0, 15) : Between(4, 40));
        const auto learn = [&](std::string_view id, int xp) {
            for (SkillLevel& skill : input.Stats.Skills)
            {
                if (skill.SkillId == id)
                    Learn(skill, xp);
            }
        };
        if (Group == LifeGroup::Poor || Group == LifeGroup::CareHome)
        {
            learn("skill.household_tasks", 15);
            learn("skill.practical_repair", 8);
        }
        if (Group == LifeGroup::Rich)
        {
            learn("skill.computing", 12);
            learn("skill.creative", 6);
        }
        std::array<bool, 9> has{};
        for (int left = quiet ? 1 : Between(2, 3); left > 0;)
        {
            const std::size_t pick = static_cast<std::size_t>(Below(9));
            if (has[pick])
                continue;
            has[pick] = true;
            --left;
            for (const std::string_view id : Habits[pick].Skills)
                learn(id, quiet ? Between(10, 30) : Between(25, 70));
            for (const Facet facet : Habits[pick].Facets)
                chance[static_cast<std::size_t>(facet)] = quiet ? 45 : 85;
        }
        Life shown;
        for (std::size_t f = 0; f < AptitudeFacetCount; ++f)
        {
            if (Below(100) >= chance[f])
                continue;
            shown.Facets.push_back({static_cast<Facet>(f), Below(100) < chance[f] / 2 ? AptitudeFacetState::Established : AptitudeFacetState::Shown});
        }
        input.Projection = AptitudeProject(AptitudeOf(shown));
    }

    static void Learn(PerfectWorld::SkillLevel& skill, int xp) { skill.LevelMilli += xp * PerfectWorld::MilliPerXp; }

    /** What this person tends to do when a choice has no right answer. */
    std::array<int, PerfectWorld::ConductActionCount> Leaning()
    {
        std::array<int, PerfectWorld::ConductActionCount> weights;
        for (int& weight : weights)
            weight = Between(1, 4);
        weights[static_cast<std::size_t>(Below(static_cast<int>(weights.size())))] += 4;
        return weights;
    }

    PerfectWorld::ConductLedger Conduct(int count, const std::string& prefix, const std::array<int, PerfectWorld::ConductActionCount>& leaning)
    {
        using namespace PerfectWorld;
        ConductLedger ledger;
        int all = 0;
        for (const int weight : leaning)
            all += weight;
        for (int i = 0; i < count; ++i)
        {
            int at = Below(all);
            std::size_t action = 0;
            while (at >= leaning[action])
                at -= leaning[action++];
            ConductRecord record;
            record.TestId = prefix + std::to_string(i + 1);
            record.Action = static_cast<ConductAction>(action);
            record.ChoiceId = "choice_" + std::string(ConductActionName(record.Action));
            record.Stakes = 2;
            record.At = i * 60;
            Check(RecordConduct(ledger, record).Ok(), "an invented mark is recorded");
        }
        return ledger;
    }

    LifeGroup Group;
    std::mt19937 Draw;
};
