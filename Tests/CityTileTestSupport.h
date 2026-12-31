#pragma once

// Loads the committed map tiles and the Gate plots and builds walkable tiles from them. Used by the CityTile tests only.
#include "CityTile.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <string>
#include <thread>
#include <utility>
#include <vector>

namespace CityTileTest
{
using namespace PerfectWorld;
using Place = std::pair<std::int32_t, std::int32_t>;
inline constexpr std::int32_t Size = 51200;

inline int Failures = 0;
inline std::map<std::string, int> Shown;

/** Prints the first few failures of each kind and counts all of them. */
inline void Check(bool ok, const std::string& what, const std::string& detail = {})
{
    if (ok)
        return;
    ++Failures;
    if (++Shown[what] <= 4)
        std::cerr << "FAIL: " << what << (detail.empty() ? "" : ": " + detail) << "\n";
}

inline int Finish(const char* name)
{
    for (const auto& [what, count] : Shown)
        std::cerr << count << " x " << what << "\n";
    if (Failures == 0)
        std::cout << name << " passed\n";
    return Failures == 0 ? 0 : 1;
}

struct City
{
    std::map<Place, CityPackTile> Packs;
    std::vector<CityTileGatePlot> Gates;
    CityPackPoint Shift;

    CityTileInput Input(Place at) const
    {
        CityTileInput input;
        for (int i = 0; i < 9; ++i)
        {
            const auto found = Packs.find({at.first + i % 3 - 1, at.second + i / 3 - 1});
            input.Around[static_cast<std::size_t>(i)] = found == Packs.end() ? nullptr : &found->second;
        }
        input.Gates = &Gates;
        input.ParcelShift = Shift;
        return input;
    }
};

inline std::string ReadAll(const std::filesystem::path& path)
{
    std::ifstream in(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
}

/** Every *.pwtile of the folder. */
inline City Load(const std::filesystem::path& tiles, const std::filesystem::path& gates)
{
    City city;
    std::error_code error;
    for (const auto& entry : std::filesystem::directory_iterator(tiles, error))
    {
        if (entry.path().extension() != ".pwtile")
            continue;
        const std::string bytes = ReadAll(entry.path());
        CityPackReadResult read = ReadCityPackTile(reinterpret_cast<const std::uint8_t*>(bytes.data()), bytes.size());
        Check(read.Tile.has_value(), "map tile reads", read.Error);
        if (read.Tile)
            city.Packs.emplace(Place{read.Tile->Column, read.Tile->Row}, std::move(*read.Tile));
    }
    CityTileGatePlots plots = ReadCityTileGatePlots(ReadAll(gates));
    Check(plots.Error.empty(), "Gate plots read", plots.Error);
    city.Gates = std::move(plots.Plots);
    return city;
}
/** A flat empty tile for the places that have no map tile yet. */
inline CityPackTile EmptyTile(Place at)
{
    CityPackTile tile;
    tile.Column = at.first;
    tile.Row = at.second;
    tile.Revision = 1;
    tile.Names.resize(1);
    tile.GroundCm.assign(CityPackTile::GroundSide * CityPackTile::GroundSide, 400);
    tile.Cover.assign(CityPackTile::CoverSide * CityPackTile::CoverSide, 0);
    return tile;
}

/** Adds a street between two new junctions. */
inline CityPackRoad& AddRoad(CityPackTile& tile, CityPackPoint a, CityPackPoint b, CityPackRoadClass kind, std::int32_t width)
{
    const auto node = [&](CityPackPoint at) {
        for (std::size_t i = 0; i < tile.Nodes.size(); ++i)
            if (tile.Nodes[i].At == at)
                return static_cast<std::uint32_t>(i);
        tile.Nodes.push_back({at, 0});
        return static_cast<std::uint32_t>(tile.Nodes.size() - 1);
    };
    CityPackRoad road;
    road.Way = 100 + tile.Roads.size();
    road.NodeA = node(a);
    road.NodeB = node(b);
    road.Class = kind;
    road.WidthCm = width;
    tile.Roads.push_back(road);
    return tile.Roads.back();
}

inline void AddHouse(CityPackTile& tile, std::vector<CityPackRing> rings, std::int32_t height)
{
    CityPackBuilding house;
    house.Hash = 1000 + tile.Buildings.size();
    house.IdColumn = tile.Column;
    house.IdRow = tile.Row;
    house.Type = CityPackBuildingType::House;
    house.HeightCm = height;
    house.Floors = std::max(1, height / 310);
    house.Rings = std::move(rings);
    tile.Buildings.push_back(std::move(house));
}

/** Builds every tile on two threads. */
inline std::map<Place, CityTile> BuildOnTwoThreads(const City& city)
{
    std::vector<Place> places;
    for (const auto& [place, pack] : city.Packs)
        places.push_back(place);
    std::vector<CityTileResult> results(places.size());
    std::atomic<std::size_t> next{0};
    const auto work = [&] {
        for (std::size_t i = next++; i < places.size(); i = next++)
            results[i] = BuildCityTile(city.Input(places[i]));
    };
    std::thread other(work);
    work();
    other.join();
    std::map<Place, CityTile> tiles;
    for (std::size_t i = 0; i < places.size(); ++i)
    {
        Check(results[i].Ok, "tile is built", results[i].Error);
        if (results[i].Ok)
            tiles.emplace(places[i], std::move(results[i].Tile));
    }
    return tiles;
}
} // namespace CityTileTest
