"""The name rule (section 4.2 step 3). An allow-list by class AND by form.

A name survives only when its feature class may carry a name, the text has an allowed public-place
form for that class, and no blocked word is in it. Everything else is dropped before any file that
leaves this computer is written. The same blocked list is run again over the finished pack.
"""
import re

# A road name must END in a road word (a direction, number, "Ramp" or a bracket may follow), so that
# "Rose Garden Vista", a block of flats, does not pass because "garden" is in it.
ROAD = (r"(road|rd|street|st|lane|ln|avenue|ave|sarani|row|path|pl|place|sq|square|gali|galli|"
        r"bye ?-?pass|bypass|bylane|by ?-?lane|bye lane|link|expressway|highway|flyover|bridge|setu|crossing|connector|"
        r"approach|esplanade|strand|sadak|sarak|marg|para|bagan|park|terrace|more|chowk|ghat|corridor|promenade|"
        r"drive|boulevard|circle|circus|roundabout|underpass|overpass|embankment|block)"
        r"( (north|south|east|west|extension|extn|ramp|flyover|underpass|\d+|[a-z]))?( ?\(.*\))?$|"
        r"^street (no\.? ?|number ?)?\d+$|^trunk road|\b(nh|sh|ah|state highway|national highway) ?-?\d+")
ROAD_BN = "রোড|স্ট্রিট|স্ট্রীট|ষ্ট্রীট|লেন|সরণি|সরণী|অ্যাভিনিউ|এভিনিউ|এভেনিউ|রাস্তা|পথ|সেতু|ব্রিজ|উড়ালপুল|ঘাট|বাইপাস|রো|স্কোয়ার|প্লেস|পাড়া|মোড়"
WATER = r"(river|canal|khal|jheel|jhil|bheri|lake|sarobar|sarovar|dighi|creek|ganga|hooghly|channel|nullah)( no\.? ?\d+)?$"
WATER_BN = "নদী|খাল|ঝিল|ভেড়ি|লেক|সরোবর|দিঘি|দীঘি|গঙ্গা|হুগলি"
PARK = r"(park|garden|gardens|udyan|maidan|square|uddyan|udayan|kanan)( no\.? ?\d+)?$"
PARK_BN = "পার্ক|উদ্যান|ময়দান|বাগান|স্কোয়ার|কানন"

ALLOW = {
    "road": (ROAD, ROAD_BN), "bridge": (ROAD, ROAD_BN), "water": (WATER, WATER_BN),
    "waterway": (WATER, WATER_BN), "park": (PARK, PARK_BN), "ghat": (r"^[a-z .\-]+ ghat$", "ঘাট$"),
    "area": (None, None),        # place=suburb and similar: the class itself is the allow-list
}

# Institutions, businesses, dwellings, worship, people contact data, military and utility sites.
BLOCKED = re.compile(
    r"\b(school|vidyalaya|vidyapith|vidyamandir|college|university|institute|academy|coaching|tuition|"
    r"hospital|clinic|nursing|medical|pharmacy|dispensary|diagnostic|doctor|dr\.|"
    r"pvt|ltd|limited|llp|company|corporation|enterprise|enterprises|industries|factory|"
    r"mills?|works|godown|warehouse|shop|store|stores|mart|mall|market complex|showroom|hotel|lodge|"
    r"restaurant|cafe|bar|dhaba|sweets|bank|atm|office|"
    r"apartments?|residency|residence|housing|towers?|enclave|villa|bhavan|bhaban|bhawan|bari|house|"
    r"society|association|club|sangha|sangh|samity|samiti|"
    r"temple|mandir|mosque|masjid|church|gurudwara|dargah|mazar|"
    r"army|military|cantonment|defence|police|jail|prison|"
    r"library|institution|co-?operative|sporting|sarbojaneen|memorial|sluice|shamshan|crematorium|burial|kmda|"
    r"lamp|compound|quarters|driveway|seating|heights|city centre|"
    r"petrol|pump|power ?house|substation|water ?works|treatment|"
    r"private|gate ?no|parking|wipro|tcs|infosys|cognizant|reliance|tata|birla|google|amazon|itc|"
    r"metro cash|big ?bazar|spencer|dlf|unitech|godrej|merlin|ambuja|cesc)\b|"
    r"https?:|www\.|@|\+?\d[\d \-]{7,}\d|"
    "বিদ্যালয়|স্কুল|কলেজ|হাসপাতাল|মন্দির|মসজিদ|গির্জা|ক্লাব|সংঘ|ব্যাংক|ব্যাঙ্ক|হোটেল|কোম্পানি|লিমিটেড|আবাসন",
    re.IGNORECASE)

# Old monuments whose real name may be shown. Empty until the owner answers decision 6.
APPROVED_MONUMENTS = {}

LATIN = re.compile(r"^[A-Za-z0-9 .,'()/&\-\u2013\u2019\u00c0-\u017f]+$")
BENGALI = re.compile(r"^[\u0980-\u09ff\u200c\u200d0-9 .,'()/\-\u2013]+$")


def _clean(text):
    return re.sub(r"\s+", " ", (text or "").replace("\u00a0", " ")).strip()


# Old public street names that contain a blocked word but name no living institution.
WELL_KNOWN = {"College Street", "College Row", "Church Lane", "Strand Bank Road", "Old Post Office Street"}
GENERIC = re.compile(r"^(the )?(local |service |private |foot |main )?(road|lane|street|park|garden|lake|jheel|flyover|bridge|path|ghat|square|canal)\.?$", re.I)


def blocked(text):
    return bool(BLOCKED.search(text))


def allowed(kind, text, bengali=False):
    text = _clean(text)
    if not bengali and kind in ("road", "bridge") and text in WELL_KNOWN:
        return text
    if not text or len(text) > 60 or blocked(text) or GENERIC.match(text) or kind == "water" and "'s" in text:
        return ""
    if not (BENGALI if bengali else LATIN).match(text):
        return ""
    form = ALLOW[kind][1 if bengali else 0]
    if form is None:
        return text if any(c.isalpha() for c in text) else ""
    if bengali:
        return text if re.search(form, text) else ""
    return text if re.search(rf"(?:\b|^)(?:{form})", text, re.IGNORECASE) else ""


def pick(kind, tags):
    """(English, Bengali) names that pass, either may be empty."""
    name, en, bn = (tags.get(k) or "" for k in ("name", "name:en", "name:bn"))
    # One blocked spelling blocks the feature: "XYZ School Road" in any script is dropped whole.
    if any(blocked(_clean(t)) and _clean(t) not in WELL_KNOWN for t in (name, en, bn)):
        return "", ""
    return (allowed(kind, en) or allowed(kind, name),
            allowed(kind, bn, True) or allowed(kind, name, True))
