#include "RenewStyle.h"

#include <algorithm>
#include <limits>

namespace PerfectWorld
{
namespace
{
struct PartName
{
    RenewPart Part;
    std::string_view Key;
};
constexpr std::array<PartName, RenewPartCount> PartNames = {{{RenewPart::Wall, "walls"}, {RenewPart::Trim, "trims"}, {RenewPart::Shutter, "shutters"}, {RenewPart::Iron, "irons"},
                                                             {RenewPart::Rail, "rails"}, {RenewPart::Awning, "awnings"}, {RenewPart::Shop, "shops"}}};
constexpr std::uint32_t ConditionSalt = 0x51u, PlantSalt = 0x52u, SignSalt = 0x53u, BaySalt = 0x1000u;
/** More options than this in one list is a mistake in the data: a choice is one byte. */
constexpr std::size_t MostOptions = 64;
constexpr std::int64_t MostWeight = 10'000;

std::uint32_t Mix(std::uint32_t seed, std::uint32_t a, std::uint32_t b = 0)
{
    std::uint32_t h = seed ^ (a * 0x9E3779B1u) ^ (b * 0x85EBCA77u);
    h ^= h >> 16;
    h *= 0x7FEB352Du;
    h ^= h >> 15;
    h *= 0x846CA68Bu;
    h ^= h >> 16;
    return h;
}

std::uint8_t Pick(const std::vector<RenewOption>& options, std::uint32_t random)
{
    std::uint32_t total = 0;
    for (const RenewOption& option : options)
        total += option.Weight;
    if (total == 0)
        return 0;
    std::uint32_t at = random % total;
    for (std::size_t i = 0; i < options.size(); ++i)
    {
        if (at < options[i].Weight)
            return static_cast<std::uint8_t>(i);
        at -= options[i].Weight;
    }
    return 0;
}

const RenewPalette* PaletteOf(const RenewStyle& style, const RenewHouse& house)
{
    return house.Palette < style.Palettes.size() ? &style.Palettes[house.Palette] : nullptr;
}

std::optional<std::uint32_t> ReadWeight(const JsonValue* value)
{
    if (value == nullptr || !value->Integer || *value->Integer < 0 || *value->Integer > MostWeight)
        return std::nullopt;
    return static_cast<std::uint32_t>(*value->Integer);
}

const std::string* ReadText(const JsonValue& object, std::string_view key)
{
    const JsonValue* value = object.Find(key);
    return value != nullptr && value->IsString() ? &value->String : nullptr;
}

bool ReadOptions(const JsonValue* list, std::vector<RenewOption>& out)
{
    if (list == nullptr || !list->IsArray() || list->Array.empty() || list->Array.size() > MostOptions)
        return false;
    std::uint32_t total = 0;
    for (const JsonValue& row : list->Array)
    {
        const std::string* name = row.IsObject() ? ReadText(row, "surface") : nullptr;
        const std::optional<std::uint32_t> weight = row.IsObject() ? ReadWeight(row.Find("weight")) : std::nullopt;
        if (name == nullptr || name->empty() || !weight)
            return false;
        total += *weight;
        out.push_back({*name, *weight});
    }
    return total > 0;
}
} // namespace

std::optional<std::size_t> RenewStyle::FindPalette(std::string_view id) const
{
    for (std::size_t i = 0; i < Palettes.size(); ++i)
        if (Palettes[i].Id == id)
            return i;
    return std::nullopt;
}

std::optional<RenewStyle> ReadRenewStyle(const JsonValue& document, std::string& error)
{
    RenewStyle style;
    const JsonValue* condition = document.Find("condition");
    const JsonValue* palettes = document.Find("palettes");
    const JsonValue* signs = document.Find("signs");
    if (condition == nullptr || !condition->IsObject() || palettes == nullptr || !palettes->IsArray() || palettes->Array.empty() || signs == nullptr || !signs->IsArray())
    {
        error = "condition, palettes or signs is missing";
        return std::nullopt;
    }
    constexpr std::array<std::string_view, 3> conditionKeys = {"sound", "worn", "repair"};
    for (std::size_t i = 0; i < conditionKeys.size(); ++i)
    {
        const std::optional<std::uint32_t> share = ReadWeight(condition->Find(conditionKeys[i]));
        if (!share)
        {
            error = "condition." + std::string(conditionKeys[i]) + " is not a share";
            return std::nullopt;
        }
        style.Conditions[i] = *share;
    }
    const std::optional<std::uint32_t> planted = ReadWeight(document.Find("planted_percent"));
    if (style.Conditions[0] + style.Conditions[1] + style.Conditions[2] == 0 || !planted || *planted > 100)
    {
        error = "condition has no share at all, or planted_percent is not 0 to 100";
        return std::nullopt;
    }
    style.PlantedPercent = *planted;

    for (const JsonValue& row : palettes->Array)
    {
        RenewPalette palette;
        const std::string* id = row.IsObject() ? ReadText(row, "id") : nullptr;
        if (id == nullptr || id->empty() || style.FindPalette(*id))
        {
            error = "a palette has no id, or two have the same";
            return std::nullopt;
        }
        palette.Id = *id;
        if (const std::string* foot = ReadText(row, "foot"))
            palette.Foot = *foot;
        for (const PartName& part : PartNames)
            if (!ReadOptions(row.Find(part.Key), palette.Parts[static_cast<std::size_t>(part.Part)]))
            {
                error = palette.Id + "." + std::string(part.Key) + " is not a list of surfaces with weights";
                return std::nullopt;
            }
        style.Palettes.push_back(std::move(palette));
    }
    for (const JsonValue& row : signs->Array)
    {
        const std::string* shop = row.IsObject() ? ReadText(row, "shop") : nullptr;
        const std::string* bengali = row.IsObject() ? ReadText(row, "bn") : nullptr;
        const std::string* english = row.IsObject() ? ReadText(row, "en") : nullptr;
        const std::string* board = row.IsObject() ? ReadText(row, "board") : nullptr;
        if (shop == nullptr || bengali == nullptr || english == nullptr || board == nullptr)
        {
            error = "a sign needs shop, bn, en and board";
            return std::nullopt;
        }
        style.Signs.push_back({*shop, *bengali, *english, *board});
    }
    return style;
}

RenewChoice ChooseRenew(const RenewStyle& style, const RenewHouse& house, std::uint32_t salt)
{
    RenewChoice choice;
    const RenewPalette* palette = PaletteOf(style, house);
    if (palette == nullptr)
        return choice;
    for (std::size_t part = 0; part < RenewPartCount; ++part)
        choice.Parts[part] = Pick(palette->Parts[part], Mix(house.StyleSeed, static_cast<std::uint32_t>(part) + 1u, part == static_cast<std::size_t>(RenewPart::Wall) ? salt : 0u));
    const std::uint32_t total = std::max(1u, style.Conditions[0] + style.Conditions[1] + style.Conditions[2]);
    const std::uint32_t state = Mix(house.StyleSeed, ConditionSalt) % total;
    choice.Condition = state < style.Conditions[0] ? RenewCondition::Sound : state < style.Conditions[0] + style.Conditions[1] ? RenewCondition::Worn : RenewCondition::Repair;
    choice.Planted = Mix(house.StyleSeed, PlantSalt) % 100u < style.PlantedPercent;
    return choice;
}

std::vector<RenewChoice> ChooseRenewStreet(const RenewStyle& style, std::span<const RenewHouse> houses, std::span<const std::pair<std::uint32_t, std::uint32_t>> neighbours)
{
    std::vector<RenewChoice> out(houses.size());
    std::vector<std::vector<std::uint32_t>> beside(houses.size());
    for (const auto& [a, b] : neighbours)
        if (a < houses.size() && b < houses.size() && a != b)
        {
            beside[a].push_back(b);
            beside[b].push_back(a);
        }
    // The smaller seed chooses first, so the listing order of a tile does not matter.
    std::vector<std::uint32_t> order(houses.size());
    for (std::uint32_t i = 0; i < order.size(); ++i)
        order[i] = i;
    std::sort(order.begin(), order.end(), [&houses](std::uint32_t a, std::uint32_t b) { return houses[a].StyleSeed != houses[b].StyleSeed ? houses[a].StyleSeed < houses[b].StyleSeed : a < b; });

    std::vector<bool> chosen(houses.size(), false);
    constexpr std::size_t wall = static_cast<std::size_t>(RenewPart::Wall);
    for (const std::uint32_t index : order)
    {
        RenewChoice choice = ChooseRenew(style, houses[index]);
        chosen[index] = true;
        const RenewPalette* palette = PaletteOf(style, houses[index]);
        if (palette != nullptr)
        {
            // What each wall surface would clash with. The weights then decide among those that clash least.
            std::vector<RenewOption> left = palette->Of(RenewPart::Wall);
            std::vector<std::uint32_t> clash(left.size(), 0);
            for (const std::uint32_t other : beside[index])
            {
                const RenewPalette* theirs = PaletteOf(style, houses[other]);
                if (other == index || !chosen[other] || theirs == nullptr)
                    continue;
                const std::string& name = theirs->Of(RenewPart::Wall)[out[other].Parts[wall]].Name;
                for (std::size_t i = 0; i < left.size(); ++i)
                    clash[i] += left[i].Name == name ? 1u : 0u;
            }
            std::uint32_t least = std::numeric_limits<std::uint32_t>::max();
            for (std::size_t i = 0; i < left.size(); ++i)
                if (left[i].Weight > 0)
                    least = std::min(least, clash[i]);
            for (std::uint32_t salt = 1; clash[choice.Parts[wall]] > least && salt <= 8; ++salt)
                choice.Parts[wall] = ChooseRenew(style, houses[index], salt).Parts[wall];
            if (clash[choice.Parts[wall]] > least)
            {
                for (std::size_t i = 0; i < left.size(); ++i)
                    left[i].Weight = clash[i] == least ? left[i].Weight : 0u;
                choice.Parts[wall] = Pick(left, Mix(houses[index].StyleSeed, 1u, 9u));
            }
        }
        out[index] = choice;
    }
    return out;
}

std::uint8_t ChooseRenewShop(const RenewStyle& style, const RenewHouse& house, std::uint32_t bay)
{
    const RenewPalette* palette = PaletteOf(style, house);
    if (palette == nullptr)
        return 0;
    // Bay by bay from the left, each without the kind of the bay before it. A front has a handful of bays.
    constexpr std::uint32_t mostBays = 64;
    std::uint8_t last = 0;
    for (std::uint32_t i = 0; i <= bay % mostBays; ++i)
    {
        std::vector<RenewOption> left = palette->Of(RenewPart::Shop);
        if (i > 0 && left.size() > 1)
            left[last].Weight = 0;
        const bool any = std::any_of(left.begin(), left.end(), [](const RenewOption& option) { return option.Weight > 0; });
        if (any)
            last = Pick(left, Mix(house.StyleSeed, BaySalt, i));
    }
    return last;
}

const RenewSign* ChooseRenewSign(const RenewStyle& style, const RenewHouse& house, std::uint32_t bay)
{
    const RenewPalette* palette = PaletteOf(style, house);
    if (palette == nullptr)
        return nullptr;
    const std::string& kind = palette->Of(RenewPart::Shop)[ChooseRenewShop(style, house, bay)].Name;
    const auto fits = [&kind](const RenewSign& sign) { return sign.Shop == kind; };
    const auto count = static_cast<std::uint32_t>(std::count_if(style.Signs.begin(), style.Signs.end(), fits));
    if (count == 0)
        return nullptr;
    std::uint32_t skip = Mix(house.StyleSeed, SignSalt, bay) % count;
    for (const RenewSign& sign : style.Signs)
        if (fits(sign) && skip-- == 0)
            return &sign;
    return nullptr;
}
} // namespace PerfectWorld
