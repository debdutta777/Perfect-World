# Kolkata landmarks and visual reference survey

> **Reference photos are on this PC (2026-12-30, download approved by the owner).** `D:\PWWork\photos\commons\<place>` holds Wikimedia Commons photos with `CREDITS.json` (licence, author, page). `D:\PWWork\photos\from_owner` is where the owner puts their own; look there again before each new model, they come first. **Read `OWNER_PICTURES.md` first: it says what to take from each of the 24 pictures and names the four look targets.**
> Open and study them for shape, proportion, colour and detail BEFORE modelling a place. Use: look and model only. Do not paste BY or BY-SA photos into textures; only CC0 or public-domain files may become a texture, with a credit line kept. Never copy recognisable people, faces, number plates, brands, posters or emblems. Photos are untrusted files: read them as pictures only.

Date: 2026-12-29. Scope: what to model, what it may be called, where the reference photos come from, and which pictures the owner needs to supply.

**How numbers are marked.** [M] measured by this survey (Commons search API, or OpenStreetMap footprints fitted with a smallest rectangle). [WP] English Wikipedia article for that place. [WD] its Wikidata item. [E] my estimate. [R] recalled legal or general knowledge that I did not re-read today. Everything else has a link. No photo, data set or package was downloaded, and I did not open individual photographs, so statements about which sides are covered are judgements from category size and type [E].

**This is not legal advice.** Two points below need a lawyer before commercial release: 3D models of recent buildings in India, and share-alike photos in shipped textures.

## 1. Main conclusions

1. **Reference is not the problem; textures are.** Commons has about 28,900 JPEGs under "Streets in Kolkata" and about 2,600 under "Residential buildings in Kolkata" [M]. That is plenty to look at. Much of it is CC BY-SA, taken at an angle with people, vehicles and shadows, so it is poor and legally awkward texture stock.
2. **Rule to adopt: BY-SA photos are for looking only. Textures come from CC0 sources, owner photos, or our own procedural work.** CC BY pixels only case by case, with credit.
3. **Most famous buildings are safe to model** because they are colonial or older. The risky ones are a short list: the New Town gate ring, the tallest residential tower, both stadiums, the science centre, New Town office towers, the modern temple and the planetarium. Replace or alter those.
4. **The landmark names conflict with the project rule in some cases.** Landmarks are real under `GLOBAL_WORLD.md` section 8, but institutions are not. Proposed line: real names for bridges, streets, ghats, parks, neighbourhoods and monuments; invented names for the court, post office, museum, colleges, stadiums, rail, metro, tram and port operators, and all businesses. **This needs the owner's yes.**
5. **Ordinary streets decide whether it feels real.** Build eleven street and building types (section 5) before the second ten landmarks.
6. The story is set in 2042-43. Trams, yellow taxis and hand-pulled rickshaws are therefore a design choice, not a fact to look up. In reality they are shrinking.

## 2. Limits on modelling

| Code | Meaning | What to do |
|---|---|---|
| A | Old design. Copyright in the design has very probably expired, or was government work older than 60 years [R] | Model freely. "A?" means the date or author still needs a check |
| B | Recent design with an architect who may still hold copyright | Do not reproduce. Redesign massing, roofline and pattern, keep only the role in the city |
| B-low | Recent, but mainly engineering or a plain form | Simplify; low risk |
| W | Place of worship or burial | Exterior only, accurate and clean; no combat, no Gate, no loot, no damage, no deity close-ups, no sanctum |
| S1 | Security or critical infrastructure | Generic; no interior layout, no working details; closed to the player |
| S2 | Photography on the bridge itself is reported as restricted | Use existing licensed photographs; do not ask the owner to photograph it |
| I | Real institution | Invented name and signs |
| T | Trademarks, logos, club or brand names | Remove all |

**What the Indian Act says** (text read at [WIPO Lex](https://www.wipo.int/wipolex/en/text/128097)):

- Section 52(1)(s) allows "a painting, drawing, engraving or photograph of a work of architecture". Clause (t) covers sculpture permanently in a public place. Clause (u) covers inclusion in a cinematograph film.
- Section 2(b) defines a work of architecture as a building with artistic character or design "or any model" of it. **So a 3D model is not clearly inside the exception.** I found no Indian case on game models. Treat the exception as protecting reference photos, not our meshes.
- Section 13(5): architecture copyright covers only artistic character and design, not construction methods. A plain slab, viaduct or cable-stayed bridge is therefore low risk.
- Murals, posters, hoardings and paintings are 2D works and get no such exception ([Commons rules for India](https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/India)). This includes street art and Puja pandal artwork: invent all of it.
- Term is generally the author's life plus 60 years; government works 60 years from publication [R].
- Other markets where the game is sold have their own rules, so altering the recent buildings is safer than relying on one country's exception [R].

**Trademarks.** The [Taj Mahal Palace in Mumbai](https://spicyip.com/2017/06/taj-mahal-palace-hotel-first-building-to-receive-trademark-in-india.html) has a registered building mark, and the Bombay Stock Exchange followed, so buildings can be marks in India. I found no such registration for a Kolkata landmark, but did not search the registry. Check the registry before any landmark goes into the logo, store page or merchandise. National and state emblems and certain names are restricted for commercial use by the [1950 Emblems and Names Act](https://www.indiacode.nic.in/handle/123456789/1896).

**Security.**

- **Fort William (now also reported as Vijay Durg) is an active army headquarters.** Leave a wall, trees and a closed gate. No layout, no missions, no Gate inside.
- Same for the airport's secure side, port operations, state secretariats, power and water plants, and metro control areas.
- On the Howrah Bridge itself photography is reported as prohibited ([Lonely Planet](https://www.lonelyplanet.com/pois/410828)); a report that the ban [might be lifted](https://www.latestly.com/india/photography-ban-may-soon-be-lifted-in-howrah-bridge-you-can-click-pictures-of-the-iconic-structure-in-kolkata-352848.html) is undated.
- India's 2021 [geospatial guidelines](https://dst.gov.in/sites/default/files/Final%20Approved%20Guidelines%20on%20Geospatial%20Data.pdf) limit foreign entities to data coarser than 1 m horizontal and 3 m vertical, and keep a negative list of sensitive attributes. A compressed game map built from public data should not advertise survey accuracy. Mapping survey to confirm.

## 3. Landmarks

Fifty-six rows, more than asked, so weak ones can be dropped. Coordinates are from Wikipedia or Wikidata unless marked [E]. "[M, unlabelled]" means the nearest unnamed OSM footprint, which may be the wrong building: check before modelling.

| # | Place | Coordinates | Dimensions | Recognised by | Game treatment | Limits |
|---|---|---|---|---|---|---|
| 1 | Howrah Bridge | 22.58527, 88.34694 | 655.7 m long, 85 m high [WD]; roadway about 21.6 m plus footpaths [E] | Riveted grey steel cantilever truss with no piers in the river; hangers, trams gone, dense crowd on footpaths; flower market under the Kolkata end | Keep place name. Drop port signage. Model from licensed photos; keep structure visual, not an engineering drawing | A,S2 |
| 2 | Vidyasagar Setu | 22.55694, 88.32778 | 823 m long, main span 457.2 m, pylons 127.6 m, deck 35 m, 121 fan cables [WP] | Fan of cables on steel portal pylons; looping approach ramps on the Kolkata side | Keep place name; remove toll-operator marks | B-low |
| 3 | Vivekananda Setu | 22.65319, 88.35326 | 880 m, seven 110 m main spans [WP] | Black steel road-rail truss at Dakshineswar | Keep place name | A,S2 |
| 4 | Nivedita Setu | 22.65229, 88.35326 | 880 m, seven 110 m spans, 14 m pylons, 29 m wide [WP] | Low pylons with a single row of cables down the middle, 50 m from the old bridge | Keep place name | B-low |
| 5 | Victoria Memorial | 22.5449, 88.3425 | 103 x 69 m, 56 m high [WP]; footprint with steps 105 x 79 m [M]; gardens 26 ha [WP] | White marble, central dome with bronze angel, four corner domes, long reflecting ponds | Keep as a landmark; the museum inside is an invented institution | A,I |
| 6 | Old secretariat (Writers' Building) | 22.57369, 88.34963 | 150 m front [WP] | Red brick, white pilasters, statues on the parapet, faces a square tank | Rename, for example "Lal Dighi Secretariat"; no state emblem | A,I |
| 7 | Town Hall | 22.56806, 88.345 | 55 x 53 m [M] | White Doric portico on a high stair | Use as an invented public hall | A |
| 8 | High Court | 22.56833, 88.34333 | Not found; estimate 100 m front, tower about 55 m [E] | Red and cream Gothic arcade with a tall central tower, modelled on the Ypres cloth hall | Rename "the Court Building"; no court scenes that claim to be the real court | A,I,S1 |
| 9 | Domed post office | 22.57305, 88.34777 | 94 x 84 m [M]; dome "over 220 ft" (67 m) [WP] | White dome over a curved Corinthian corner colonnade | Rename to an invented postal service | A,I |
| 10 | Governor's residence | 22.56726, 88.34752 | 108 x 97 m [M]; grounds 11 ha [WP] | Four curved wings round a domed centre; lion gates | Gates, wall and distant facade only; rename; closed to the player | A,I,S1 |
| 11 | Currency Building ruin | 22.57056, 88.35028 | 59 x 55 m [M, nearest footprint] | Italianate shell with an open roofless court and Venetian windows | Invented arts hall; the roofless court suits a sealed Gate scene | A |
| 12 | Shaheed Minar | 22.56286, 88.34923 | 48 m [WP] | Lone fluted white column with two balconies on open grass | Keep place name | A |
| 13 | St Paul's Cathedral | 22.54417, 88.34667 | 76 x 35 m [M]; tower 61 m, nave 75 x 25 m [WP] | Pale Gothic with one square pinnacled tower | Keep as a church; no combat or Gate | A,W |
| 14 | Colonnaded museum | 22.55806, 88.35083 | Not isolated in OSM sample; estimate 100 m front [E] | Long white Ionic front around a cloistered court | Rename the institution | A,I |
| 15 | Domed corner department store | 22.5637, 88.3516 | Shares a 119 x 53 m block [M] | White neo-baroque corner with dome, clock and arched galleries | Invented shop name | A,T |
| 16 | Curved mansion block | 22.5655, 88.3505 [E] | 56 x 22 m [M, nearest footprint] | Art Nouveau curved corner with balconies | Generic "Mansions"; no office signs | A |
| 17 | New Market | 22.5607, 88.3532 | 161 x 138 m [M] | Red brick Gothic gables and a clock tower; covered lanes inside | Keep "New Market" as a place name; all stalls invented | A,T |
| 18 | Marble Palace | 22.58238, 88.36014 | Main block 29 x 20 m [M] | Neoclassical mansion behind a lawn with statues | Private house: alter and rename | A |
| 19 | Tagore house | 22.585, 88.3592 | 42 x 20 and 34 x 23 m blocks [M, unlabelled] | Red mansion with green shutters around a thakur dalan court | Refer to as heritage; university hidden; no real person as a character | A,I |
| 20 | Rajbari with thakur dalan | 22.596, 88.365 [E] | Typical block 24 x 15 m [M, unlabelled] | Arched worship hall facing a court, paired columns, lions on the gate | Use as type; invent the family | A,W |
| 21 | Idol makers' quarter | 22.6, 88.3614 | Lanes 1.5 to 3 m [E] | Straw and clay figures drying in lanes, tarpaulin, bamboo | Keep place name; people invented | W |
| 22 | Kalighat temple | 22.52028, 88.34208 | Compound 52 x 44 m [M] | Bengal curved-roof (aatchala) temple, silver-grey dome, tight lanes, flower stalls | Exterior and approach lane only; no sanctum or deity image | A,W |
| 23 | Dakshineswar temple | 22.655, 88.35778 | Main temple 14.2 m square, over 30 m high [WP]; court 130 x 78 m [M] | Nine-spired temple on a platform, twelve small Shiva temples along the river | Exterior and river view only | A,W |
| 24 | Riverside monastery | 22.6324, 88.35652 | 59 x 25 m [M]; 34.3 m high, 16 ha campus [WP] | Sandstone hall blending temple, church and mosque forms | Living religious order: generic name, no emblem, distant view from the river | A?,W,T |
| 25 | Modern white temple | 22.53056, 88.365 | About 49 x 24 m [M, unlabelled] | Pale carved sandstone and marble towers | Skip or build a different generic temple; family brand name removed | B,W,T |
| 26 | Jain garden temple | 22.59162, 88.37784 | About 17 x 13 m [M, unlabelled] | Mirror and glass mosaic, coloured pavilions, small pond | Exterior only, respectful, generic name | A,W |
| 27 | Nakhoda mosque | 22.57639, 88.35583 | 30 x 15 m [M, unlabelled]; two 46 m minarets, 25 smaller 30 to 36 m [WP] | Red sandstone and green domes above a packed bazaar street | Exterior and street only | A,W |
| 28 | Tipu Sultan mosque | 22.5653, 88.3518 | 36 x 25 m [M, unlabelled] | Many small green-white domes at a busy junction | Exterior only | A,W |
| 29 | Clock-tower synagogue | 22.57768, 88.35194 | 26 x 16 m [M, unlabelled]; 43 m spire [WD] | Red brick Italianate with a steeple | Exterior only, generic name | A,W,S1 |
| 30 | Howrah station | 22.58287, 88.34281 | 519 x 174 m including sheds [M] | Red brick, eight square towers, river front, taxi rank | Keep "Howrah station"; invented rail operator, no logos | A,I,S1 |
| 31 | Sealdah station | 22.56797, 88.3711 | 402 x 306 m including sheds [M] | Plain modern front, flyover, crowds | Same as above; simplify front | B-low,I,S1 |
| 32 | River ghat with colonnade | 22.55678, 88.3316 | Not found; pavilion estimate 30 x 12 m [E] | White Greek-Gothic pavilion with the cable bridge behind | Keep place name | A |
| 33 | Bathing ghats | 22.5663, 88.3398 | Not found; steps estimate 20 to 40 m wide [E] | Doric gateway, wide steps, bathers, ferry pontoons | Keep; bathers fully and modestly dressed or absent | A,W |
| 34 | Flower market | 22.584, 88.348 [E] | Lane market under the bridge, about 250 m [E] | Marigold heaps, baskets, tarpaulin, bridge overhead | Keep place name | - |
| 35 | Cricket ground | 22.56444, 88.34333 | 307 x 292 m [M] | Oval bowl with cantilever roof and six floodlight masts | Rename the stadium and change stand layout, roof and colours; all league and club marks removed | B,T |
| 36 | Football stadium | 22.56889, 88.40917 | 309 x 236 m [M]; pitch 105 x 70 m [WP] | Elliptical three-tier concrete bowl | Rename; altered roof | B,T |
| 37 | Maidan | 22.55139, 88.34722 | About 160 ha of open green [WP] | Flat grass, tram line along trees, goats, horses, football clubs' tents | Keep; club names invented. Best tower-gate skyline site | - |
| 38 | Lake park | 22.51102, 88.35971 | 78 ha total, 30 ha water [WP] | Long lake, footbridge, rowing boats, big trees | Keep; rowing club names invented | - |
| 39 | Science park | 22.54056, 88.39583 | Halls 76 x 38 m [M]; tilted dome 23 m [WP] | Shell auditorium, sphere, ropeway | Invented science centre with a new silhouette | B,I,T |
| 40 | New Town park | 22.59889, 88.46694 | 190 ha, 42 ha water [WP] | Large lake, boathouses, replica wonders | Rename; leave out the replica monuments | B,T |
| 41 | Gate ring at New Town | 22.57863, 88.47182 | 55 m high [WP]; plan 72 x 71 m [M]. Wikipedia's "220 m diameter" is wrong, probably the ring's circumference | Two crossing white arches carrying a glass ring over a junction | Replace with an original structure: an ideal invented Gate-watch ring | B,T |
| 42 | Old cemetery | 22.54657, 88.36039 | Not found; estimate 180 x 160 m [E] | Mossy pyramids, obelisks and domed tombs under trees | Keep quiet: no combat among graves; no real names on stones | A,W |
| 43 | Park Street | 22.553, 88.352 [E] | Street about 1 km, 18 to 20 m between fronts [E] | Neon, arcades, four to six storey mansion blocks, Christmas lights | Keep street name; every restaurant and shop invented | T |
| 44 | Book street and coffee hall | 22.57551, 88.36335 | Stalls about 1.5 to 2 m deep [E] | Endless green tin bookstalls on the footpath, colonnaded colleges | Keep street name; colleges and coffee house renamed | A,I,T |
| 45 | Wholesale bazaar | 22.582, 88.352 | Lanes 2 to 6 m [E] | Handcarts, bales, dense signs, wires, 4 to 6 storeys | Keep place name; shop names invented | T |
| 46 | Red-brick barrack flats | 22.568, 88.3575 [E] | About 31 x 19 m per block [M, unlabelled] | Three-storey red brick, green shutters | Keep as housing type | A |
| 47 | Docks | 22.5363, 88.3167 | Not found | Lock gates, swing bridge, cranes, brick warehouses | Generic invented dock; hosts existing Old Dockyard Gate | S1,I |
| 48 | Botanic garden banyan | 22.56056, 88.28694 | Garden 109 ha; tree over 330 m round [WP] | One tree that looks like a forest of prop roots | Invented garden institution | I |
| 49 | Tallah tank | 22.61, 88.37889 | 98 x 98 x 4.9 m tank, top 33.5 m [WP]; plan 100 x 100 m [M] | Huge riveted iron tank on a forest of columns | Outside view only; water supply is critical infrastructure | A,S1 |
| 50 | Planetarium | 22.54553, 88.34519 | Not found; estimate 35 m across [E] | White stupa-shaped dome | Rename; vary railings and finial | B,T |
| 51 | Tallest tower | 22.54835, 88.34975 | 65 floors [WP], 260 m [WD] | Slim lit slab over the Maidan | Do not copy: use an original tower of similar height | B,T |
| 52 | Elevated road | 22.545, 88.385 [E] | About 9 km with ramps [E] | Blue-white railings, trident lamps, long curves | Generic name | - |
| 53 | Trams and depots | 22.5645, 88.3510 (Esplanade) | Track 1,435 mm [WP]; 161 tram track segments still in OSM [M] | Two-car single-deck tram, wooden seats, overhead wire | Invented operator livery | A?,T |
| 54 | Metro | Lines across both banks | 38.56 km in Wikidata is out of date | Blue line underground; elevated viaducts to the south, east and New Town; tunnel under the river | Invented operator; station interiors generic | S1,I,T |
| 55 | Planned grid township | 22.58, 88.42 | Plots, wide verges, 2 to 4 storeys [E] | Quiet blocks, parks, tanks, office towers in the east | Keep place name | - |
| 56 | New high-rise township | 22.5894, 88.4748 | Arterials 40 to 60 m wide [E] | Glass offices, 15 to 40 storey housing, metro viaduct | Towers original; no company names | B,T |

**First ten to model:** 1, 5, 12, 6, 30, 2, 32, 17, 23, 53. They cover both banks, give the skyline, and carry almost no design-copyright risk.

**Gate tower sites that avoid worship, graves and defence.** Suggestions only; existing `gate.kolkata.*` IDs stay as they are.

| Site | Why |
|---|---|
| Maidan open grass, east side near the lone column | Visible from everywhere; the best single landmark tower |
| River warehouse strip south of the big bridge | Already canon, D rank |
| Old dock basin | Already canon, B rank, sealed |
| Disused tram depot | Enclosed yard, tracks, sheds; good low-rank site |
| Rail yard on the Howrah side | Gives the west bank its own Gate |
| Under a flyover loop in the east | Everyday traffic routed round a cordon |
| New Town junction | Replaces the real gate ring with our own Gate-watch structure |
| Wetland edge, east | Tower reflected in fish ponds; quiet, eerie, open |
| Roofless arts hall in the old business district | Indoor-outdoor Gate in a ruin shell |

## 4. Photo coverage

### 4.1 Wikimedia Commons, by landmark

Counts are JPEGs in the category and its subcategories (`deepcat` search) on 2026-12-29 [M]. The licence mix is from a random sample of up to 50 files each [M], so treat percentages as plus or minus about 14 points. The third figure is the share under CC0, public domain or CC BY. "godl-india" is the Indian government open data licence. Counts include interiors, events and museum objects, so they are upper limits. View verdicts are estimates. Across 74 categories and 3,464 sampled files, 60% were BY-SA, 28% CC BY, 11% CC0 or public domain and 2% Indian government licence [M].

| # | Commons category | JPEGs | Licence mix of sample | 6 MP+ / 2015+ / not share-alike | View verdict |
|---|---|---:|---|---|---|
| 1 | [Howrah Bridge](<https://commons.wikimedia.org/wiki/Category:Howrah_Bridge>) | 461 | BY-SA 74%, PD 10%, BY 10%, CC0 6% | 56% / 58% / 26% | Strong: all sides, day and night. Weak: underside, cross-section |
| 2 | [Vidyasagar Setu](<https://commons.wikimedia.org/wiki/Category:Vidyasagar_Setu>) | 366 | BY-SA 58%, BY 40%, PD 2% | 70% / 38% / 42% | Strong from Prinsep Ghat; approach ramps weaker |
| 3 | [Vivekananda Setu](<https://commons.wikimedia.org/wiki/Category:Vivekananda_Setu>) | 63 | BY-SA 72%, BY 26%, PD 2% | 48% / 56% / 28% | Enough for one truss bay plus repeats |
| 4 | [Nivedita Setu](<https://commons.wikimedia.org/wiki/Category:Nivedita_Setu>) | 30 | BY 66%, BY-SA 33% | 70% / 50% / 66% | Thin but the form is simple and repeats |
| 5 | [Victoria Memorial, Kolkata](<https://commons.wikimedia.org/wiki/Category:Victoria_Memorial,_Kolkata>) | 1950 | BY-SA 76%, BY 16%, PD 4%, CC0 4% | 74% / 78% / 24% | Strongest set in the city; all sides |
| 6 | [Writers' Building](<https://commons.wikimedia.org/wiki/Category:Writers'_Building>) | 206 | BY-SA 70%, PD 18%, BY 12% | 76% / 58% / 30% | Front strong; rear and courts weak |
| 7 | [Kolkata Town Hall](<https://commons.wikimedia.org/wiki/Category:Kolkata_Town_Hall>) | 31 | BY-SA 38%, BY 25%, PD 25%, CC0 9% | 58% / 25% / 61% | Front good; rear thin |
| 8 | [Calcutta High Court](<https://commons.wikimedia.org/wiki/Category:Calcutta_High_Court>) | 221 | BY-SA 66%, BY 16%, PD 14%, godl-india 4% | 74% / 64% / 30% | Front strong; courts restricted |
| 9 | [General Post Office, Kolkata](<https://commons.wikimedia.org/wiki/Category:General_Post_Office,_Kolkata>) | 117 | BY-SA 70%, BY 18%, PD 10%, CC0 2% | 80% / 56% / 30% | Corner strong |
| 10 | [Lok Bhavan, Kolkata](<https://commons.wikimedia.org/wiki/Category:Lok_Bhavan,_Kolkata>) | 121 | PD 46%, BY-SA 38%, CC0 10%, BY 6% | 50% / 14% / 62% | Gates good; many old images |
| 11 | [Currency Building, Kolkata](<https://commons.wikimedia.org/wiki/Category:Currency_Building,_Kolkata>) | 69 | BY-SA 82%, BY 14%, PD 4% | 86% / 68% / 18% | Good, including interior |
| 12 | [Shaheed Minar, Kolkata](<https://commons.wikimedia.org/wiki/Category:Shaheed_Minar,_Kolkata>) | 62 | BY-SA 58%, PD 32%, CC0 6%, BY 4% | 54% / 36% / 42% | Good all round; simple solid of revolution |
| 13 | [St. Paul's Cathedral, Kolkata](<https://commons.wikimedia.org/wiki/Category:St._Paul's_Cathedral,_Kolkata>) | 190 | BY-SA 68%, BY 26%, PD 6% | 70% / 66% / 32% | Good |
| 14 | [Indian Museum, Kolkata](<https://commons.wikimedia.org/wiki/Category:Indian_Museum,_Kolkata>) | 2931 | BY 52%, BY-SA 46%, CC0 2% | 72% / 56% / 54% | Building fair; the count is mostly museum exhibits |
| 15 | [Metropolitan Building (Kolkata)](<https://commons.wikimedia.org/wiki/Category:Metropolitan_Building_(Kolkata)>) | 52 | BY-SA 60%, BY 28%, PD 10%, CC0 2% | 64% / 48% / 40% | Fair; corner only |
| 16 | [Esplanade Mansions](<https://commons.wikimedia.org/wiki/Category:Esplanade_Mansions>) | 17 | BY-SA 94%, PD 5% | 82% / 29% / 5% | Thin |
| 17 | [New Market, Kolkata](<https://commons.wikimedia.org/wiki/Category:New_Market,_Kolkata>) | 79 | BY-SA 66%, BY 24%, PD 8%, CC0 2% | 80% / 48% / 34% | Exterior good, interior lanes fair |
| 18 | [Marble Palace (Kolkata)](<https://commons.wikimedia.org/wiki/Category:Marble_Palace_(Kolkata)>) | 16 | BY-SA 81%, PD 12%, BY 6% | 43% / 43% / 18% | Exterior only; photography inside is restricted |
| 19 | [Jorasanko Thakur Bari](<https://commons.wikimedia.org/wiki/Category:Jorasanko_Thakur_Bari>) | 122 | BY 64%, BY-SA 32%, godl-india 4% | 80% / 84% / 64% | Good |
| 20 | [Shobhabazar Rajbari](<https://commons.wikimedia.org/wiki/Category:Shobhabazar_Rajbari>) | 159 | BY-SA 68%, BY 30%, PD 2% | 78% / 68% / 32% | Good, much during Puja |
| 21 | [Kumortuli](<https://commons.wikimedia.org/wiki/Category:Kumortuli>) | 562 | BY-SA 94%, BY 6% | 84% / 84% / 6% | Very strong |
| 22 | [Kalighat Kali Temple](<https://commons.wikimedia.org/wiki/Category:Kalighat_Kali_Temple>) | 47 | BY-SA 44%, PD 29%, BY 21%, CC0 4% | 65% / 34% / 55% | Exterior fair; interior must not be used |
| 23 | [Dakshineswar Kali Temple](<https://commons.wikimedia.org/wiki/Category:Dakshineswar_Kali_Temple>) | 227 | BY-SA 70%, BY 24%, CC0 2%, PD 2%, godl-india 2% | 50% / 48% / 28% | Strong |
| 24 | [Belur Math](<https://commons.wikimedia.org/wiki/Category:Belur_Math>) | 362 | BY-SA 78%, CC0 10%, BY 10%, godl-india 2% | 84% / 60% / 20% | Good river views; photography inside restricted |
| 25 | [Birla Mandir, Kolkata](<https://commons.wikimedia.org/wiki/Category:Birla_Mandir,_Kolkata>) | 31 | BY-SA 58%, BY 41% | 87% / 77% / 41% | Fair |
| 26 | [Calcutta Jain Temple](<https://commons.wikimedia.org/wiki/Category:Calcutta_Jain_Temple>) | 327 | BY-SA 68%, BY 22%, PD 10% | 78% / 46% / 32% | Good |
| 27 | [Nakhoda Masjid](<https://commons.wikimedia.org/wiki/Category:Nakhoda_Masjid>) | 226 | BY-SA 90%, BY 6%, CC0 4% | 94% / 78% / 10% | Strong |
| 28 | [Tipu Sultan Mosque, Lenin Sarani](<https://commons.wikimedia.org/wiki/Category:Tipu_Sultan_Mosque,_Lenin_Sarani>) | 42 | BY-SA 52%, PD 21%, BY 19%, CC0 7% | 47% / 35% / 47% | Adequate |
| 29 | [Magen David Synagogue](<https://commons.wikimedia.org/wiki/Category:Magen_David_Synagogue>) | 106 | BY-SA 78%, BY 22% | 68% / 26% / 22% | Good |
| 30 | [Howrah railway station](<https://commons.wikimedia.org/wiki/Category:Howrah_railway_station>) | 335 | BY-SA 76%, CC0 12%, BY 8%, PD 2%, godl-india 2% | 74% / 82% / 22% | Front strong; platforms fair |
| 31 | [Sealdah railway station](<https://commons.wikimedia.org/wiki/Category:Sealdah_railway_station>) | 260 | BY-SA 82%, CC0 8%, BY 6%, PD 2%, godl-india 2% | 82% / 90% / 16% | Good |
| 32 | [Prinsep Ghat](<https://commons.wikimedia.org/wiki/Category:Prinsep_Ghat>) | 166 | BY-SA 78%, BY 12%, PD 8%, CC0 2% | 44% / 62% / 22% | Strong |
| 33 | [Babughat](<https://commons.wikimedia.org/wiki/Category:Babughat>) | 1065 | BY-SA 100% | 100% / 54% / 0% | Strong for ghat life |
| 34 | [Mullick Ghat Flower Market](<https://commons.wikimedia.org/wiki/Category:Mullick_Ghat_Flower_Market>) | 288 | BY-SA 80%, BY 20% | 92% / 56% / 20% | Very strong for props |
| 35 | [Eden Gardens](<https://commons.wikimedia.org/wiki/Category:Eden_Gardens>) | 149 | BY-SA 68%, PD 22%, BY 6%, no restriction 2%, CC0 2% | 52% / 56% / 30% | Good |
| 36 | [Vivekananda Yuba Bharati Krirangan](<https://commons.wikimedia.org/wiki/Category:Vivekananda_Yuba_Bharati_Krirangan>) | 95 | BY-SA 82%, CC0 8%, PD 6%, BY 4% | 86% / 40% / 18% | Good |
| 37 | [Maidan (Kolkata)](<https://commons.wikimedia.org/wiki/Category:Maidan_(Kolkata)>) | 170 | BY-SA 42%, BY 20%, PD 20%, godl-india 10%, CC0 8% | 52% / 52% / 48% | Good |
| 38 | [Rabindra Sarobar, Kolkata](<https://commons.wikimedia.org/wiki/Category:Rabindra_Sarobar,_Kolkata>) | 1474 | BY-SA 98%, BY 2% | 88% / 88% / 2% | Good |
| 39 | [Science City Kolkata](<https://commons.wikimedia.org/wiki/Category:Science_City_Kolkata>) | 5951 | BY 88%, BY-SA 12% | 92% / 56% / 88% | Count dominated by exhibits |
| 40 | [Eco Park, New Town](<https://commons.wikimedia.org/wiki/Category:Eco_Park,_New_Town>) | 281 | BY-SA 80%, CC0 12%, BY 8% | 82% / 92% / 20% | Good |
| 41 | [New Town Gate](<https://commons.wikimedia.org/wiki/Category:New_Town_Gate>) | 41 | BY 48%, BY-SA 43%, CC0 7% | 90% / 100% / 56% | Good |
| 42 | [South Park Street Cemetery](<https://commons.wikimedia.org/wiki/Category:South_Park_Street_Cemetery>) | 130 | BY-SA 48%, BY 48%, CC0 4% | 76% / 62% / 52% | Good |
| 43 | [Mother Teresa Sarani](<https://commons.wikimedia.org/wiki/Category:Mother_Teresa_Sarani>) | 987 | BY 72%, BY-SA 28% | 90% / 86% / 72% | Very strong |
| 44 | [College Street (Kolkata)](<https://commons.wikimedia.org/wiki/Category:College_Street_(Kolkata)>) | 1102 | BY-SA 56%, PD 20%, BY 12%, godl-india 8%, CC0 4% | 52% / 60% / 36% | Strong for stalls and street |
| 45 | [Burrabazar](<https://commons.wikimedia.org/wiki/Category:Burrabazar>) | 102 | BY-SA 84%, BY 12%, PD 4% | 56% / 46% / 16% | Good |
| 46 | [Bow Barracks](<https://commons.wikimedia.org/wiki/Category:Bow_Barracks>) | 33 | BY 60%, BY-SA 39% | 96% / 3% / 60% | Adequate; mostly before 2015 |
| 47 | [Kidderpore Dock](<https://commons.wikimedia.org/wiki/Category:Kidderpore_Dock>) | 50 | BY-SA 84%, BY 12%, PD 4% | 82% / 80% / 16% | Fair |
| 48 | [Acharya Jagadish Chandra Bose Indian Botanic Garden](<https://commons.wikimedia.org/wiki/Category:Acharya_Jagadish_Chandra_Bose_Indian_Botanic_Garden>) | 1176 | BY 62%, BY-SA 36%, CC0 2% | 92% / 32% / 64% | Strong |
| 49 | [Tala Tank](<https://commons.wikimedia.org/wiki/Category:Tala_Tank>) | 12 | BY-SA 91%, PD 8% | 83% / 91% / 8% | Weak |
| 50 | [Birla Planetarium, Kolkata](<https://commons.wikimedia.org/wiki/Category:Birla_Planetarium,_Kolkata>) | 46 | BY 78%, BY-SA 21% | 91% / 60% / 78% | Good |
| 51 | [The 42](<https://commons.wikimedia.org/wiki/Category:The_42>) | 64 | BY-SA 52%, BY 46%, CC0 2% | 80% / 98% / 48% | Enough; we are not copying it |
| 52 | [Maa Flyover](<https://commons.wikimedia.org/wiki/Category:Maa_Flyover>) | 193 | BY 90%, BY-SA 10% | 98% / 48% / 90% | Good |
| 53 | [Trams in Kolkata](<https://commons.wikimedia.org/wiki/Category:Trams_in_Kolkata>) | 177 | BY-SA 52%, BY 28%, PD 12%, CC0 6%, godl-india 2% | 54% / 38% / 46% | Good |
| 54 | [Kolkata Metro](<https://commons.wikimedia.org/wiki/Category:Kolkata_Metro>) | 1234 | BY-SA 44%, CC0 38%, BY 18% | 54% / 96% / 56% | Good for trains, viaducts |
| 55 | [Bidhannagar](<https://commons.wikimedia.org/wiki/Category:Bidhannagar>) | 12179 | BY 76%, BY-SA 22%, PD 2% | 94% / 54% / 78% | Large but polluted by museum events |
| 56 | [New Town, Kolkata](<https://commons.wikimedia.org/wiki/Category:New_Town,_Kolkata>) | 1564 | BY 38%, CC0 32%, BY-SA 28%, godl-india 2% | 66% / 88% / 70% | Good |

### 4.2 Commons, by everyday subject

| Commons category | JPEGs | Licence mix of sample | 6 MP+ / 2015+ / not share-alike |
|---|---:|---|---|
| [Streets in Kolkata](https://commons.wikimedia.org/wiki/Category:Streets_in_Kolkata) | 28880 | BY-SA 50%, BY 48%, PD 2% | 78% / 54% / 50% |
| [Residential buildings in Kolkata](https://commons.wikimedia.org/wiki/Category:Residential_buildings_in_Kolkata) | 2616 | BY-SA 76%, BY 18%, PD 6% | 82% / 72% / 24% |
| [Apartment buildings in Kolkata](https://commons.wikimedia.org/wiki/Category:Apartment_buildings_in_Kolkata) | 369 | BY 56%, BY-SA 44% | 86% / 50% / 56% |
| [Houses in Kolkata](https://commons.wikimedia.org/wiki/Category:Houses_in_Kolkata) | 1549 | BY-SA 88%, BY 12% | 92% / 80% / 12% |
| [Windows in Kolkata](https://commons.wikimedia.org/wiki/Category:Windows_in_Kolkata) | 0 or not found | - | - |
| [Street vendors in Kolkata](https://commons.wikimedia.org/wiki/Category:Street_vendors_in_Kolkata) | 47 | BY-SA 46%, BY 46%, PD 4%, CC0 2% | 82% / 40% / 53% |
| [Markets in Kolkata](https://commons.wikimedia.org/wiki/Category:Markets_in_Kolkata) | 779 | BY-SA 54%, BY 40%, PD 6% | 84% / 36% / 46% |
| [Taxi automobiles in Kolkata](https://commons.wikimedia.org/wiki/Category:Taxi_automobiles_in_Kolkata) | 307 | BY-SA 52%, BY 44%, CC0 4% | 82% / 48% / 48% |
| [Buses in Kolkata](https://commons.wikimedia.org/wiki/Category:Buses_in_Kolkata) | 200 | BY 58%, BY-SA 38%, CC0 4% | 86% / 70% / 62% |
| [Hand-pulled rickshaws in Kolkata](https://commons.wikimedia.org/wiki/Category:Hand-pulled_rickshaws_in_Kolkata) | 108 | BY-SA 70%, BY 30% | 68% / 34% / 30% |
| [Tram depots in Kolkata](https://commons.wikimedia.org/wiki/Category:Tram_depots_in_Kolkata) | 78 | BY-SA 84%, BY 12%, CC0 2%, no restriction 2% | 62% / 74% / 14% |
| [Ghats in Kolkata](https://commons.wikimedia.org/wiki/Category:Ghats_in_Kolkata) | 3280 | BY-SA 64%, BY 32%, CC0 2%, PD 2% | 86% / 64% / 36% |
| [Shyambazar](https://commons.wikimedia.org/wiki/Category:Shyambazar) | 341 | BY-SA 84%, BY 16% | 98% / 80% / 16% |
| [Bagbazar](https://commons.wikimedia.org/wiki/Category:Bagbazar) | 453 | BY-SA 86%, BY 12%, CC0 2% | 88% / 78% / 14% |
| [Ballygunge](https://commons.wikimedia.org/wiki/Category:Ballygunge) | 1670 | BY-SA 88%, BY 12% | 78% / 88% / 12% |
| [Kidderpore](https://commons.wikimedia.org/wiki/Category:Kidderpore) | 437 | BY-SA 66%, BY 28%, PD 6% | 78% / 88% / 34% |
| [Garden Reach](https://commons.wikimedia.org/wiki/Category:Garden_Reach) | 603 | godl-india 68%, BY-SA 12%, PD 8%, CC0 8%, BY 4% | 20% / 80% / 20% |
| [East Kolkata Wetlands](https://commons.wikimedia.org/wiki/Category:East_Kolkata_Wetlands) | 0 or not found | - | - |
| [Aerial photographs of Kolkata](https://commons.wikimedia.org/wiki/Category:Aerial_photographs_of_Kolkata) | 339 | BY-SA 56%, PD 32%, BY 10%, CC0 2% | 92% / 56% / 44% |

Zero means that no category with that exact name exists, not that there are no pictures.

**Weak spots:** Tallah tank, curved mansion block, station and dock backs, rear courts, plain modern flats seen straight on, rooftops, wiring, ground surfaces, stair halls and ordinary interiors.

### 4.3 What share-alike means for us

| Use | Consequence |
|---|---|
| Look at a photo, note proportions and colours, model by hand | No licence duty for facts and ideas. Do not trace a photo's composition or paint over it. Log the URL |
| Crop or straighten it into a texture, or derive normal and roughness maps | This is an adaptation. That texture and its derived maps must be offered under BY-SA with credit and a note of changes |
| Rebuild a mesh from many BY-SA photos (photogrammetry) | Treat the mesh and texture as BY-SA too |
| Does the whole game become BY-SA? | Probably not: a game is closer to a collection of separate works, and [Creative Commons says the larger work may be under other terms](https://wiki.creativecommons.org/wiki/ShareAlike_interpretation). It is untested for games and depends on the country |
| Copy protection | [BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en) section 2(a)(5) and 3(b)(3) forbid technical measures that restrict the licensed rights. This sits badly with encrypted packages or store DRM. CC BY 4.0 has a similar clause [R] |
| Faces, plates, logos, murals in the photo | Not covered by the photo licence at all |

Also: many files are older licence versions (2.0, 3.0), whose terms differ. Record the exact version for each file. "Public domain" on Commons can be country-specific: check the tag.

### 4.4 Other image sources

| Source | Finding | Use |
|---|---|---|
| Mapillary | Images are [CC BY-SA](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) (page seen only through search; direct reading was refused). A [2025 study](https://isprs-annals.copernicus.org/articles/X-5-W2-2025/209/2025/) used it for central Kolkata footpaths, so coverage exists. **Kolkata count unverified**: the API needs an account token | Best source for ordinary street rhythm. Look only. Owner can browse the site |
| KartaView | [CC BY-SA 4.0](https://wiki.openstreetmap.org/wiki/KartaView). Site answered; its image API did not, so Kolkata coverage is unverified | Look only |
| Poly Haven | 878 textures [M], CC0. Matches found by name and tag: plaster 73, brick 112, asphalt 22, corrugated 14, shutter 6 (`painted_metal_shutter`, `rusty_metal_shutter`, `wood_shutter`, `worn_shutter`...), damp or moss 73 | Main base layer; project already uses 44 |
| ambientCG | 2,075 materials [M], CC0. Asphalt 151, paving 179, marble 85, corrugated 17, leaking stains 43, manholes 12, shutters 0 | Damp stains, manholes and marble |
| Survey of old public-domain photos on Commons | Old images of ghats, New Market and port have their own categories | Period facts only |
| Google Maps, Earth, Street View, stock sites | Not allowed as sources | Do not use |

**What CC0 libraries lack:** Bengal louvred shutters, local window grilles, red cement floors, lime plaster failing in the monsoon way, local kerbs and drains, stall and signboard forms. That gap defines the shopping list.

**Provenance.** Keep a reference log with URL, author, licence and version, date seen, and "reference" or "pixels used". Only the second group appears in credits.

## 5. Ordinary streets and buildings

Dimensions are estimates [E] unless marked. OSM carries `width` tags on only a few Kolkata streets: residential median 3.0 m (10th to 90th percentile 1.5 to 4.5 m, 45 ways), tertiary median 5.0 m (4 to 6 m, 32 ways), primary 12 m (21 ways) [M]. That small sample supports the lane widths below. Height limits by road width exist in the [2009 building rules](https://legitquest.com/act/kolkata-municipal-corporation-building-rules-2009/b006): roads of 5 to 7 m allow up to 12.5 m, and 7 to 9 m up to 15.5 m, but the extract is partial and later amended.

| # | Type | Where and when | Street | Building | Skin and details | Street life |
|---|---|---|---|---|---|---|
| 1 | **North lane** | Bagbazar, Shyambazar, Kumortuli; 1850-1930 | 1.5 to 3.5 m, no footpath, open side drain | 2 to 3 storeys, 3.6 to 4.2 m each; fronts 5 to 9 m, no gaps | Lime plaster over thin brick, ochre, faded pink, blue; green louvred shutters (khorkhori); raised front ledge (rawak); iron balcony on brackets; plants rooting in cracks | Handcarts, cycles, cats, washing, tube well, wire bundles 4 to 6 m up |
| 2 | **Mansion street** | Shobhabazar, Pathuriaghata; 1780-1900 | 4 to 7 m | 2 to 3 tall storeys, 4.5 to 5.5 m; fronts 20 to 40 m; court with arched hall | Paired columns, stucco urns, stained-glass fanlights, part ruined, part let to workshops | Taxis parked, small shops cut into the plinth |
| 3 | **Wholesale bazaar** | Burrabazar; 1880-1960 | 2 to 6 m, often filled by stalls | 4 to 6 storeys, 3.3 to 4 m | Stacked balconies closed in with sheet metal, vertical signs, tarpaulins, exposed pipes | Porters, handcarts, bales, few cars |
| 4 | **Colonial commercial avenue** | Esplanade, Dalhousie square, Park Street; 1880-1940 | 18 to 30 m with 3 to 5 m arcaded footpath | 4 to 6 storeys, 4 to 4.8 m, corner domes | Red brick with cream dressings or painted stucco; arcades; long balconies | Buses, taxis, tram tracks, hawkers in the arcade |
| 5 | **South middle-class street** | Ballygunge, Bhowanipore, Kalighat; 1930-1960 | 6 to 9 m, 1.2 to 2 m footpath | 2 to 4 storeys, 3 to 3.3 m; small side gaps | Rounded Art Deco balconies, horizontal bands, sunshades, mosaic cement floors, patterned iron grilles | Krishnachura and neem trees, cars at the kerb, tea stall |
| 6 | **Walk-up flats** | Everywhere; 1970-2000 | 4 to 7 m | 4 storeys plus water-tank room, 2.9 to 3 m | Flat plaster, projecting sunshades, box grilles, black or white plastic tanks, stained below every pipe, ground-floor shops | Scooters, AC units, dish aerials, cables |
| 7 | **Refugee-colony lane** | Jadavpur, Bijoygarh, Behala; 1950s onward | 2.5 to 4.5 m | 1 to 3 storeys rebuilt plot by plot, 2.8 to 3 m | Bare or half-plastered brick, tin shades, small gardens, pond at the lane end | Cycles, cycle vans, coconut and banana. **Best model for Nabapara** |
| 8 | **Bustee** | Canal and rail edges, Howrah | 0.9 to 2 m paths | 1 to 2 storeys, 2.3 to 2.7 m | Brick to sill, bamboo mat or sheet above; clay tile or corrugated roof; shared taps | Dignified, busy, clean where people clean it; no poverty spectacle |
| 9 | **Mill and warehouse belt** | Howrah bank, Cossipore, Kidderpore; 1860-1930 | 6 to 10 m, broken concrete | Long sheds 6 to 9 m to eaves, saw-tooth roofs, 25 to 35 m chimneys | Exposed red brick, small arched windows, rusted sheet, trees growing from walls | Lorries, workers on cycles, river jetties |
| 10 | **Planned township** | Salt Lake; 1970 onward | 9 to 15 m with 2 to 4 m planted verge | 2 to 4 storeys on own plots, 3 m | Painted plaster, porches, low walls, many individual designs | Quiet, trees, parks, puja ground, cycle rickshaws |
| 11 | **New high-rise corridor** | New Town, eastern bypass; 2000 onward | 40 to 60 m with service roads | 15 to 40 storeys, 3 m housing, 4 m offices | Painted concrete frame, balcony stacks, curtain glass, podium parking, metro viaduct 10 to 14 m up | App bikes, buses, empty plots, construction hoardings |
| 12 | **River edge** | Strand Road, ghats, Belur, Howrah | 10 to 15 m road with rail line beside it | Pavilions, warehouses, steps 20 to 40 m wide | Mud line on steps, algae, iron pontoons, banyan roots | Bathers modestly dressed, ferries, flower sellers |

**Shared street kit, in build order:** concrete and iron-lattice electric poles with tangled cable bundles; meter boxes; blue-white painted kerbs and railings; open drain and slab covers; cast covers; tube well; roadside shrine kept generic and respectful; tea stall with clay cups; bamboo and tarpaulin stall; roll shutters; tin bookstall; hand-painted signs in Bengali, English and Hindi with invented names; municipal waste cart; police guard rail; tram pole and overhead wire; club room with carrom board.

**Vehicles, unbranded:** rounded 1950s-style yellow saloon taxi with an original body; blue-yellow and older wood-bodied buses; green-yellow LPG three-wheelers on fixed routes; e-rickshaw; cycle rickshaw; hand-pulled rickshaw (parked, or treated carefully); goods van; scooters; ferry; tram. Saloon taxis were [projected at about 3,000 by the end of 2026](https://business-standard.com/india-news/around-1500-yellow-taxis-in-wb-to-be-phased-out-by-end-of-next-year-125010400263_1.html). Tram sources conflict: [two routes](https://en.wikipedia.org/wiki/Trams_in_Kolkata) reported, a one-route plan in 2024, and a [2026 revival plan](https://organiser.org/2026/07/02/360621/bharat/kolkata-trams-set-for-major-revival-ac-coaches-battery-power-and-new-routes-planned/). An alternate 2042 can simply keep both.

**Vegetation:** banyan and peepal (including saplings in walls), krishnachura (red, April to June), radhachura (yellow), neem, debdaru, rain tree, coconut, banana, kochu and water hyacinth on ponds.

**Light and weather:** haze-softened winter sun, white pre-monsoon glare, dark monsoon skies with waterlogged streets, sodium-to-white mixed lamps at night. The examination date of 2 February falls in the dry, hazy, mild season, so make **winter haze the default** and monsoon the second set.

## 6. The owner's shopping list: first batch

Only things that free sources do not cover well. In order of value. Any item can be skipped by using its prompt instead.

**Rules for every photo**

- Phone main lens, 1x. Never ultra-wide, never zoom, no filter or beauty mode, no HDR effect if it can be turned off. Original files (12 MP or more, JPEG or RAW), not sent through a chat app that shrinks them.
- Bright overcast or open shade. No direct sun, flash or wet shine unless the item asks.
- Hold the phone parallel to the wall or directly above the ground. Fill the frame.
- Put a 30 cm ruler or an A4 sheet at the edge of **one** frame for scale.
- No faces, number plates, brand names, house numbers, posters, or religious images.
- Stand in public places or have the occupant's permission. Not from a carriageway or railway. **Do not photograph bridges, metro, stations, port, police or army sites.**
- The owner must have taken the picture personally, or have the photographer's written permission.

| # | Subject | What to photograph | How many |
|---:|---|---|---:|
| 1 | **Old plaster wall** | Patches 1.5 to 2 m wide, square on from 2 m: one sound ochre, one faded pink or blue, one flaking to brick, one black with monsoon damp at the foot | 4 walls x 3 overlapping |
| 2 | **Louvred shutter** (khorkhori) | One old green window, square on from 2 m, shutters closed, then half open; close-up of slats and hinge at 40 cm; same for one tall door | 8 |
| 3 | **Whole old lane house** | Straight on from across the lane at chest height, upright phone, overlapping frames by half; then ledge, balcony bracket and cornice close | 2 houses x 12 |
| 4 | **1970s to 1990s flats** | Straight on from across the road, 10 to 15 m, whole front, then one flat's window, sunshade, grille and pipe stains from the opposite roof or stair | 2 buildings x 8 |
| 5 | **Window and balcony grilles** | Square on from 1.5 m, against a plain curtain or sky if possible; also one collapsible gate, open and shut | 6 patterns |
| 6 | **Lane surface and drain** | Straight down at 1.6 m: cement lane, broken tar, brick-on-edge, drain with slab, cast covers without words | 5 surfaces x 4 |
| 7 | **Footpath and painted kerb** | Straight down for paving; side on from 1.5 m for the painted kerb; one worn, one newly painted | 8 |
| 8 | **Wires, poles and meter boxes** | One pole from 8 m, square on, against pale sky; top of pole; a wall of meters; cable crossing the lane from below | 10 |
| 9 | **Red cement floor and stair** | Straight down from 1.6 m, dry and unwaxed patch; black border; stair side view; also one mosaic-chip floor | 8 |
| 10 | **Rooftop** | From a safe roof with permission: parapet, tank stand, stair room, roof surface straight down, view over neighbouring roofs without people | 12 |
| 11 | **Shop front, shut and open** | Roll shutter square on from 3 m; wooden plank shutter; tea stall counter; tarpaulin and bamboo joints. No names visible | 10 |
| 12 | **One continuous lane walk** | 60 to 90 seconds, 4K, phone level, slow, early morning when empty; then 60 stills every half step along one wall for our own 3D reconstruction | 1 video, 60 stills |

**If only three can be done: 3, 2 and 12.**

**Send to:** a local folder on D: outside the repository, one sub-folder per item number. Raw photos stay out of the public repository because they may show homes and location data; strip location data before anything is committed. Processed textures need a home that survives a disk wipe, such as a release attachment or a separate asset store: **open question for the owner.**

### Ready-to-paste prompts, if a photo is not possible

Use a generator whose terms allow commercial use, and record tool, date and prompt in `Docs/ART_PROVENANCE.md`. Do not name real buildings, brands or artists, and do not upload anyone else's photo as a guide. Generated pictures are plausible, not accurate: check them against Commons. Ask for 2048 x 2048 or larger. "Tileable" is often not truly seamless, so check the edges by offsetting the picture by half.

1. **Plaster.** `Seamless tileable texture, orthographic front view of an old lime plaster wall in Kolkata, faded ochre distemper, hairline cracks, small patches flaked away to thin red-orange brick, soft vertical rain stains, slight green-black damp, perfectly flat even diffuse light, no shadows, no perspective, no objects, no text, uniform detail to all edges, covers 2 metres by 2 metres, photorealistic albedo map, 4K` (Repeat with "faded pink", "pale blue", and "black monsoon damp rising from the bottom".)
2. **Shutter.** `Orthographic reference sheet of an old Bengal louvred timber window, bottle green peeling paint, two leaves each with an upper and a lower panel of horizontal movable slats, central control rod, iron hinges and hook, shown closed, half open and fully open side by side, front view only, neutral grey background, even studio light, no text, no people, photorealistic`
3. **Lane house.** `Orthographic architectural elevation, photorealistic, of an ordinary three-storey terraced house in an old north Kolkata lane, about 7 metres wide and 11 metres high, lime plaster in faded yellow, green louvred shutters, raised cement sitting ledge beside the door, narrow cast-iron balcony on brackets at first floor, simple cornice, small peepal sapling in a crack, rainwater pipe, even overcast light, no perspective, no shadows, no people, no signs, no text, plain background`
4. **Flats.** `Orthographic front elevation, photorealistic, four-storey walk-up apartment block, India, 1980s, painted cement plaster in pale cream with dark rain streaks, projecting concrete sunshades, box window grilles, small balconies with washing lines, outside drain pipes, black water tanks on the roof, ground floor with closed roller shutters, overcast flat light, no people, no text, no logos`
5. **Grilles.** `Reference sheet of eight different Indian mild-steel window grille patterns from the 1950s to 1980s, each a 1.2 metre square panel, geometric and floral bar designs, flat black silhouette on pure white, exact front view, even spacing, no text` (Clean black on white can become opacity masks directly.)
6. **Lane surface.** `Seamless tileable top-down texture of a worn cement lane in an old Indian city, patched concrete, fine cracks, damp dark joints, a little grit, no leaves, no litter, no markings, flat diffuse light, no shadows, 2 metres by 2 metres, photorealistic albedo, 4K` (Repeat with "herringbone brick on edge" and "broken tar over old brick".)
7. **Footpath.** `Seamless tileable top-down texture of an Indian city footpath, interlocking grey and dull red concrete pavers, uneven joints with dirt, some chipped, flat diffuse light, no shadows, no objects, 2 metres by 2 metres, photorealistic albedo, 4K` and `Horizontal strip texture, front view of a concrete street kerb painted in alternating blue and white blocks, scuffed and dusty, tileable left to right, flat light, no text`
8. **Wires.** `Reference sheet, photorealistic, Indian street electricity pole in concrete, front, side and top detail views, bundles of black cables, ceramic insulators, small grey junction boxes, coiled spare cable, plain light grey background, even light, no signs, no text, no logos`
9. **Floor.** `Seamless tileable top-down texture of an old polished red oxide cement floor from a Bengal house, deep brick red, subtle trowel marks, fine crazing, worn paler path, flat diffuse light, no reflections, no shadows, 2 metres by 2 metres, photorealistic albedo, 4K` (Repeat with "grey terrazzo with black and white marble chips".)
10. **Roof.** `Reference sheet, photorealistic, flat roof of an old Kolkata house, waist-high plastered parapet with moss, black plastic water tank on brick piers, small stair room with tin door, clothes line, cracked lime terracing, four views on neutral background, overcast light, no people, no text`
11. **Shop front.** `Orthographic front view, photorealistic, row of three small closed shops in an Indian lane, one rusty grey roller shutter, one blue wooden plank shutter, one tea stall with clay cups on a cement counter and a tarpaulin on bamboo poles, blank painted signboards with no writing, flat overcast light, no people, no logos`
12. **Lane.** `Five consistent views of the same narrow old Kolkata lane, about 3 metres wide, early winter morning haze, two and three storey plaster houses in ochre, pink and blue, green louvred shutters, open side drain, overhead cables, bicycle against a wall, no people, no vehicles, no readable text, eye-level, photorealistic concept reference` (Mood reference only. It cannot replace a real scan.)

**Not requested, on purpose:** landmarks, bridges, temples, stations, trams, taxis and skyline. Free reference is enough. A second batch (interiors of an ordinary flat, school room, market produce, monsoon versions, night signs) should wait until batch one has been used in a street.

## 7. Decisions and open points

**Owner decisions**

1. Accept the naming line: real names for places, invented names for institutions, operators and businesses?
2. Accept replacing the seven to eight recent designs with originals?
3. Keep trams, yellow saloon taxis and hand-pulled rickshaws in 2042?
4. Which of the twelve photo items can be supplied, and can the owner actually reach these streets? If not, use the prompts.

**Not verified**

- Mapillary and KartaView coverage of Kolkata, in numbers.
- Which facades each Commons category really covers; nobody has opened the files yet.
- Heights of the court, museum, synagogue, stadiums and several others; footprints marked "unlabelled".
- Copyright dates and architects of codes "A?" and "B".
- Storey heights and most lane widths: estimates.
- Trademark registry; the geospatial negative list; legal position of 3D models in India.

**Suggested next step:** open 20 to 30 Commons pages for one lane type and one landmark, record them in a reference log, and build both in Unreal before widening the list.

*Method: Commons `deepcat` search with a random sample of 50; Wikipedia, Wikidata and Overpass API reads; web pages cited above. All requests used a generic client name. One 1.7 MB research PDF on Tokyo was saved automatically by the page-reading tool and was not used.*
