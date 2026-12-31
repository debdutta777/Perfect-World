// The colours of renewed Kolkata: the data file reads, its surfaces exist, choices are stable, follow the weights and differ between neighbours.
// Arguments: the style file, Tools/Art/surfaces_renew.json.
#include "RenewStyle.h"

#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <set>

using namespace PerfectWorld;

namespace
{
int Failures = 0;

void Check(bool ok, const std::string& what)
{
    if (!ok)
    {
        ++Failures;
        std::cerr << "FAIL: " << what << '\n';
    }
}

std::string ReadFile(const char* path)
{
    std::ifstream file(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
}

std::uint32_t Scramble(std::uint32_t value)
{
    value = (value ^ (value >> 15)) * 0x2C1B3C6Du;
    value = (value ^ (value >> 12)) * 0x297A2D39u;
    return value ^ (value >> 15);
}

const std::string& WallName(const RenewStyle& style, const RenewHouse& house, const RenewChoice& choice)
{
    return style.Palettes[house.Palette].Of(RenewPart::Wall)[choice.Of(RenewPart::Wall)].Name;
}
} // namespace

int main(int argc, char** argv)
{
    if (argc < 3)
    {
        std::cerr << "usage: PerfectWorldRenewStyleTests <style file> <surfaces_renew.json>\n";
        return EXIT_FAILURE;
    }
    const JsonParseResult document = ParseJson(ReadFile(argv[1]));
    const JsonParseResult surfaces = ParseJson(ReadFile(argv[2]));
    std::string error;
    const std::optional<RenewStyle> read = document.Value ? ReadRenewStyle(*document.Value, error) : std::nullopt;
    if (!read || !surfaces.Value)
    {
        std::cerr << "FAIL: cannot read the files: " << document.Error << error << surfaces.Error << '\n';
        return EXIT_FAILURE;
    }
    const RenewStyle& style = *read;

    // Every surface that the data names exists.
    std::set<std::string> known;
    for (const JsonValue& row : surfaces.Value->Find("surfaces")->Array)
        known.insert(row.Find("id")->String);
    std::set<std::string> shops;
    for (const RenewPalette& palette : style.Palettes)
    {
        Check(palette.Foot.empty() || known.contains(palette.Foot), palette.Id + " foot " + palette.Foot);
        for (const RenewPart part : {RenewPart::Wall, RenewPart::Trim, RenewPart::Shutter, RenewPart::Iron, RenewPart::Awning})
            for (const RenewOption& option : palette.Of(part))
                Check(known.contains(option.Name), palette.Id + " names the unknown surface " + option.Name);
        for (const RenewOption& option : palette.Of(RenewPart::Shop))
            shops.insert(option.Name);
    }
    for (const char* place : {"avenue", "office_square", "maidan", "mansion_street", "clay_lanes", "riverside", "books_street", "plain_city"})
        Check(style.FindPalette(place).has_value(), std::string("palette ") + place);
    Check(!style.FindPalette("nowhere"), "an unknown palette is nothing");
    for (const std::string& shop : shops)
        Check(std::any_of(style.Signs.begin(), style.Signs.end(), [&shop](const RenewSign& sign) { return sign.Shop == shop; }), "a sign for " + shop);

    // Shares: 20,000 houses alone follow the weights within 1.5 points.
    for (std::uint32_t p = 0; p < style.Palettes.size(); ++p)
    {
        constexpr std::uint32_t count = 20'000;
        const std::vector<RenewOption>& walls = style.Palettes[p].Of(RenewPart::Wall);
        std::vector<std::uint32_t> seen(walls.size(), 0);
        std::array<std::uint32_t, 3> states{};
        std::uint32_t total = 0;
        for (const RenewOption& wall : walls)
            total += wall.Weight;
        for (std::uint32_t i = 0; i < count; ++i)
        {
            const RenewChoice choice = ChooseRenew(style, {Scramble(i + 1), p});
            ++seen[choice.Of(RenewPart::Wall)];
            ++states[static_cast<std::size_t>(choice.Condition)];
        }
        for (std::size_t i = 0; i < walls.size(); ++i)
            Check(std::abs(100.0 * seen[i] / count - 100.0 * walls[i].Weight / total) < 1.5, style.Palettes[p].Id + " share of " + walls[i].Name);
        Check(std::abs(100.0 * states[0] / count - 70.0) < 1.5 && std::abs(100.0 * states[1] / count - 22.0) < 1.5 && std::abs(100.0 * states[2] / count - 8.0) < 1.5, "70, 22 and 8 of a hundred");
    }

    // A block of 40 x 25 houses, each touching the next in both directions, two palettes side by side.
    std::vector<RenewHouse> houses;
    std::vector<std::pair<std::uint32_t, std::uint32_t>> beside;
    const auto mansion = static_cast<std::uint32_t>(*style.FindPalette("mansion_street"));
    const auto books = static_cast<std::uint32_t>(*style.FindPalette("books_street"));
    for (std::uint32_t y = 0; y < 25; ++y)
        for (std::uint32_t x = 0; x < 40; ++x)
        {
            const std::uint32_t here = y * 40 + x;
            houses.push_back({Scramble(here + 7'000), x < 20 ? mansion : books});
            if (x > 0)
                beside.emplace_back(here - 1, here);
            if (y > 0)
                beside.emplace_back(here - 40, here);
        }
    const std::vector<RenewChoice> street = ChooseRenewStreet(style, houses, beside);
    Check(street == ChooseRenewStreet(style, houses, beside), "the same street twice");
    std::uint32_t equal = 0, moved = 0;
    for (const auto& [a, b] : beside)
        equal += WallName(style, houses[a], street[a]) == WallName(style, houses[b], street[b]) ? 1u : 0u;
    for (std::size_t i = 0; i < houses.size(); ++i)
        moved += street[i].Parts[0] != ChooseRenew(style, houses[i]).Parts[0] ? 1u : 0u;
    // Four palette colours or more and at most four neighbours: only a house between four different ones may have to repeat.
    std::cout << "neighbours with one wall surface: " << equal << " of " << beside.size() << ", houses that gave way: " << moved << " of " << houses.size() << '\n';
    Check(equal * 100 < beside.size(), "fewer than 1 % of neighbours share a wall surface in a dense grid");

    // A plain street, two neighbours each: never.
    std::vector<std::pair<std::uint32_t, std::uint32_t>> row;
    for (std::uint32_t i = 1; i < houses.size(); ++i)
        row.emplace_back(i - 1, i);
    const std::vector<RenewChoice> line = ChooseRenewStreet(style, houses, row);
    for (const auto& [a, b] : row)
        Check(WallName(style, houses[a], line[a]) != WallName(style, houses[b], line[b]), "two neighbours in a row differ");

    // Listing the houses backwards changes nothing.
    std::vector<RenewHouse> back(houses.rbegin(), houses.rend());
    std::vector<std::pair<std::uint32_t, std::uint32_t>> backPairs;
    const auto last = static_cast<std::uint32_t>(houses.size() - 1);
    for (const auto& [a, b] : beside)
        backPairs.emplace_back(last - b, last - a);
    std::vector<RenewChoice> again = ChooseRenewStreet(style, back, backPairs);
    std::reverse(again.begin(), again.end());
    Check(again == street, "the order of the houses does not matter");

    // Shops: side by side they differ, and the sign fits the shop.
    for (std::uint32_t i = 0; i < 500; ++i)
    {
        const RenewHouse house{Scramble(i + 90'000), static_cast<std::uint32_t>(i % style.Palettes.size())};
        const std::vector<RenewOption>& kinds = style.Palettes[house.Palette].Of(RenewPart::Shop);
        for (std::uint32_t bay = 0; bay < 6; ++bay)
        {
            const std::uint8_t shop = ChooseRenewShop(style, house, bay);
            Check(shop < kinds.size() && (bay == 0 || kinds.size() == 1 || shop != ChooseRenewShop(style, house, bay - 1)), "two bays side by side differ");
            const RenewSign* sign = ChooseRenewSign(style, house, bay);
            Check(sign != nullptr && sign->Shop == kinds[shop].Name, "the sign belongs to the shop");
        }
    }

    // Damaged data is refused, and a house without a palette is harmless.
    for (const char* bad : {"{}", R"({"condition":{"sound":0,"worn":0,"repair":0},"planted_percent":5,"palettes":[{}],"signs":[]})",
                            R"({"condition":{"sound":1,"worn":0,"repair":0},"planted_percent":5,"palettes":[{"id":"x","walls":[{"surface":"a","weight":0}]}],"signs":[]})"})
    {
        const JsonParseResult parsed = ParseJson(bad);
        std::string why;
        Check(parsed.Value && !ReadRenewStyle(*parsed.Value, why) && !why.empty(), std::string("refuses ") + bad);
    }
    Check(ChooseRenew(style, {5, 99}) == RenewChoice{} && ChooseRenewSign(style, {5, 99}, 0) == nullptr, "no palette, no choice");

    std::cout << (Failures == 0 ? "RenewStyleTests passed\n" : "RenewStyleTests FAILED\n");
    return Failures == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
