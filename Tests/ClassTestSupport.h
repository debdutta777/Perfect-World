#pragma once

// Shared by the SP-5 tests: the check, the content read once, and the table class_growth_check.py wrote
// (Tools/Classes/class_growth_vectors.py), split into words.
#include "AwakeningTestSupport.h"
#include "ClassOffer.h"
#include "TowerDefeat.h"

#include <map>
#include <string_view>

struct VectorRow
{
    int Line = 0;
    std::vector<std::string> Words;

    std::int64_t Int(std::size_t at) const
    {
        Check(at < Words.size(), "a row of the script's table is long enough");
        return std::stoll(Words[at]);
    }
};

inline std::vector<VectorRow> ReadVectors(const std::filesystem::path& path)
{
    std::ifstream in(path);
    Check(in.good(), "the script's table can be read");
    std::vector<VectorRow> rows;
    std::string text;
    for (int line = 1; std::getline(in, text); ++line)
    {
        if (text.empty() || text[0] == '#')
            continue;
        VectorRow row;
        row.Line = line;
        std::istringstream words(text);
        for (std::string word; words >> word;)
            row.Words.push_back(word);
        rows.push_back(std::move(row));
    }
    return rows;
}

inline void SameNumber(std::int64_t got, std::int64_t want, const VectorRow& row, const char* what)
{
    ++AwakeningTestChecks;
    if (got != want)
    {
        std::cerr << "FAIL: " << what << ": the rules say " << got << ", the script says " << want << " (line " << row.Line << ")\n";
        std::exit(1);
    }
}

/** Loads the content and the classes, or ends the test. */
inline PerfectWorld::AwakenedClassSet LoadTestClasses(AwakeningWorld& world, const std::filesystem::path& root)
{
    world.Files = ReadContentDirectory(root);
    world.Content = PerfectWorld::LoadContent(world.Files);
    for (const PerfectWorld::ContentIssue& issue : world.Content.Issues)
        std::cerr << issue.File << ' ' << issue.Id << ' ' << issue.Message << '\n';
    Check(world.Content.Ok(), "the content validates");
    TestWorld = &world;
    PerfectWorld::AwakenedClassLoad load = PerfectWorld::LoadAwakenedClasses(world.Content.Db);
    Check(load.Ok(), "the classes load");
    return std::move(load.Set);
}
