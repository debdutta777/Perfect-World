#include "CityPack.h"

#include "CityFrame.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <utility>

namespace PerfectWorld
{
namespace
{
constexpr std::size_t HeaderSize = 32;
constexpr std::uint16_t FormatVersion = 1;
constexpr std::uint8_t CodecStored = 0;
constexpr std::uint8_t CodecDeflate = 2;
/** A tile of the densest cell is under 1 MB; anything near this is damage. */
constexpr std::uint32_t MaxRawSize = 64u * 1024u * 1024u;
/** Local coordinates may reach outside the tile, but never this far (100 km). */
constexpr std::int64_t MaxCoordinate = 10'000'000;

std::uint64_t ReadLittle(const std::uint8_t* at, int bytes)
{
    std::uint64_t value = 0;
    for (int i = 0; i < bytes; ++i)
        value |= static_cast<std::uint64_t>(at[i]) << (8 * i);
    return value;
}

/** Raw deflate (RFC 1951), canonical code tables read bit by bit. Refuses anything malformed. */
class Inflater
{
public:
    Inflater(const std::uint8_t* data, std::size_t size, std::size_t limit) : In(data), Size(size), Limit(limit) {}

    bool Run(std::vector<std::uint8_t>& out)
    {
        out.reserve(Limit);
        bool last = false;
        while (!last)
        {
            last = Bits(1) != 0;
            const std::uint32_t kind = Bits(2);
            if (Bad)
                return false;
            const bool ok = kind == 0 ? Stored(out) : kind == 1 ? Fixed(out) : kind == 2 ? Dynamic(out) : false;
            if (!ok || Bad)
                return false;
        }
        return At == Size && out.size() == Limit;
    }

private:
    struct Table
    {
        std::array<std::uint16_t, 16> Count{};
        std::array<std::uint16_t, 320> Symbol{};
    };

    const std::uint8_t* In;
    std::size_t Size;
    std::size_t Limit;
    std::size_t At = 0;
    std::uint32_t Hold = 0;
    int Held = 0;
    bool Bad = false;

    std::uint32_t Bits(int count)
    {
        std::uint32_t value = 0;
        for (int got = 0; got < count;)
        {
            if (Held == 0)
            {
                if (At >= Size)
                {
                    Bad = true;
                    return 0;
                }
                Hold = In[At++];
                Held = 8;
            }
            const int take = std::min(count - got, Held);
            value |= (Hold & ((1u << take) - 1u)) << got;
            Hold >>= take;
            Held -= take;
            got += take;
        }
        return value;
    }

    static bool Build(Table& table, const std::uint8_t* lengths, int count)
    {
        table.Count.fill(0);
        for (int i = 0; i < count; ++i)
            ++table.Count[lengths[i]];
        table.Count[0] = 0;
        int left = 1;
        std::array<std::uint16_t, 16> offset{};
        for (int bits = 1; bits < 16; ++bits)
        {
            left = left * 2 - table.Count[bits];
            if (left < 0)
                return false; // more codes than the lengths allow
            if (bits < 15)
                offset[bits + 1] = static_cast<std::uint16_t>(offset[bits] + table.Count[bits]);
        }
        for (int i = 0; i < count; ++i)
            if (lengths[i] != 0)
                table.Symbol[offset[lengths[i]]++] = static_cast<std::uint16_t>(i);
        return true;
    }

    int Decode(const Table& table)
    {
        int code = 0;
        int first = 0;
        int index = 0;
        for (int bits = 1; bits < 16; ++bits)
        {
            code |= static_cast<int>(Bits(1));
            if (Bad)
                return -1;
            const int count = table.Count[bits];
            if (code - count < first)
                return table.Symbol[index + (code - first)];
            index += count;
            first = (first + count) << 1;
            code <<= 1;
        }
        return -1;
    }

    bool Stored(std::vector<std::uint8_t>& out)
    {
        Held = 0;
        if (Size - At < 4)
            return false;
        const std::size_t length = static_cast<std::size_t>(ReadLittle(In + At, 2));
        const std::size_t inverse = static_cast<std::size_t>(ReadLittle(In + At + 2, 2));
        At += 4;
        if ((length ^ 0xFFFFu) != inverse || Size - At < length || Limit - out.size() < length)
            return false;
        out.insert(out.end(), In + At, In + At + length);
        At += length;
        return true;
    }

    bool Fixed(std::vector<std::uint8_t>& out)
    {
        std::array<std::uint8_t, 320> lengths{};
        for (int i = 0; i < 288; ++i)
            lengths[i] = static_cast<std::uint8_t>(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8);
        Table literals;
        Table distances;
        Build(literals, lengths.data(), 288);
        lengths.fill(5);
        Build(distances, lengths.data(), 30);
        return Codes(out, literals, distances);
    }

    bool Dynamic(std::vector<std::uint8_t>& out)
    {
        static constexpr std::array<std::uint8_t, 19> Order = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15};
        const int literalCount = static_cast<int>(Bits(5)) + 257;
        const int distanceCount = static_cast<int>(Bits(5)) + 1;
        const int codeCount = static_cast<int>(Bits(4)) + 4;
        if (Bad || literalCount > 286 || distanceCount > 30)
            return false;
        std::array<std::uint8_t, 320> lengths{};
        for (int i = 0; i < codeCount; ++i)
            lengths[Order[i]] = static_cast<std::uint8_t>(Bits(3));
        Table codes;
        if (Bad || !Build(codes, lengths.data(), 19))
            return false;
        lengths.fill(0);
        for (int i = 0; i < literalCount + distanceCount;)
        {
            const int symbol = Decode(codes);
            if (symbol < 0)
                return false;
            if (symbol < 16)
            {
                lengths[i++] = static_cast<std::uint8_t>(symbol);
                continue;
            }
            std::uint8_t value = 0;
            int repeat = 0;
            if (symbol == 16)
            {
                if (i == 0)
                    return false;
                value = lengths[i - 1];
                repeat = 3 + static_cast<int>(Bits(2));
            }
            else if (symbol == 17)
                repeat = 3 + static_cast<int>(Bits(3));
            else
                repeat = 11 + static_cast<int>(Bits(7));
            if (Bad || i + repeat > literalCount + distanceCount)
                return false;
            while (repeat-- > 0)
                lengths[i++] = value;
        }
        Table literals;
        Table distances;
        return lengths[256] != 0 && Build(literals, lengths.data(), literalCount) &&
               Build(distances, lengths.data() + literalCount, distanceCount) && Codes(out, literals, distances);
    }

    bool Codes(std::vector<std::uint8_t>& out, const Table& literals, const Table& distances)
    {
        static constexpr std::array<std::uint16_t, 29> LengthBase = {3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27,
                                                                     31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258};
        static constexpr std::array<std::uint8_t, 29> LengthExtra = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2,
                                                                     2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0};
        static constexpr std::array<std::uint16_t, 30> DistanceBase = {1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193,
                                                                       257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145,
                                                                       8193, 12289, 16385, 24577};
        for (;;)
        {
            int symbol = Decode(literals);
            if (symbol < 0)
                return false;
            if (symbol == 256)
                return true;
            if (symbol < 256)
            {
                if (out.size() >= Limit)
                    return false;
                out.push_back(static_cast<std::uint8_t>(symbol));
                continue;
            }
            symbol -= 257;
            if (symbol >= 29)
                return false;
            const std::size_t length = LengthBase[symbol] + Bits(LengthExtra[symbol]);
            const int code = Decode(distances);
            if (code < 0 || code >= 30)
                return false;
            const std::size_t distance = DistanceBase[code] + Bits(code < 4 ? 0 : code / 2 - 1);
            if (Bad || distance > out.size() || Limit - out.size() < length)
                return false;
            for (std::size_t i = 0; i < length; ++i)
                out.push_back(out[out.size() - distance]);
        }
    }
};

class Reader
{
public:
    explicit Reader(const std::vector<std::uint8_t>& bytes) : B(bytes) {}

    std::string Error;

    bool Fail(const char* why)
    {
        if (Error.empty())
            Error = std::string("damaged tile: ") + why;
        return false;
    }
    bool Ok() const { return Error.empty(); }
    bool AtEnd() const { return P == B.size(); }

    std::uint8_t U8()
    {
        if (P >= B.size())
        {
            Fail("unexpected end");
            return 0;
        }
        return B[P++];
    }

    std::uint64_t Unsigned()
    {
        std::uint64_t value = 0;
        for (int shift = 0; shift < 63; shift += 7)
        {
            const std::uint8_t byte = U8();
            value |= static_cast<std::uint64_t>(byte & 127) << shift;
            if (byte < 128)
                return value;
        }
        Fail("number too long");
        return 0;
    }

    std::int64_t Signed()
    {
        const std::uint64_t value = Unsigned();
        return (value & 1) != 0 ? -static_cast<std::int64_t>(value >> 1) - 1 : static_cast<std::int64_t>(value >> 1);
    }

    /** A count of things that each take at least one byte, so a damaged count cannot ask for huge memory. */
    std::size_t Count()
    {
        const std::uint64_t value = Unsigned();
        if (value > B.size() - P)
        {
            Fail("count larger than the file");
            return 0;
        }
        return static_cast<std::size_t>(value);
    }

    std::int32_t Small(std::int64_t low, std::int64_t high)
    {
        return Range(Signed(), low, high);
    }
    std::int32_t SmallUnsigned(std::uint64_t high)
    {
        const std::uint64_t value = Unsigned();
        if (value > high)
        {
            Fail("value out of range");
            return 0;
        }
        return static_cast<std::int32_t>(value);
    }

    std::string Text()
    {
        const std::size_t length = Count();
        std::string text;
        if (Ok())
        {
            text.assign(B.begin() + static_cast<std::ptrdiff_t>(P), B.begin() + static_cast<std::ptrdiff_t>(P + length));
            P += length;
        }
        return text;
    }

    CityPackPoint Step(CityPackPoint from)
    {
        const std::int64_t dx = Signed();
        const std::int64_t dy = Signed();
        if (dx < -2 * MaxCoordinate || dx > 2 * MaxCoordinate || dy < -2 * MaxCoordinate || dy > 2 * MaxCoordinate)
        {
            Fail("value out of range");
            return from;
        }
        return {Range(from.X + dx, -MaxCoordinate, MaxCoordinate), Range(from.Y + dy, -MaxCoordinate, MaxCoordinate)};
    }

    std::vector<CityPackPoint> Points()
    {
        const std::size_t count = Count();
        std::vector<CityPackPoint> points;
        points.reserve(count);
        CityPackPoint at;
        for (std::size_t i = 0; i < count && Ok(); ++i)
            points.push_back(at = Step(at));
        return points;
    }

    std::vector<CityPackRing> Rings()
    {
        const std::size_t count = Count();
        std::vector<CityPackRing> rings;
        for (std::size_t i = 0; i < count && Ok(); ++i)
        {
            rings.push_back(Points());
            if (rings.back().size() < 3)
                Fail("ring with fewer than three points");
        }
        if (Ok() && rings.empty())
            Fail("shape without a ring");
        return rings;
    }

    template <typename Kind>
    Kind Enum()
    {
        const std::uint8_t value = U8();
        if (value >= static_cast<std::uint8_t>(Kind::Count))
        {
            Fail("unknown kind");
            return Kind{};
        }
        return static_cast<Kind>(value);
    }

    std::uint8_t Flags(std::uint8_t known)
    {
        const std::uint8_t value = U8();
        if ((value & ~known) != 0)
            Fail("unknown flag");
        return value;
    }

    std::uint32_t Index(std::size_t size)
    {
        const std::uint64_t value = Unsigned();
        if (value >= size)
        {
            Fail("index out of range");
            return 0;
        }
        return static_cast<std::uint32_t>(value);
    }

private:
    const std::vector<std::uint8_t>& B;
    std::size_t P = 0;

    std::int32_t Range(std::int64_t value, std::int64_t low, std::int64_t high)
    {
        if (value < low || value > high)
        {
            Fail("value out of range");
            return 0;
        }
        return static_cast<std::int32_t>(value);
    }
};

template <typename Class>
void ReadLines(Reader& in, std::vector<CityPackLine<Class>>& lines, std::size_t names)
{
    const std::size_t count = in.Count();
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackLine<Class> line;
        line.Class = in.template Enum<Class>();
        const std::uint8_t flags = in.Flags(15);
        line.Bridge = (flags & 1) != 0;
        line.Tunnel = (flags & 2) != 0;
        line.Yard = (flags & 4) != 0;
        line.InWaterArea = (flags & 8) != 0;
        line.Layer = in.Small(-9, 9);
        line.Name = in.Index(names);
        line.Points = in.Points();
        if (line.Points.size() < 2)
            in.Fail("line with fewer than two points");
        lines.push_back(std::move(line));
    }
}

template <typename Kind>
void ReadAreas(Reader& in, std::vector<CityPackArea<Kind>>& areas, std::size_t names)
{
    const std::size_t count = in.Count();
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackArea<Kind> area;
        area.Kind = in.template Enum<Kind>();
        area.Name = in.Index(names);
        area.Rings = in.Rings();
        areas.push_back(std::move(area));
    }
}

void ReadBuildings(Reader& in, CityPackTile& tile)
{
    const std::size_t count = in.Count();
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackBuilding building;
        for (int byte = 0; byte < 6; ++byte)
            building.Hash = building.Hash << 8 | in.U8();
        building.IdColumn = tile.Column + in.Small(-CityFrameConstants::TileColumns, CityFrameConstants::TileColumns);
        building.IdRow = tile.Row + in.Small(-CityFrameConstants::TileRows, CityFrameConstants::TileRows);
        building.Type = in.Enum<CityPackBuildingType>();
        building.HeightRule = in.Enum<CityPackHeightRule>();
        const std::uint8_t flags = in.Flags(7);
        building.MachineOutline = (flags & 1) != 0;
        building.SplitPlot = (flags & 2) != 0;
        building.TallUnknown = (flags & 4) != 0;
        building.HeightCm = in.SmallUnsigned(50'000);
        building.MinHeightCm = in.SmallUnsigned(50'000);
        building.Floors = in.SmallUnsigned(200);
        building.Rings = in.Rings();
        if (in.Ok() && (building.MinHeightCm >= building.HeightCm || building.Floors < 1))
            in.Fail("building without height");
        tile.Buildings.push_back(std::move(building));
    }
}

void ReadRoads(Reader& in, CityPackTile& tile)
{
    std::size_t count = in.Count();
    CityPackPoint at;
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackNode node;
        node.At = at = in.Step(at);
        const std::uint64_t key = in.Unsigned();
        if (key > 0xFFFFFFFFu)
            in.Fail("value out of range");
        node.BorderKey = static_cast<std::uint32_t>(key);
        tile.Nodes.push_back(node);
    }
    count = in.Count();
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackRoad road;
        road.Way = in.Unsigned();
        road.NodeA = in.Index(tile.Nodes.size());
        road.NodeB = in.Index(tile.Nodes.size());
        road.Class = in.Enum<CityPackRoadClass>();
        const std::uint8_t flags = in.Flags(255);
        road.OneWay = (flags & 1) != 0;
        road.Bridge = (flags & 2) != 0;
        road.Tunnel = (flags & 4) != 0;
        road.Private = (flags & 8) != 0;
        road.Passage = (flags & 16) != 0;
        road.Island = (flags & 32) != 0;
        road.FootOnly = (flags & 64) != 0;
        road.Tight = (flags & 128) != 0;
        road.Layer = in.Small(-9, 9);
        road.WidthCm = in.SmallUnsigned(10'000);
        road.Lanes = in.SmallUnsigned(12);
        road.Name = in.Index(tile.Names.size());
        road.Inner = in.Points();
        tile.Roads.push_back(std::move(road));
    }
}

void ReadPayload(Reader& in, CityPackTile& tile)
{
    std::size_t count = in.Count();
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackName name;
        name.English = in.Text();
        name.Bengali = in.Text();
        tile.Names.push_back(std::move(name));
    }
    ReadBuildings(in, tile);
    ReadRoads(in, tile);
    ReadLines(in, tile.Rails, tile.Names.size());
    ReadLines(in, tile.Waterways, tile.Names.size());
    ReadAreas(in, tile.Water, tile.Names.size());
    ReadAreas(in, tile.Land, tile.Names.size());
    count = in.Count();
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackMarker marker;
        marker.Kind = in.Enum<CityPackPointKind>();
        marker.At = in.Step({});
        marker.Name = in.Index(tile.Names.size());
        tile.Markers.push_back(marker);
    }
    count = in.Count();
    CityPackPoint at;
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        CityPackTree tree;
        tree.At = at = in.Step(at);
        tree.HeightCm = in.U8() * 10;
        tile.Trees.push_back(tree);
    }
    count = in.Count();
    if (count != static_cast<std::size_t>(CityPackTile::GroundSide * CityPackTile::GroundSide))
        in.Fail("wrong number of ground samples");
    std::int64_t level = 0;
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
    {
        level += in.Small(-100'000, 100'000);
        if (level < -10'000 || level > 100'000)
            in.Fail("value out of range");
        tile.GroundCm.push_back(static_cast<std::int32_t>(level));
    }
    count = in.Count();
    if (count != static_cast<std::size_t>(CityPackTile::CoverSide * CityPackTile::CoverSide))
        in.Fail("wrong number of cover cells");
    for (std::size_t i = 0; i < count && in.Ok(); ++i)
        tile.Cover.push_back(in.U8());
    if (in.Ok() && !in.AtEnd())
        in.Fail("extra bytes at the end");
}
} // namespace

double CityPackTile::GroundAt(double localXCm, double localYCm) const
{
    if (GroundCm.size() != static_cast<std::size_t>(GroundSide * GroundSide))
        return 0.0;
    const double limit = GroundSide - 1;
    const double gx = std::clamp(localXCm / GroundStepCm, 0.0, limit);
    const double gy = std::clamp(localYCm / GroundStepCm, 0.0, limit);
    const int x = std::min(static_cast<int>(gx), GroundSide - 2);
    const int y = std::min(static_cast<int>(gy), GroundSide - 2);
    const auto sample = [this](int column, int row) { return static_cast<double>(GroundCm[static_cast<std::size_t>(row * GroundSide + column)]); };
    const double fx = gx - x;
    const double fy = gy - y;
    return (sample(x, y) * (1 - fx) + sample(x + 1, y) * fx) * (1 - fy) + (sample(x, y + 1) * (1 - fx) + sample(x + 1, y + 1) * fx) * fy;
}

CityPackReadResult ReadCityPackTile(const std::uint8_t* data, std::size_t size)
{
    CityPackReadResult result;
    if (data == nullptr || size < HeaderSize || data[0] != 'P' || data[1] != 'W' || data[2] != 'C' || data[3] != 'T')
    {
        result.Error = "not a city tile";
        return result;
    }
    if (ReadLittle(data + 4, 2) != FormatVersion)
    {
        result.Error = "unknown tile version " + std::to_string(ReadLittle(data + 4, 2));
        return result;
    }
    const std::uint8_t codec = data[6];
    const std::uint32_t rawSize = static_cast<std::uint32_t>(ReadLittle(data + 16, 4));
    const std::uint32_t storedSize = static_cast<std::uint32_t>(ReadLittle(data + 20, 4));
    const std::uint64_t check = ReadLittle(data + 24, 8);
    if (size - HeaderSize != storedSize || rawSize > MaxRawSize)
    {
        result.Error = "damaged tile: wrong size";
        return result;
    }
    std::vector<std::uint8_t> raw;
    if (codec == CodecStored)
        raw.assign(data + HeaderSize, data + size);
    else if (codec != CodecDeflate || !Inflater(data + HeaderSize, storedSize, rawSize).Run(raw))
    {
        result.Error = codec == CodecDeflate ? "damaged tile: cannot unpack" : "unknown tile compression";
        return result;
    }
    std::uint64_t hash = 0xCBF29CE484222325u;
    for (const std::uint8_t byte : raw)
        hash = (hash ^ byte) * 0x100000001B3u;
    if (raw.size() != rawSize || hash != check)
    {
        result.Error = "damaged tile: checksum differs";
        return result;
    }

    CityPackTile tile;
    tile.Column = static_cast<std::int16_t>(ReadLittle(data + 8, 2));
    tile.Row = static_cast<std::int16_t>(ReadLittle(data + 10, 2));
    tile.Revision = static_cast<std::uint32_t>(ReadLittle(data + 12, 4));
    Reader in(raw);
    if (tile.Column < 0 || tile.Column >= CityFrameConstants::TileColumns || tile.Row < 0 || tile.Row >= CityFrameConstants::TileRows)
        in.Fail("tile outside the grid");
    else
        ReadPayload(in, tile);
    if (in.Ok())
        result.Tile = std::move(tile);
    result.Error = in.Error;
    return result;
}

std::string CityPackTileFileName(std::int32_t column, std::int32_t row)
{
    const auto two = [](std::int32_t value) { return (value < 10 ? "0" : "") + std::to_string(value); };
    return "t" + two(column) + "_" + two(row) + ".pwtile";
}

std::string CityPackBuildingId(const CityPackBuilding& building)
{
    std::string id = "bldg.kolkata." + CityPackTileFileName(building.IdColumn, building.IdRow);
    id.resize(id.size() - 6); // ".pwtile" without its dot
    for (int shift = 44; shift >= 0; shift -= 4)
        id += "0123456789abcdef"[building.Hash >> shift & 15];
    return id;
}

CityPackPoint CityPackTileOrigin(std::int32_t column, std::int32_t row)
{
    using namespace CityFrameConstants;
    // Tile corners must stay whole centimetres in the game, so the game origin has to lie on a whole centimetre.
    constexpr std::int32_t originECm = static_cast<std::int32_t>(CityFrame::GameOrigin.EastM * 100.0);
    constexpr std::int32_t originNCm = static_cast<std::int32_t>(CityFrame::GameOrigin.NorthM * 100.0);
    static_assert(originECm == CityFrame::GameOrigin.EastM * 100.0 && originNCm == CityFrame::GameOrigin.NorthM * 100.0);
    return {(GridWestE + column * TileMetres) * 100 - originECm, originNCm - (GridNorthN - row * TileMetres) * 100};
}

std::optional<CityPackPoint> CityPackTileAt(double gameX, double gameY)
{
    using namespace CityFrameConstants;
    const CityPackPoint corner = CityPackTileOrigin(0, 0);
    const double column = std::floor((gameX - corner.X) / (TileMetres * 100.0));
    const double row = std::floor((gameY - corner.Y) / (TileMetres * 100.0));
    if (!(column >= 0 && column < TileColumns && row >= 0 && row < TileRows))
        return std::nullopt;
    return CityPackPoint{static_cast<std::int32_t>(column), static_cast<std::int32_t>(row)};
}
} // namespace PerfectWorld
