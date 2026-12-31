#pragma once

#include "Json.h"

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

/**
 * How a house of renewed Kolkata gets its colours, railing, shops and state of repair. Pictures only: nothing here is saved and no rule reads it.
 * The data is Data/Content/city_style/city_style.kolkata_renewed.json.draft; the only input from the map is the building's stable StyleSeed,
 * so a house looks the same after a map refresh, on every machine and in every level of detail.
 */
namespace PerfectWorld
{
struct RenewOption
{
    std::string Name; // a surface id, a railing pattern or a kind of shop
    std::uint32_t Weight = 0;
};

enum class RenewPart : std::uint8_t { Wall = 0, Trim, Shutter, Iron, Rail, Awning, Shop, Count };
constexpr std::size_t RenewPartCount = static_cast<std::size_t>(RenewPart::Count);

struct RenewPalette
{
    std::string Id;
    /** Colour of the lowest 60 to 90 cm of a street wall; empty: the wall runs down plain. */
    std::string Foot;
    std::array<std::vector<RenewOption>, RenewPartCount> Parts;

    const std::vector<RenewOption>& Of(RenewPart part) const { return Parts[static_cast<std::size_t>(part)]; }
};

struct RenewSign
{
    std::string Shop, Bengali, English, Board;
};

struct RenewStyle
{
    std::vector<RenewPalette> Palettes;
    std::vector<RenewSign> Signs;
    /** Shares of sound, softly worn and under repair, in this order. */
    std::array<std::uint32_t, 3> Conditions{};
    std::uint32_t PlantedPercent = 0;

    /** Index of a palette, or nothing. */
    PERFECTWORLDCORE_API std::optional<std::size_t> FindPalette(std::string_view id) const;
};

enum class RenewCondition : std::uint8_t { Sound = 0, Worn, Repair };

/** One house. Each number is an index into the palette's list for that part. */
struct RenewChoice
{
    std::array<std::uint8_t, RenewPartCount> Parts{};
    RenewCondition Condition = RenewCondition::Sound;
    bool Planted = false;

    std::uint8_t Of(RenewPart part) const { return Parts[static_cast<std::size_t>(part)]; }
    bool operator==(const RenewChoice&) const = default;
};

struct RenewHouse
{
    std::uint32_t StyleSeed = 0;
    std::uint32_t Palette = 0;
};

/** Reads the data file. A missing list, an unknown word or a weight of zero for a whole list is an error, said in `error`. */
PERFECTWORLDCORE_API std::optional<RenewStyle> ReadRenewStyle(const JsonValue& document, std::string& error);

/** The house on its own, as the weights say. `salt` gives another throw of the wall colour only. */
PERFECTWORLDCORE_API RenewChoice ChooseRenew(const RenewStyle& style, const RenewHouse& house, std::uint32_t salt = 0);

/**
 * All houses of a tile. Two neighbours never get the same wall surface while their palettes offer another one. Neighbours are pairs of
 * indices; neither their order nor the order of the houses changes the result for houses with different seeds.
 */
PERFECTWORLDCORE_API std::vector<RenewChoice> ChooseRenewStreet(const RenewStyle& style, std::span<const RenewHouse> houses,
                                                              std::span<const std::pair<std::uint32_t, std::uint32_t>> neighbours);

/** The shop in one bay of a house front; index into the palette's shops. Two bays side by side are never the same if there is a choice. */
PERFECTWORLDCORE_API std::uint8_t ChooseRenewShop(const RenewStyle& style, const RenewHouse& house, std::uint32_t bay);

/** The invented name over that shop, or null when the data has none for its kind. */
PERFECTWORLDCORE_API const RenewSign* ChooseRenewSign(const RenewStyle& style, const RenewHouse& house, std::uint32_t bay);
} // namespace PerfectWorld
