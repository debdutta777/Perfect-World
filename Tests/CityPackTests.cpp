// Reader of the real map tiles (CityPack.h). Argument: the folder with the committed test tiles.
#include "CityFrame.h"
#include "CityPack.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <set>
#include <string>
#include <vector>

using namespace PerfectWorld;
namespace fs = std::filesystem;

namespace
{
int Failures = 0;

void Check(bool ok, const std::string& what)
{
    if (!ok)
    {
        ++Failures;
        std::cerr << "FAIL: " << what << "\n";
    }
}

using Bytes = std::vector<std::uint8_t>;

void Put(Bytes& out, std::uint64_t value, int count)
{
    for (int i = 0; i < count; ++i)
        out.push_back(static_cast<std::uint8_t>(value >> (8 * i)));
}

Bytes Wrap(const Bytes& raw, int column, int row)
{
    std::uint64_t hash = 0xCBF29CE484222325u;
    for (const std::uint8_t byte : raw)
        hash = (hash ^ byte) * 0x100000001B3u;
    Bytes out = {'P', 'W', 'C', 'T', 1, 0, 0, 0};
    Put(out, static_cast<std::uint64_t>(column), 2);
    Put(out, static_cast<std::uint64_t>(row), 2);
    Put(out, 7, 4);
    Put(out, raw.size(), 4);
    Put(out, raw.size(), 4);
    Put(out, hash, 8);
    out.insert(out.end(), raw.begin(), raw.end());
    return out;
}

/** One name, one square building, two nodes and one road, one marker, one tree; written by hand from the format notes. */
Bytes SmallPayload()
{
    Bytes raw = {2, 0, 0, 1, 'A', 0};                          // names: empty, "A"
    raw.insert(raw.end(), {1, 0x01, 0x23, 0x45, 0x67, 0x89, 0xAB, 0, 0, 1, 1, 0});
    raw.insert(raw.end(), {0xEC, 0x04, 0, 2});                 // 620 cm, from 0, two floors
    raw.insert(raw.end(), {1, 4, 20, 20, 20, 0, 0, 20, 19, 0}); // square from 10,10 to 20,20
    raw.insert(raw.end(), {2, 0, 0, 5, 200, 1, 0, 0});         // node 0,0 key 5; node 100,0
    raw.insert(raw.end(), {1, 42, 0, 1, 11, 1, 0, 0xC2, 0x03, 0, 1, 0});
    raw.insert(raw.end(), {0, 0, 0, 0});                       // rails, waterways, water, land
    raw.insert(raw.end(), {1, 9, 8, 6, 1});                    // bus stop at 4,3 named A
    raw.insert(raw.end(), {1, 2, 4, 85});                      // tree at 1,2, 8.5 m
    raw.insert(raw.end(), {0xC1, 0x08, 200, 1});               // 1089 samples, all 100 cm
    raw.insert(raw.end(), 1088, 0);
    raw.insert(raw.end(), {0x80, 0x20});                       // 4096 cells
    raw.insert(raw.end(), 4096, 50);
    return raw;
}

CityPackReadResult Read(const Bytes& bytes)
{
    return ReadCityPackTile(bytes.data(), bytes.size());
}

void TestFrame()
{
    using namespace CityFrameConstants;
    const CityPackPoint a = CityPackTileOrigin(0, 0);
    Check(a.X == (GridWestE - CityFrame::GameOrigin.EastM) * 100 && a.Y == (CityFrame::GameOrigin.NorthM - GridNorthN) * 100, "north-west corner");
    const CityFrame::CityPoint corner = CityFrame::ToCity({static_cast<double>(GridWestE), static_cast<double>(GridNorthN)});
    Check(a.X == corner.XCm && a.Y == corner.YCm, "the pack and the city frame put the corner in one place");
    Check(CityPackTileOrigin(1, 0).X - a.X == 51200 && CityPackTileOrigin(1, 0).Y == a.Y, "a column further is east, +X");
    Check(CityPackTileOrigin(0, 1).Y - a.Y == 51200 && CityPackTileOrigin(0, 1).X == a.X, "a row further is south, +Y");
    const auto home = CityPackTileAt(0, 0);
    Check(home && home->X == 30 && home->Y == 15, "the game origin is in tile 30,15");
    Check(!CityPackTileAt(a.X - 1.0, 0) && !CityPackTileAt(0, a.Y - 1.0) && !CityPackTileAt(1e9, 0) && !CityPackTileAt(std::nan(""), 0),
          "outside the grid");
    const auto last = CityPackTileAt(a.X + 61 * 51200 - 1.0, a.Y + 55 * 51200 - 1.0);
    Check(last && last->X == 60 && last->Y == 54, "last tile");
    Check(CityPackTileFileName(3, 54) == "t03_54.pwtile", "file name");
}

void TestSmall()
{
    const Bytes raw = SmallPayload();
    const CityPackReadResult read = Read(Wrap(raw, 30, 15));
    Check(read.Tile.has_value(), "hand-written tile reads: " + read.Error);
    if (!read.Tile)
        return;
    const CityPackTile& t = *read.Tile;
    Check(t.Column == 30 && t.Row == 15 && t.Revision == 7, "header fields");
    Check(CityPackBuildingId(t.Buildings[0]) == "bldg.kolkata.t30_15.0123456789ab", "building ID " + CityPackBuildingId(t.Buildings[0]));
    Check(t.Buildings[0].HeightCm == 620 && t.Buildings[0].Floors == 2 && t.Buildings[0].HeightRule == CityPackHeightRule::MapFloors, "building fields");
    Check(t.Buildings[0].Rings[0] == CityPackRing{{10, 10}, {20, 10}, {20, 20}, {10, 20}}, "ring points");
    Check(t.Roads[0].Way == 42 && t.Roads[0].WidthCm == 450 && t.Roads[0].OneWay && t.Names[t.Roads[0].Name].English == "A", "road fields");
    Check(t.Nodes[0].BorderKey == 5 && t.Nodes[1].At == CityPackPoint{100, 0}, "nodes");
    Check(t.Markers[0].Kind == CityPackPointKind::BusStop && t.Markers[0].At == CityPackPoint{4, 3}, "marker");
    Check(t.Trees[0].HeightCm == 850 && t.Cover[4095] == 50 && t.GroundAt(25'000, 51'200) == 100.0, "tree, cover and ground");

    // Damage with a correct checksum reaches the parser itself. It must refuse or read, never crash or hang.
    int refused = 0;
    for (std::size_t i = 0; i < 90; ++i)
        for (int value = 0; value < 256; value += 5)
        {
            Bytes bad = raw;
            bad[i] = static_cast<std::uint8_t>(value);
            refused += !Read(Wrap(bad, 30, 15)).Tile;
        }
    Check(refused > 2000, "most damaged payloads are refused: " + std::to_string(refused));
    for (std::size_t cut = 0; cut < 90; ++cut)
        Check(!Read(Wrap(Bytes(raw.begin(), raw.begin() + static_cast<std::ptrdiff_t>(cut)), 30, 15)).Tile, "a cut payload is refused");
    Bytes longer = raw;
    longer.push_back(0);
    Check(!Read(Wrap(longer, 30, 15)).Tile, "extra bytes are refused");
    Check(!Read(Wrap(raw, 61, 0)).Tile && !Read(Wrap(raw, 0, -1)).Tile, "a tile outside the grid is refused");
}

double DoubleArea(const CityPackRing& ring)
{
    double sum = 0;
    for (std::size_t i = 0; i < ring.size(); ++i)
    {
        const CityPackPoint& p = ring[i];
        const CityPackPoint& q = ring[(i + 1) % ring.size()];
        sum += static_cast<double>(p.X) * q.Y - static_cast<double>(q.X) * p.Y;
    }
    return sum;
}

bool Inside(const CityPackPoint& p)
{
    return p.X >= 0 && p.X <= 51200 && p.Y >= 0 && p.Y <= 51200;
}

void TestRealTiles(const fs::path& folder)
{
    std::map<std::pair<int, int>, CityPackTile> tiles;
    std::set<std::string> ids;
    for (const fs::directory_entry& entry : fs::directory_iterator(folder))
    {
        if (entry.path().extension() != ".pwtile")
            continue;
        std::ifstream file(entry.path(), std::ios::binary);
        const Bytes bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
        const std::string name = entry.path().filename().string();
        CityPackReadResult read = Read(bytes);
        Check(read.Tile.has_value(), name + " reads: " + read.Error);
        if (!read.Tile)
            continue;
        const CityPackTile& t = *read.Tile;
        Check(CityPackTileFileName(t.Column, t.Row) == name, name + " is named after its place");
        Check(!t.Names.empty() && t.Names[0].English.empty() && t.Names[0].Bengali.empty(), name + " name 0 is empty");
        std::size_t wrongSide = 0, outside = 0, badCentre = 0;
        for (const CityPackBuilding& b : t.Buildings)
        {
            Check(ids.insert(CityPackBuildingId(b)).second, "building ID is unique: " + CityPackBuildingId(b));
            wrongSide += DoubleArea(b.Rings[0]) <= 0;
            for (std::size_t i = 1; i < b.Rings.size(); ++i)
                wrongSide += DoubleArea(b.Rings[i]) >= 0;
            const auto [low, high] = std::minmax_element(b.Rings[0].begin(), b.Rings[0].end(), [](auto& p, auto& q) { return p.X < q.X; });
            badCentre += high->X < 0 || low->X > 51200;
        }
        for (const CityPackNode& n : t.Nodes)
        {
            outside += !Inside(n.At);
            const bool edge = n.At.X == 0 || n.At.Y == 0 || n.At.X == 51200 || n.At.Y == 51200;
            outside += edge != (n.BorderKey != 0);
        }
        for (const CityPackRoad& r : t.Roads)
        {
            outside += static_cast<std::size_t>(std::count_if(r.Inner.begin(), r.Inner.end(), [](auto& p) { return !Inside(p); }));
            Check(r.WidthCm >= 80, name + " road can be walked");
            const bool main = r.Class <= CityPackRoadClass::Tertiary && !r.Passage;
            Check(!main || r.WidthCm >= 350, name + " main street is wide enough");
        }
        for (const auto& a : t.Water)
            for (const CityPackRing& ring : a.Rings)
                outside += static_cast<std::size_t>(std::count_if(ring.begin(), ring.end(), [](auto& p) { return !Inside(p); }));
        for (const CityPackTree& tree : t.Trees)
            outside += !Inside(tree.At);
        Check(wrongSide == 0, name + " outer rings turn one way and holes the other");
        Check(outside == 0, name + " streets, water and trees stay inside the tile");
        Check(badCentre == 0, name + " buildings touch their tile");
        Check(std::all_of(t.GroundCm.begin(), t.GroundCm.end(), [](int z) { return z >= 100 && z <= 1000; }), name + " ground is 1-10 m");

        for (std::size_t cut = 0; cut < bytes.size(); cut += 997)
            Check(!ReadCityPackTile(bytes.data(), cut).Tile, name + " cut short is refused");
        for (std::size_t at = 32; at < bytes.size(); at += 4999)
        {
            Bytes bad = bytes;
            bad[at] ^= 0x10;
            Check(!Read(bad).Tile, name + " with one changed bit is refused");
        }
        std::cout << name << ": " << bytes.size() << " bytes, " << t.Buildings.size() << " buildings, " << t.Roads.size() << " roads, "
                  << t.Trees.size() << " trees\n";
        tiles.emplace(std::pair{t.Column, t.Row}, std::move(*read.Tile));
    }
    Check(tiles.size() == 4, "four test tiles are present");

    // Neighbours agree along their shared edge: ground samples and street ends.
    int joined = 0;
    for (const auto& [place, t] : tiles)
    {
        const auto east = tiles.find({place.first + 1, place.second});
        const auto south = tiles.find({place.first, place.second + 1});
        for (int i = 0; i < CityPackTile::GroundSide; ++i)
        {
            const std::size_t side = CityPackTile::GroundSide;
            const std::size_t k = static_cast<std::size_t>(i);
            if (east != tiles.end())
                Check(t.GroundCm[k * side + side - 1] == east->second.GroundCm[k * side], "ground matches to the east");
            if (south != tiles.end())
                Check(t.GroundCm[(side - 1) * side + k] == south->second.GroundCm[k], "ground matches to the south");
        }
        const auto ends = [](const CityPackTile& tile, bool vertical, int at) {
            std::set<std::pair<int, std::uint32_t>> out;
            for (const CityPackNode& n : tile.Nodes)
                if ((vertical ? n.At.X : n.At.Y) == at)
                    out.insert({vertical ? n.At.Y : n.At.X, n.BorderKey});
            return out;
        };
        if (east != tiles.end())
        {
            Check(ends(t, true, 51200) == ends(east->second, true, 0), "street ends match to the east");
            joined += static_cast<int>(ends(t, true, 51200).size());
        }
        if (south != tiles.end())
        {
            Check(ends(t, false, 51200) == ends(south->second, false, 0), "street ends match to the south");
            joined += static_cast<int>(ends(t, false, 51200).size());
        }
    }
    Check(joined > 10, "streets really cross the shared edges");
    std::cout << joined << " street ends joined\n";
}
} // namespace

int main(int argc, char** argv)
{
    TestFrame();
    TestSmall();
    if (argc > 1)
        TestRealTiles(argv[1]);
    else
        Check(false, "give the test tile folder");
    if (Failures == 0)
        std::cout << "City pack tests passed\n";
    return Failures == 0 ? 0 : 1;
}
