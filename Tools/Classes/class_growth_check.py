#!/usr/bin/env python3
"""Paper check for Docs/CLASSES_AND_STATUS.md: class data, examination room, awakening offers, growth
and the cost of defeat (ENDLESS_TOWER.md 2.4) over 200 seeds for careful, average and reckless climbers.
Since 30 December 2026 the climb is fitted to the owner's record: when the player begins, the best people alive stand at
floor 20 and 21. The script plays that history too: 2,000 national crews from January 2032 to June 2044 (ENDLESS_TOWER.md 3.8).

Standard library only, one process, about a minute. Integers for every rule; floats only in the simulated people.
  python Tools/Classes/class_growth_check.py            check everything and print the results
  python Tools/Classes/class_growth_check.py --tables   print the class tables used in the document
This is a model. It is not the game's rules code, and its players are simple invented policies.
"""
import random
import statistics as st
import sys

DIMS = ["output", "precision", "range", "duration", "perception", "coordination"]
SIGNALS = ["study", "craft", "bodywork", "people", "order", "making", "resolve", "senses",
           "care", "steadfastness", "restraint", "resourcefulness", "attentiveness"]
P, J, A, V, K = "prithvi", "jala", "agni", "vayu", "akasha"
TATTVA = [P, J, A, V, K]

# id: (name, family, two tattvas, dimension points per level, [signal weights, sum 10], three skills)
# skill: (name, charge k, stamina k, cooldown s, startup, active, recovery ticks, reach m, damage k, protect k, control k)
C = {
 "bastukar": ("Bastukar", "karigar", (P, K), (6, 6, 4, 8, 5, 7), dict(craft=4, study=2, order=1, steadfastness=3), [
   ("Raise Buttress", 15, 0, 8, 12, 6, 14, 6, 0, 50, 10), ("Load Line", 25, 0, 15, 18, 10, 18, 10, 30, 0, 60), ("Keystone Ward", 45, 0, 50, 30, 10, 24, 4, 0, 200, 20)]),
 "ispatkar": ("Ispatkar", "karigar", (A, P), (8, 6, 4, 6, 4, 8), dict(craft=4, bodywork=3, resolve=1, resourcefulness=2), [
   ("Quench Blow", 15, 9, 8, 14, 5, 18, 2, 60, 0, 0), ("Crucible Spill", 25, 0, 15, 20, 8, 20, 5, 60, 0, 30), ("Folded Steel", 45, 0, 50, 28, 6, 22, 8, 120, 90, 0)]),
 "tanabana": ("Tanabana", "karigar", (V, K), (5, 7, 7, 4, 6, 7), dict(making=5, craft=1, senses=1, resourcefulness=3), [
   ("Shuttle Drone", 15, 0, 8, 10, 6, 12, 14, 45, 0, 12), ("Weft Net", 25, 0, 15, 18, 6, 18, 12, 0, 0, 90), ("Sky Loom", 45, 0, 50, 30, 10, 24, 16, 140, 0, 65)]),
 "sluicewright": ("Sluicewright", "karigar", (J, P), (7, 5, 7, 6, 4, 7), dict(craft=3, order=4, bodywork=1, steadfastness=2), [
   ("Open Valve", 15, 0, 8, 12, 12, 16, 9, 50, 0, 8), ("Counterflow", 25, 0, 15, 16, 10, 18, 8, 30, 0, 60), ("Flood Gate", 45, 0, 50, 32, 14, 26, 14, 150, 0, 60)]),
 "taritkar": ("Taritkar", "karigar", (V, A), (8, 6, 6, 4, 6, 6), dict(study=3, craft=2, senses=2, attentiveness=3), [
   ("Earth Fault", 15, 0, 8, 10, 4, 14, 10, 58, 0, 0), ("Relay Step", 25, 10, 15, 8, 6, 14, 12, 55, 15, 20), ("Load Shed", 45, 0, 50, 30, 6, 26, 14, 180, 0, 30)]),
 "splintwright": ("Splintwright", "karigar", (J, P), (4, 8, 4, 7, 6, 7), dict(craft=3, study=2, people=2, care=3), [
   ("Quick Brace", 15, 0, 8, 10, 4, 12, 8, 0, 58, 0), ("Pacer Pulse", 25, 0, 15, 14, 6, 14, 10, 0, 45, 45), ("Walking Frame", 45, 0, 50, 26, 6, 20, 6, 90, 120, 0)]),
 "gatikar": ("Gatikar", "karigar", (V, P), (7, 5, 6, 6, 4, 8), dict(craft=3, bodywork=2, order=3, resourcefulness=2), [
   ("Ratchet Rush", 15, 10, 8, 12, 8, 18, 7, 55, 0, 6), ("Flywheel", 25, 0, 15, 14, 20, 16, 2, 50, 45, 0), ("Last Tram", 45, 0, 50, 34, 16, 24, 14, 175, 0, 40)]),
 "lathi_hand": ("Lathi Hand", "rakshi", (V, P), (7, 7, 6, 6, 5, 5), dict(bodywork=3, resolve=4, restraint=3), [
   ("Long Arc", 12, 12, 8, 12, 6, 16, 3, 58, 0, 0), ("Twirl Guard", 20, 10, 15, 8, 40, 12, 2, 30, 60, 0), ("Hundred Steps", 40, 20, 50, 22, 60, 26, 4, 215, 0, 0)]),
 "dhalbahak": ("Dhalbahak", "rakshi", (P, J), (5, 4, 4, 8, 7, 8), dict(bodywork=2, resolve=2, people=2, steadfastness=4), [
   ("Shield Step", 12, 10, 8, 8, 8, 14, 3, 25, 33, 0), ("Stand Behind Me", 20, 0, 15, 8, 50, 12, 4, 0, 95, 0), ("Rooted Wall", 40, 0, 50, 24, 10, 20, 6, 0, 180, 40)]),
 "kushtigir": ("Kushtigir", "rakshi", (P, V), (8, 6, 4, 7, 5, 6), dict(bodywork=6, resolve=2, restraint=2), [
   ("Clinch", 12, 10, 8, 8, 5, 16, 2, 20, 0, 38), ("Throw Through", 20, 15, 15, 14, 8, 20, 2, 70, 0, 25), ("Ring of Dust", 40, 20, 50, 24, 12, 28, 5, 150, 0, 70)]),
 "ribbonblade": ("Ribbonblade", "rakshi", (V, A), (8, 7, 7, 4, 5, 5), dict(bodywork=4, making=2, senses=2, attentiveness=2), [
   ("Uncoil", 12, 10, 8, 10, 6, 18, 4, 60, 0, 0), ("Silver Circle", 20, 15, 15, 12, 24, 18, 3, 70, 22, 0), ("Storm Ribbon", 40, 20, 50, 26, 50, 30, 5, 220, 0, 0)]),
 "pulsekeeper": ("Pulsekeeper", "arogya", (J, K), (4, 8, 5, 6, 8, 5), dict(study=3, people=2, senses=2, care=3), [
   ("Read the Pulse", 15, 0, 8, 10, 4, 12, 10, 0, 50, 8), ("Steady Hands", 25, 0, 15, 20, 6, 14, 6, 0, 92, 0), ("Second Breath", 50, 0, 50, 40, 6, 24, 3, 0, 215, 0)]),
 "bheshajbid": ("Bheshajbid", "arogya", (J, A), (6, 7, 6, 6, 6, 5), dict(study=5, order=2, craft=1, attentiveness=2), [
   ("Bitter Draught", 15, 0, 8, 12, 4, 14, 10, 35, 22, 0), ("Leaf Smoke", 25, 0, 15, 16, 10, 16, 6, 0, 42, 48), ("Three Vessels", 45, 0, 50, 28, 6, 22, 10, 100, 105, 0)]),
 "krishibid": ("Krishibid", "arogya", (P, J), (5, 5, 7, 8, 5, 6), dict(order=3, resolve=3, senses=1, care=3), [
   ("Quickroot", 15, 0, 8, 14, 6, 14, 10, 10, 0, 48), ("Shelter Belt", 25, 0, 15, 18, 8, 16, 8, 0, 80, 10), ("Harvest Day", 45, 0, 50, 32, 12, 24, 10, 120, 85, 0)]),
 "tirandaz": ("Tirandaz", "pathik", (V, K), (7, 8, 8, 4, 5, 4), dict(senses=5, bodywork=2, restraint=3), [
   ("Marked Arrow", 12, 8, 8, 16, 2, 12, 30, 55, 0, 0), ("Whistling Shaft", 20, 8, 15, 18, 2, 14, 30, 50, 0, 38), ("Rain of Reeds", 40, 10, 50, 34, 40, 22, 25, 210, 0, 0)]),
 "nakshabid": ("Nakshabid", "pathik", (K, P), (4, 7, 6, 5, 8, 6), dict(senses=3, study=2, order=2, attentiveness=3), [
   ("Plumb Line", 15, 0, 8, 12, 4, 14, 12, 40, 0, 18), ("Folded Map", 25, 0, 15, 14, 4, 14, 20, 25, 20, 45), ("True North", 45, 0, 50, 26, 8, 22, 20, 45, 0, 165)]),
 "roofrunner": ("Roofrunner", "pathik", (V, A), (7, 6, 6, 6, 6, 5), dict(bodywork=4, senses=2, making=1, resourcefulness=3), [
   ("Line Kick", 12, 12, 8, 10, 6, 16, 9, 56, 0, 0), ("Blind Side", 20, 12, 15, 10, 5, 16, 6, 80, 10, 0), ("Parapet Dance", 40, 20, 50, 20, 50, 24, 8, 180, 30, 0)]),
 "ganitbid": ("Ganitbid", "vidya", (K, A), (7, 8, 6, 4, 7, 4), dict(study=6, resolve=1, senses=1, attentiveness=2), [
   ("Tangent", 15, 0, 8, 12, 4, 14, 18, 56, 0, 0), ("Zero Point", 25, 0, 15, 18, 6, 18, 12, 0, 0, 90), ("Infinite Series", 45, 0, 50, 32, 60, 22, 18, 215, 0, 0)]),
 "rasayanbid": ("Rasayanbid", "vidya", (A, J), (8, 6, 6, 6, 5, 5), dict(study=4, craft=2, making=1, resourcefulness=3), [
   ("Fulminate Flask", 15, 0, 8, 14, 4, 16, 14, 60, 0, 0), ("Precipitate", 25, 0, 15, 18, 8, 18, 10, 15, 0, 72), ("Chain Reaction", 45, 0, 50, 30, 30, 24, 14, 210, 0, 0)]),
 "meghbid": ("Meghbid", "vidya", (V, J), (7, 4, 8, 7, 5, 5), dict(study=3, senses=3, making=1, restraint=3), [
   ("Squall Line", 15, 0, 8, 14, 10, 16, 14, 40, 0, 18), ("Low Pressure", 25, 0, 15, 20, 14, 18, 12, 30, 0, 60), ("Kalbaisakhi", 45, 0, 50, 36, 60, 26, 20, 180, 0, 30)]),
 "alokbid": ("Alokbid", "vidya", (A, K), (6, 8, 7, 4, 7, 4), dict(study=3, making=4, attentiveness=3), [
   ("Scatter", 15, 0, 8, 10, 3, 14, 20, 48, 0, 8), ("Blue Hour", 25, 0, 15, 16, 8, 16, 8, 0, 35, 55), ("Zenith", 45, 0, 50, 36, 20, 26, 25, 215, 0, 0)]),
 "taalkar": ("Taalkar", "sabha", (V, K), (5, 6, 5, 6, 6, 8), dict(making=4, people=3, attentiveness=3), [
   ("First Beat", 15, 0, 8, 10, 4, 12, 8, 25, 32, 0), ("Off-Beat", 25, 0, 15, 14, 4, 16, 8, 0, 0, 90), ("Sixteen", 45, 0, 50, 20, 100, 20, 10, 110, 105, 0)]),
 "sanchalak": ("Sanchalak", "sabha", (K, V), (4, 6, 7, 6, 6, 7), dict(order=5, people=2, steadfastness=3), [
   ("Green Lamp", 15, 0, 8, 10, 4, 12, 20, 0, 45, 12), ("Red Lamp", 25, 0, 15, 16, 6, 16, 18, 0, 0, 90), ("Clear the Line", 45, 0, 50, 26, 10, 20, 20, 0, 170, 45)]),
 "madhyastha": ("Madhyastha", "sabha", (J, K), (4, 6, 6, 7, 7, 6), dict(people=5, order=1, care=2, restraint=2), [
   ("Hear Me", 15, 0, 8, 10, 6, 12, 12, 0, 12, 45), ("Common Table", 25, 0, 15, 16, 8, 14, 10, 0, 92, 0), ("Cease", 45, 0, 50, 34, 10, 24, 10, 0, 40, 175)]),
}
# Basic attacks: id: (what the hand does, reach m, damage k of one full chain, ticks of that chain, charge k the chain returns)
BASIC = {
 "bastukar": ("hammer ring, three swings", 2, 54, 100, 9), "ispatkar": ("two slow hot blows", 2, 56, 104, 9),
 "tanabana": ("needle shuttle out and back", 8, 48, 94, 9), "sluicewright": ("held jet in three pushes", 7, 48, 94, 9),
 "taritkar": ("throw a pin, throw a pin, spark", 10, 48, 96, 9), "splintwright": ("piston punch, left, right, press", 2, 53, 98, 9),
 "gatikar": ("lance thrusts that speed up", 3, 53, 98, 9), "lathi_hand": ("low sweep, high sweep, butt", 3, 51, 95, 9),
 "dhalbahak": ("baton, baton, shield edge", 2, 53, 98, 9), "kushtigir": ("palm, elbow, shoulder", 1, 50, 90, 9),
 "ribbonblade": ("unbroken figure of eight", 4, 49, 94, 9), "pulsekeeper": ("glove tap on the beat, third beat rings", 6, 50, 95, 9),
 "bheshajbid": ("sling pellets, third bursts", 9, 48, 95, 9), "krishibid": ("thorn throw, staff plant", 8, 48, 95, 9),
 "tirandaz": ("draw and loose; full draw hits harder", 30, 47, 94, 9), "nakshabid": ("brass pins that fall where you point", 12, 47, 94, 9),
 "roofrunner": ("fast batons, five touches", 1, 50, 88, 9), "ganitbid": ("counting rods, each half as late", 14, 47, 94, 9),
 "rasayanbid": ("small flasks in an arc", 11, 48, 96, 9), "meghbid": ("gust, gust, crack", 12, 47, 94, 9),
 "alokbid": ("lens beam that sharpens while held", 18, 47, 95, 9), "taalkar": ("drum strokes; on the beat they carry", 7, 49, 96, 9),
 "sanchalak": ("lamp flash, baton point", 10, 48, 95, 9), "madhyastha": ("staff knock that travels along the floor", 6, 49, 96, 9),
}
BOSS_RESOLVE, BOSS_BULK, STRIKE = 300, .080, .35      # three phases, share of damage that gets through, share of time striking
SKILL_USE, RETURNED = .70, .60                        # share of cooldowns used well; worth of protection and control that returns as force
SOLO_MIN, SOLO_MAX, SOLO_RATIO = 150, 300, 1.6        # seconds, seconds, slowest over quickest
EXAM_WINDOW, EXAM_TASKS, EXAM_NEED, EXAM_LIMIT = 45, 4, 240, 1.5   # seconds a task is open, tasks a floor, work it needs (thousands), most percent between classes
STAGGER, RESIST = 60, 500                             # ticks a boss is stopped when its balance breaks, then ticks it cannot be stopped
MASTERY_BLOCKS, MASTERY_STEPS = 2, 10                 # changing class: two-hour blocks for a step, steps
FIXED, FREE = 36, 12                          # points a level: by class, and placed by the player
THRESH = [0, 150, 300, 450, 600, 750, 900]    # unchanged: AwakenedProgression.cpp
FLOOR = [0, 60, 120, 180, 250, 330, 420]      # unchanged
WEEKCAP = [12, 10, 8, 6, 4, 3, 2]             # unchanged, now for practice only
GRADES = "FEDCBAS"
TRIAL = [0, 10, 20, 25, 30, 40, 50]           # Tower route: this boss floor cleared (ENDLESS_TOWER 3.6)
WORKS = [0, 20, 160, 440, 960, 1760, 2800]    # work route: this many assessed two-hour blocks

# 1.2 x total weight / sqrt(sum of squared weights), in thousandths: a fixed integer table over what was observed
SPREAD = {(t, n): round(1200 * t / n ** .5) for t in range(1, 11) for n in range(1, 101)}


# What a defeat costs (ENDLESS_TOWER 2.4). last floor of the band: (days the Tower is shut to you, whole levels lost, pieces of gear dropped)
LOSS = [(5, 1, 0, 1), (10, 3, 1, 1), (20, 7, 2, 1), (30, 10, 3, 2), (40, 12, 3, 2), (50, 14, 4, 2), (60, 17, 4, 2), (70, 20, 4, 3),
        (80, 23, 5, 3), (90, 26, 5, 3), (100, 30, 6, 3), (150, 35, 7, 4)]
LOSS_TOP = (42, 8, 4)                                 # every floor above 150: the table ends here, the Tower does not
IN_A_ROW = 2                                          # defeats running that cost levels; further ones cost days and gear only, until something is won
WORN = ["main", "second", "coat", "boots", "fitting", "fitting"]   # what can drop; each of main and coat counts one level
SPARE = 7                                             # days after the ban when a maker has a spare ready, for those who order one
HOME_BY_CREW = 30                                     # days after the ban when the net crew has brought a dropped piece to the counter
BACK_FLOOR, BACK_WORK = 10, 4                         # while below your highest level: one cleared floor or way made for at most ten levels below you, or four assessed work blocks, give one lost level back
KNOWN, BLIND = 5, -8                                  # each defeat on a floor counts as one level more for you there, this many at most, until you clear it; more than eight levels too weak, two defeats teach one level
RAISED = .25                                          # share of defeats in a rope of four that end with a friend raising you in time
# how people climb: levels ahead they want for a floor and for a tier boss, share of failing visits left in time between fights,
# wins lost levels back first, goes in without main tool or coat, spends a ban on work
MANNER = {"careful": (1, 2, .60, True, False, True), "average": (0, 1, .40, True, False, True), "reckless": (-5, -5, 0, False, True, False)}
WALL, WALL_XP, WALL_HARD = 21, 3, .30                 # the wall: twelve levels above floor 20, pays three times, its boss is this much harder to beat than its level says
MARKS = (5, 10, 20, 21, 50, 100)                      # floors the report shows
SCHOOL_HOURS = 22 + 8 / 60                            # real hours from New Game to the Tower's door, normal road (STORY_AND_AWAKENING 2.7) [E]
LIFE_MINUTES = (14, 7)                                # real minutes a game week of the rest of life: first two years, later [E]
SCOUT = 8                                             # real minutes of a scouting visit [E]
CAMP = 16                                             # above floor 100 a visit is an expedition of about five days: sixteen two-hour blocks
WORK_BEHIND = 20                                      # levels between the world's height and what work alone can reach
# The world if the player never climbs: chosen, not computed (FOURTEEN_REALMS 4.2). Weeks after 21 June 2044, floor.
RECORD = [(0, 21), (44.5, 21), (44.6, 22), (102, 56), (114.6, 66), (163.6, 100), (423.4, 134)]
FIFTH = [(0, 20), (62, 20), (102, 38), (159, 78), (190, 100), (423, 124)]    # floor held by five nations
# The realms (FOURTEEN_REALMS 3.2): height in June 2042, height and slip on 1 August 2052. Chosen.
REALMS = [("Ennoa", 402, 402, 4), ("Wennoth", 312, 316, 1), ("Thrennel", 270, 281, 2), ("Skarnoe", 248, 260, 1), ("Kelduma", 230, 245, 3), ("Saldrenne", 211, 227, 1),
          ("Havrenna", 192, 214, 4), ("Bramolde", 178, 194, 1), ("Orrimar", 166, 184, 2), ("Kotterane", 156, 174, 3), ("Tirrivane", 146, 163, 4), ("Follerin", 134, 151, 2), ("Luvorra", 118, 131, 3)]
TYING, OUR_SLIP = 7, 12                               # years between two Tyings; what our line slips if the player does nothing
LOOSE_PACE, OUR_LOOSE, OUR_TIED = 5, 6, (4, 3, 2)     # floors a year: a realm that hangs loose, on top of its own pace; our world loose; our world tied, in the first, second and later seven years
NEAR, PRESSED = 15, 1                                 # a realm less than this far above the last ring climbs this many floors a year faster
# National crews, 2032 to 2044 (ENDLESS_TOWER 3.8): twelve people share a floor, so a third of the pay each; no route book, so every floor is surveyed first; Gate duty takes the rest of the week
NATION = dict(share=333, tower=2, blocks=6, gear=2, leaves=.75, blind=.08, survey=(14, 36), slower=.03, stand=364, want=(-3, -10))


def loss(n): return next(((d, l, g) for top, d, l, g in LOSS if n <= top), LOSS_TOP)
def need(level): return 150 + 46 * level                                # class XP from level to level + 1
def par(n): return n if n <= 10 else 2 * n - 10 if n <= 20 else 2 * n   # level a Tower floor is made for (ENDLESS_TOWER 3.5)
def ground(best): return max(1, par(best // 10 * 10) - 5) if best >= 10 else 1   # a beaten tier boss holds you: floor 20 -> never below level 25
def ways(n): return 3 if n <= 10 else 5 if n <= 20 else 6 if n == WALL else 2               # side ways of a floor, each paid once
def between(n): return need(par(n)) * (1 if n <= 10 else 2)             # what a climber needs from this floor to the next
def floor_xp(n): return between(n) * (40 if n >= WALL else 50) // 100 * (WALL_XP if n == WALL else 2 if n % 10 == 0 else 1)   # first clear of the boss
def way_xp(n): return between(n) * (20 if n <= 10 else 17 if n <= 20 else 14 if n == WALL else 70) // 100   # above the Wall one way and the boss are enough; the second is a choice
def gap_permille(level, p): return min(1500, 1000 + 50 * (p - level)) if p >= level else max(100, 1000 - 100 * max(0, level - p - 1))
def win_chance(gap, skill, kind, n):
    """gap: levels ahead of the floor. kind: boss, way (no boss in it) or again (a floor known by heart)."""
    if gap < -10: return 0
    hard = (WALL_HARD if n == WALL else .10 if n % 10 == 0 else 0) if kind == "boss" else -.10
    return max(.02, min(.97, .75 + .05 * gap + skill - hard))
def work_xp(level): return 10 + 3 * level // 2                          # one assessed two-hour work block
def visit_blocks(n): return 1 if n <= 10 else 3 if n <= 100 else CAMP                         # two-hour blocks a visit costs (ENDLESS_TOWER 3.7)
def visit_minutes(n, kind): return 10 if kind != "boss" else 12 if n <= 20 else 15 if n <= 50 else 18   # real minutes [E]
def along(table, week):
    """Straight lines between the (week, floor) points of a table."""
    for (a, x), (b, y) in zip(table, table[1:]):
        if week <= b: return x + max(0, week - a) * (y - x) / (b - a)
    return table[-1][1]
def common(week): return int(along(FIFTH, week))                        # floor held by five nations
def work_ceiling(week): return max(30, par(common(week)) - WORK_BEHIND) # work follows the world, and stays ten floors behind it
def bias(dims, d): return max(700, min(1300, dims[d] * 6000 // max(1, sum(dims))))   # share of one dimension, 1000 = even


def check_data(out):
    bad = []
    names = set()
    for key, (name, family, tat, w, sig, skills) in C.items():
        if sum(w) != FIXED or min(w) < 4 or max(w) > 8: bad.append(f"{key}: weights {w} sum {sum(w)}")
        if sum(sig.values()) != 10 or any(s not in SIGNALS for s in sig): bad.append(f"{key}: signals")
        if len(skills) != 3: bad.append(f"{key}: skills")
        value = drain = 0
        for (s, ch, stam, cd, su, ac, rec, reach, dmg, prot, ctl) in skills:
            if s in names: bad.append(f"{key}: duplicate skill {s}")
            names.add(s)
            value += (dmg + prot + ctl) / cd
            drain += ch / cd
            if su < 8 or cd * 50 <= su + ac + rec: bad.append(f"{key}: timing of {s}")
        if not 15.5 <= value <= 18.5: bad.append(f"{key}: value {value:.1f} k/s outside 15.5 to 18.5")
        if not 3.0 <= drain <= 5.0: bad.append(f"{key}: charge {drain:.1f} k/s")
    fam = {}
    for v in C.values(): fam[v[1]] = fam.get(v[1], 0) + 1
    out.append(f"classes {len(C)}, skills {len(names)}, families {fam}")
    vals = [sum((k[8] + k[9] + k[10]) / k[3] for k in v[5]) for v in C.values()]
    out.append(f"paper value of three skills: {min(vals):.1f} to {max(vals):.1f} k a second")
    return bad


def solo_seconds(key):
    """Paper time for one climber at an even level to beat a three-phase boss, class skills included."""
    _, _, dmg, ticks, _ = BASIC[key]
    basic = dmg / ticks * 50 * STRIKE
    skills = sum((k[8] + RETURNED * (k[9] + k[10])) / k[3] for k in C[key][5]) * SKILL_USE
    return BOSS_RESOLVE / (BOSS_BULK * (basic + skills))


def check_bosses(out):
    t = {k: solo_seconds(k) for k in C}
    lo, hi = min(t, key=t.get), max(t, key=t.get)
    held = STAGGER / (STAGGER + RESIST)
    out.append(f"boss alone, skills included: {t[lo]:.0f} s ({lo}) to {t[hi]:.0f} s ({hi}), ratio {t[hi]/t[lo]:.2f}; "
               f"first three classes: " + ", ".join(f"{k} {t[k]:.0f} s" for k in ("taritkar", "lathi_hand", "pulsekeeper")))
    out.append(f"basic strikes only against the same boss: {BOSS_RESOLVE / (BOSS_BULK * 51 / 95 * 50 * STRIKE):.0f} s; "
               f"in the class-less first build (bulk 0.150): {BOSS_RESOLVE / (.150 * 51 / 95 * 50 * STRIKE):.0f} s; "
               f"a boss can be held still at most {held:.1%} of a fight, by any team")
    far = {k: seconds_by_reach(k) for k in C}
    a, b = min(far, key=far.get), max(far, key=far.get)
    out.append(f"the same if reach decides how often a blow lands (near 30%, middle 35%, far 45%): {far[a]:.0f} s ({a}) to {far[b]:.0f} s ({b}), ratio {far[b]/far[a]:.2f}; " + ", ".join(f"{k} {far[k]:.0f} s" for k in ("tirandaz", "roofrunner")))
    bad = []
    if far[a] < SOLO_MIN or far[b] > SOLO_MAX or far[b] / far[a] > SOLO_RATIO: bad.append("boss times with reach outside the limits")
    if t[lo] < SOLO_MIN or t[hi] > SOLO_MAX or t[hi] / t[lo] > SOLO_RATIO: bad.append("boss times outside the limits")
    if held > .20: bad.append("a boss can be held still too long")
    rates = [v[2] / v[3] for v in BASIC.values()]
    if set(BASIC) != set(C) or max(rates) / min(rates) > 1.15: bad.append("basic attacks missing or uneven")
    return bad


def exam_work(key, play):
    """Useful work (thousands) one candidate puts into one examination task, all three kinds counted alike. Third skill once a floor."""
    _, _, dmg, ticks, _ = BASIC[key]
    total = [k[8] + k[9] + k[10] for k in C[key][5]]
    uses = [EXAM_WINDOW // k[3] + 1 for k in C[key][5][:2]]
    return play * (total[0] * uses[0] + total[1] * uses[1] + total[2] / EXAM_TASKS + dmg / ticks * 50 * STRIKE * EXAM_WINDOW)


def check_exam(out):
    """Room for every class in the entrance examination. Paper only: the proof is the bot test of STORY_AND_AWAKENING 2.6a."""
    bad = []
    for play in (.3, .4, .5, .7, .9):
        w = {k: exam_work(k, play) for k in C}
        score = {k: 3 * (1000 + .8 * (600 * min(1, v / EXAM_NEED) + 400 * play) + 200 * play) for k, v in w.items()}
        race = {k: 3 * (1000 + .8 * (600 * v / max(w.values()) + 400 * play) + 200 * play) for k, v in w.items()}
        lo, hi = min(w, key=w.get), max(w, key=w.get)
        gap, other = (1 - min(score.values()) / max(score.values())) * 100, (1 - min(race.values()) / max(race.values())) * 100
        out.append(f"examination, play {play:.0%}: work done {w[lo]:.0f} ({lo}) to {w[hi]:.0f} ({hi}) of {EXAM_NEED} needed; best to worst class {gap:.1f}% of the score; {other:.1f}% if more work gave more marks")
        if play >= .4 and gap > EXAM_LIMIT: bad.append(f"examination: classes differ by {gap:.1f}% at play {play}")
    out.append(f"bots: with 1000 whole examinations a class and a spread of 300 points a run, a difference between two classes is known to +-{1.96 * 300 * (2 / 1000) ** .5:.0f} points; the limit is {EXAM_LIMIT * 60:.0f}")
    return bad


def seconds_by_reach(key):
    """The same fight if reach decides how often a blow can land: near 30%, middle 35%, far 45% of the time."""
    global STRIKE
    keep, reach = STRIKE, BASIC[key][1]
    STRIKE = .30 if reach <= 2 else .45 if reach >= 12 else .35
    try: return solo_seconds(key)
    finally: STRIKE = keep


def tyings(height, slip, last=2094):
    """The nights of the Tying from 2052 on: (year, who is loose, count, next above, count, our place, our height)."""
    h, own, sl = {n: float(b) for n, a, b, s in REALMS}, {n: (b - a) / 10 for n, a, b, s in REALMS}, {n: s for n, a, b, s in REALMS}
    h["Us"], own["Us"], sl["Us"] = height, 0, slip
    rows, loose = [], "Us"
    for year in range(2052, last + 1, TYING):
        count = {n: h[n] - sl[n] for n in h}
        order = sorted(count, key=lambda n: (-count[n], n == loose))     # equal: the world already tied keeps its ring
        loose = order[-1]
        rows.append((year, loose, round(count[loose]), order[-2], round(count[order[-2]]), order.index("Us") + 1, round(h["Us"])))
        for _ in range(TYING):
            count = {n: h[n] - sl[n] for n in h}
            edge = sorted(count.values())[1]
            for n in h:
                if n == "Us": h[n] += OUR_LOOSE if loose == n else OUR_TIED[min(2, (year - 2052) // TYING)]
                else: h[n] += own[n] + (LOOSE_PACE if n == loose else PRESSED if count[n] - edge < NEAR else 0)
    return rows


def check_race(out):
    bad, ours = [], RECORD[-1][1]
    low = min(b - s for n, a, b, s in REALMS)
    out.append(f"night of 1 August 2052: we count {ours} - {OUR_SLIP} = {ours - OUR_SLIP}, the last realm {low}; to win we need {low + 1}: a record of {low + 1 + OUR_SLIP}, or a slip of {ours - low - 1}")
    if not 0 < low - (ours - OUR_SLIP) <= 8: bad.append("the night of the Tying is not close")
    for name, height, slip in (("left alone", ours, OUR_SLIP), ("won by the record alone", low + 1 + OUR_SLIP, OUR_SLIP), ("won by the line alone", ours, ours - low - 1)):
        rows = tyings(height, slip)
        out.append(f"  {name}: " + "; ".join(f"{y} {who} loose at {c} (next {nxt} {d}), we are {place}." for y, who, c, nxt, d, place, _ in rows))
        if len({x[1] for x in rows}) < 3: bad.append(f"race {name}: the same world always loses")
        if min(x[5] for x in rows[1:]) < 5: bad.append(f"race {name}: humanity runs away from everybody")
    return bad


def life(r, kind="ordinary"):
    """An invented life: every reading 0..1000, two or three habits stronger, a little conduct evidence.
    absent: no conduct seen at all. quiet: low readings, one habit. busy: high everywhere. year only: conduct from the school year alone."""
    s = {n: r.randint(40, 420) for n in SIGNALS}
    if kind == "quiet": s = {n: r.randint(10, 160) for n in SIGNALS}
    if kind == "busy": s = {n: r.randint(350, 700) for n in SIGNALS}
    for n in r.sample(SIGNALS[:8], r.choice([2, 2, 3])): s[n] = min(1000, s[n] + r.randint(150, 420))
    for n in r.sample(SIGNALS[8:], 2): s[n] = min(1000, s[n] + r.randint(150, 420))
    if kind == "year only":
        for n in SIGNALS[8:]: s[n] = s[n] // 2
    if kind == "absent":
        for n in SIGNALS[8:]: del s[n]
    aff = [r.randint(8, 40) for _ in TATTVA]
    total = sum(aff)
    return s, {t: a * 100 // total for t, a in zip(TATTVA, aff)}


def fit(key, s, aff, wish):
    name, family, tat, w, sig, _ = C[key]
    mean = sum(s.values()) // len(s)
    seen = {k: v for k, v in sig.items() if k in s}          # only what was observed counts, in the reading and in the mean
    if not seen: return 500 * 80 // 100
    total = sum(seen.values())
    reading = sum(seen[k] * s[k] for k in seen) // total     # 0..1000
    spread = SPREAD[total, sum(v * v for v in seen.values())]    # narrow and broad classes get an equal chance
    shape = max(0, min(1000, 500 + (reading - mean) * spread // 1000))   # what stands out in THIS life, not how good it was
    tattva = min(1000, (aff[tat[0]] * 2 + aff[tat[1]]) * 10)
    return shape * 80 // 100 + tattva * 20 // 100


def offers(s, aff, wish):
    ranked = sorted(C, key=lambda k: (-fit(k, s, aff, wish), k))
    picks = ranked[:2]
    picks.append(next(k for k in ranked if C[k][1] not in {C[p][1] for p in picks}))
    if wish not in picks: picks.append(wish)
    return picks, ranked


def start_ratings(r):
    # Same range as Awakening.h: latent 0..100 plus a conduct budget of exactly 60 over six dimensions.
    extra = [0] * 6
    for _ in range(24): extra[r.randrange(6)] += 1
    return [min(130, r.randint(15, 70) + 6 + extra[d]) for d in range(6)]


def eff_rating(practice, level, w, free):
    return [practice[d] + (level - 1) * w[d] + free[d] for d in range(6)]


def top4(x): return sum(sorted(x)[-4:]) // 4


def simulate(seed, mode, manner="average", weeks=52 * 20, skill=None, party=4, nation=None):
    """One paper life. The clock runs in days; a visit, a ban and a working week all cost days."""
    r = random.Random(f"{seed}/{mode}/{manner}/{party}")
    w = C[r.choice(sorted(C))][3]
    practice, free, level, xp = start_ratings(r), [0] * 6, 1, 0
    if skill is None: skill = max(-0.12, min(0.12, r.gauss(0, 0.06)))
    want, want_boss, leaves, wins_back, bare, busy = MANNER[manner]
    tower, blocks = {"all in": (8, 2), "mixed": (4, 4), "works only": (0, 8), "practice only": (0, 0)}[mode]
    share, bonus = 1000, 0
    if nation:
        skill = max(-.30, min(.12, r.gauss(-.08, .10))) - nation["blind"]
        tower, blocks, share, bonus, leaves = (nation[k] for k in ("tower", "blocks", "share", "gear", "leaves"))
        slow, surveyed, stand = 2.718 ** r.gauss(.3, .3), {}, 0
    if party == 1: skill -= .06                                          # nobody draws a blow away from you
    o = dict(reached={}, at={}, when={}, minutes={}, lv={}, falls=0, early=0, wall=0, visits=0, banned=0, lost=0, asked=0, dropped=0, stuck=0, marks={}, below=0, scouted=0)
    grade = cleared = hours = retake = done = minutes = waited = row = owed = 0
    peak, day, ban, best_day, own = 1, 0.0, 0.0, 0, 0.0
    missing, known, left, seen = [], {}, {1: ways(1)}, set()                          # (piece, floor it hangs on, day it is back at the latest); defeats on a floor; ways not yet taken

    def gain(x):
        nonlocal xp, level, peak
        xp += x
        while xp >= need(level): xp, level = xp - need(level), level + 1
        peak = max(peak, level)

    for week in range(1, weeks + 1):
        end, banned_days = week * 7.0, 0.0
        while tower and day < end:
            if ban > day:
                step = min(ban, end) - day
                banned_days += step; o["banned"] += step; day += step
                continue
            missing = [m for m in missing if m[2] > day]
            weak = sum(m[0] in ("main", "coat") for m in missing)
            n = cleared + 1
            now = level - weak + bonus
            gap = now + min(KNOWN, known.get(n, 0) // 2) - par(n)
            hard = n % 10 == 0 or n == WALL
            ready = gap >= (want_boss if hard else want) and (bare or not weak)
            if nation:
                if n not in surveyed: surveyed[n] = day + r.uniform(*nation["survey"]) * 7 * slow * (1 + nation["slower"] * n)
                ready = gap >= nation["want"][n == WALL] and max(stand, surveyed[n]) <= day
            if level < peak and wins_back and cleared and par(cleared) >= level - BACK_FLOOR: kind, f = "again", cleared
            elif ready: kind, f = "boss", n
            elif left.get(n) and level - weak - par(n) >= (-6 if bare else want - 4): kind, f = "way", n
            else:                                                        # the highest way left below; then old floors, for lost levels; then wait, then try anyway
                f = next((k for k in range(cleared, 0, -1) if left.get(k)), 0)
                if f and gap_permille(level, par(f)) >= 200: kind = "way"
                elif level < peak and cleared: kind, f = "again", cleared
                elif left.get(n) and gap >= -9 and not nation: kind, f = "way", n      # nothing easier is left: scout the hard floor itself
                elif waited < 6 or nation or gap < -10: waited += 1; day += 7 / tower; continue
                else: kind, f = "boss", n
            waited = 0
            if n not in seen and not nation and kind == "boss" and f == n:   # new ground: no human has beaten this floor, so it is scouted first, one visit without pay
                seen.add(n)
                if n > along(RECORD, day / 7):
                    day += visit_blocks(n) * 7 / tower; hours += 2 * visit_blocks(n); minutes += SCOUT
                    o["scouted"] += 1
                    continue
            cost = (visit_blocks(f) + 1) // 2 if kind == "again" else visit_blocks(f)   # you know the way: a cleared floor takes half the time
            day += cost * 7 / tower
            hours += 2 * cost
            minutes += visit_minutes(f, kind)
            o["visits"] += 1
            ahead = now + (min(KNOWN, known.get(f, 0) // 2) if f > cleared else 0) - par(f)
            if r.random() < win_chance(ahead, skill, kind, f):
                row = 0
                if level < peak and par(f) >= level - BACK_FLOOR: level += 1                # a lost level returns whole
                if kind == "way":
                    left[f] -= 1
                    gain(way_xp(f) * gap_permille(max(level, peak) if peak <= par(f) else level, par(f)) // 1000 * share // 1000)
                elif kind == "boss":
                    # pay above your level is reckoned from your highest level, so falling never raises what a floor pays
                    pay = gap_permille(peak, par(n)) if peak <= par(n) else gap_permille(max(level, par(n)), par(n))
                    gain(floor_xp(n) * pay // 1000 * share // 1000)
                    cleared = n; left[n + 1] = ways(n + 1)
                    o["stuck"] = max(o["stuck"], day - best_day); best_day = day
                    o["when"][n], o["minutes"][n], o["lv"][n] = day / 7, minutes, level
                    missing = [m for m in missing if m[1] != n]          # beat the floor and what hangs there is yours again
            elif nation and kind == "boss" and f == WALL and r.random() < leaves: stand = day + nation["stand"]; known[f] = known.get(f, 0) + 2   # walked out in time; a year of plans before the next try
            elif r.random() >= leaves and not (party > 1 and r.random() < RAISED):        # a defeat: out, shut, poorer
                days, levels, pieces = loss(f)
                row += levels > 0                                    # a fall that takes no level by the table is not counted
                if row > IN_A_ROW: levels = 0
                if f > cleared: known[f] = known.get(f, 0) + (2 if ahead >= BLIND else 1)   # kept in half levels
                o["falls"] += 1; o["early"] += f <= 5; o["wall"] += f == WALL
                new = min(level, max(ground(cleared), level - levels))
                o["lost"] += level - new; o["asked"] += levels
                level, xp = new, 0
                ban = day + days
                if nation: stand = day + nation["stand"]
                for piece in r.sample(WORN, pieces):
                    missing.append((piece, f, ban + (SPARE if wins_back else HOME_BY_CREW)))
                o["dropped"] += pieces
            o["below"] = max(o["below"], peak - level)
        own += blocks + (min(max(0, 8 - blocks), tower * .75) * banned_days / 7 if busy else 0)
        top = 10 + min(20, week * 20 // 312) if nation else work_ceiling(week)
        while own >= 1:
            own -= 1; done += 1
            if level < peak:
                owed += 1
                if owed == BACK_WORK: owed = 0; level += 1
            elif level < top: owed = 0; gain(work_xp(level))
        hours += 6
        if grade < 6 and not nation:
            # points of the sheet follow the level: a lost level puts its points to sleep, a level won back wakes them
            spend = FREE * (level - 1)
            if sum(free) > spend:
                while sum(free) > spend:
                    d = max(range(6), key=lambda d: free[d]); free[d] -= min(free[d], sum(free) - spend)
            else:
                now_r = eff_rating(practice, level, w, free)
                target = FLOOR[min(6, grade + 1)]
                for _ in range(spend - sum(free)):
                    low = min(range(6), key=lambda d: now_r[d])
                    d = low if now_r[low] < target and level * 9 > THRESH[min(6, grade + 1)] - 60 else max(range(6), key=lambda d: (w[d], -d))
                    free[d] += 1; now_r[d] += 1
            now_r = eff_rating(practice, level, w, free)
            aim = FLOOR[min(6, grade + 1)]
            focus = sorted(range(6), key=lambda d: (now_r[d] >= aim, now_r[d] if now_r[d] < aim or mode == "practice only" else -w[d]))[:4]
            cap = THRESH[min(6, grade + 1)] + 100
            for d in focus: practice[d] = min(cap, 1000, practice[d] + WEEKCAP[grade] * r.randint(5, 9) // 10)
            now_r = eff_rating(practice, level, w, free)
            while grade < 6 and week >= retake and top4(now_r) >= THRESH[grade + 1] and min(now_r) >= FLOOR[grade + 1] and hours >= 20 and (
                    cleared >= TRIAL[grade + 1] or done >= WORKS[grade + 1] or mode == "practice only"):
                if r.random() < .85: grade += 1; o["reached"][grade] = week; o["at"][grade] = (level, cleared)
                else: retake = week + 1
        if week in (13, 26, 52, 104, 116, 156, 160, 260, 423, 479, 520, 544, 649, 728): o["marks"][week] = (level, cleared, o["falls"], o["banned"])
    o.update(level=level, cleared=cleared, peak=peak)
    o["stuck"] = max(o["stuck"], weeks * 7 - best_day) if tower else 0
    return o


def real_hours(week, minutes):
    """Real hours from New Game: school years, Tower, and the rest of life at a guessed pace."""
    return SCHOOL_HOURS + minutes / 60 + (min(week, 104) * LIFE_MINUTES[0] + max(0, week - 104) * LIFE_MINUTES[1]) / 60


def climb_row(runs, floors=MARKS):
    """floor: weeks p10/p50/p90, lives that got there, median real hours in the Tower and in the whole game, median level."""
    show = {}
    for f in floors:
        got = sorted(x["when"].get(f, 1e9) for x in runs)
        there = [x for x in runs if f in x["when"]]
        if len(there) * 2 <= len(runs): show[f] = (None, len(there)); continue
        week = [pct(got, q) for q in (.1, .5, .9)]
        tow = pct([x["minutes"].get(f, 1e9) / 60 for x in runs], .5)
        all_h = pct([real_hours(x["when"][f], x["minutes"][f]) if f in x["when"] else 1e9 for x in runs], .5)
        show[f] = (week, len(there), tow, all_h, pct([x["lv"][f] for x in there], .5))
    return show


def print_climb(name, runs):
    for f, v in climb_row(runs).items():
        if v[0] is None: print(f"    floor {f:3d}: fewer than half get there in 20 years ({v[1]} of {len(runs)})"); continue
        wk = "/".join("never" if x > 1e6 else f"{x:.0f}" for x in v[0])
        print(f"    floor {f:3d}: weeks {wk}, {v[1]} of {len(runs)} lives; real hours in the Tower {v[2]:.1f}, whole game {v[3]:.0f}; level after it {v[4]}")


def check_nations(worlds=40, teams=50):
    """Twelve years of national climbing before the player. The owner's board: USA 21; India, China, France, Russia 20; everybody else lower."""
    bad = []
    lives = [[simulate(f"n{v}/{i}", "mixed", "careful", 649, nation=NATION) for i in range(teams)] for v in range(worlds)]
    for label, week in (("March 2041", 479), ("June 2042, the game begins", 544), ("June 2044, the player's door opens", 649)):
        rows = []
        for world in lives:
            now = [x["marks"][week] for x in world]
            top = sorted((x[1] for x in now), reverse=True)
            rows.append((top[0], sum(x > 20 for x in top), sum(x == 20 for x in top), top[teams // 2], pct([x[0] for x in now if x[1] >= 20] or [0], .5)))
        q = [[pct([x[i] for x in rows], p) for p in (.1, .5, .9)] for i in range(5)]
        print(f"national crews, {label}: {worlds} worlds of {teams} nations, p10/p50/p90: best floor {q[0]}, teams above 20 {q[1]}, at 20 {q[2]}, middle nation {q[3]}, level of those at 20 {q[4]}; highest floor in any world {max(x[0] for x in rows)}, reached 21 in {sum(x[0] > 20 for x in rows)} worlds of {worlds}")
        if max(x[0] for x in rows) > 22 or (week > 479 and q[0][1] < 20) or q[0][1] > 21 or q[1][1] > 1 or q[2][1] > 8: bad.append(f"national crews do not fit the owner's record: {label}")
    return bad


def pct(v, q): v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))]


def main():
    out = []
    bad = check_data(out)
    bad += check_bosses(out)
    bad += check_exam(out)
    bad += check_race(out)
    print("\n".join(out))
    for b in bad: print("BAD", b)
    first, seen, own, tops = {}, {}, 0, []
    N = 200
    for seed in range(N):
        r = random.Random(f"life/{seed}")
        s, aff = life(r)
        wish = r.choice(sorted(C))
        picks, ranked = offers(s, aff, wish)
        if wish in picks and len({C[p][1] for p in picks}) >= 2: own += 1
        first[picks[0]] = first.get(picks[0], 0) + 1
        for p in picks[:3]: seen[p] = seen.get(p, 0) + 1
    print(f"offers over {N} lives: wish and two families always offered {own}/{N}; "
          f"distinct first offers {len(first)}/24, most common {max(first.values())/N:.1%}; "
          f"classes seen in the first three offers {len(seen)}/24, rarest {min(seen.get(k,0) for k in C)} times")
    wide = {}
    for seed in range(5000):
        r = random.Random(f"wide/{seed}")
        s, aff = life(r)
        k = offers(s, aff, "bastukar")[0][0]
        wide[k] = wide.get(k, 0) + 1
    print(f"5000 lives: first offer {len(wide)}/24 classes, {min(wide.values())/50:.1f}% ({min(wide, key=wide.get)}) to {max(wide.values())/50:.1f}% ({max(wide, key=wide.get)})")
    for kind in ("absent", "quiet", "busy", "year only"):
        tops, low = {}, {}
        for seed in range(5000):
            r = random.Random(f"{kind}/{seed}")
            s, aff = life(r, kind)
            k = offers(s, aff, "bastukar")[0][0]
            tops[k] = tops.get(k, 0) + 1
        lo, hi = min(C, key=lambda k: tops.get(k, 0)), max(C, key=lambda k: tops.get(k, 0))
        print(f"5000 {kind} lives: first offer from {tops.get(lo, 0)/50:.1f}% ({lo}) to {tops[hi]/50:.1f}% ({hi})")
        if tops.get(lo, 0) < 50 or tops[hi] > 600: bad.append(f"offers for {kind} lives outside 1% to 12%")
    turn = MASTERY_BLOCKS * MASTERY_STEPS
    print(f"changing class: {turn} two-hour blocks to full mastery: {turn/10:.1f} weeks at ten blocks a week, {turn/8:.1f} at eight, {turn/5:.1f} at five")
    if turn / 5 > 4: bad.append("changing class takes too long")
    print("\nwhat a defeat costs, floor: days shut out / levels / pieces: " + ", ".join(f"{top}: {d}/{l}/{g}" for top, d, l, g in LOSS) + f", above: {'/'.join(map(str, LOSS_TOP))}")
    print("floor: made for level / boss pays / ways x pay / needed to the next: " + "; ".join(f"{n}: {par(n)}/{floor_xp(n)}/{ways(n)}x{way_xp(n)}/{between(n)}" for n in (1, 5, 10, 15, 20, 21, 22, 30, 50, 100)))
    bad += check_nations()
    med, year5 = {}, {}
    for mode, manner in [(m, a) for m in ("all in", "mixed") for a in MANNER] + [("works only", "average"), ("practice only", "average")]:
        runs = [simulate(seed, mode, manner) for seed in range(N)]
        name = f"{mode}, {manner}" if mode in ("all in", "mixed") else mode
        row = []
        for g in range(1, 7):
            got = sorted([run["reached"].get(g, 9999) for run in runs])
            show = [str(x) if x < 9999 else "never" for x in (pct(got, .1), pct(got, .5), pct(got, .9))]
            row.append(f"{GRADES[g]} {'/'.join(show)}w ({sum(x < 9999 for x in got)})")
        print(f"\n{name}: weeks to grade p10/p50/p90 (lives of {N}): " + "; ".join(row))
        print("    median level, floor, defeats after 13/26/52/104/156/260/520/728 weeks: " + "; ".join("/".join(str(pct([x["marks"][k][i] for x in runs], .5)) for i in range(3)) for k in (13, 26, 52, 104, 156, 260, 520, 728)))
        if mode not in ("all in", "mixed"): continue
        print_climb(name, runs)
        med[mode, manner] = {f: pct([x["when"].get(f, 1e9) for x in runs], .5) for f in MARKS}
        year5[mode, manner] = pct([x["marks"][260][1] for x in runs], .5)
        night, first, hall = RECORD[-1][0], RECORD[2][0], RECORD[5][0]
        high = [max([f for f, w in x["when"].items() if w <= night] or [0]) for x in runs]
        now = [max([f for f, w in x["when"].items() if w <= 114.6] or [0]) for x in runs]
        print(f"    first human at floor 22: {sum(x['when'].get(22, 1e9) < first for x in runs)/N:.0%} of lives, in the Ring Hall: {sum(x['when'].get(100, 1e9) < hall for x in runs)/N:.0%}, before Howrah: {sum(x['when'].get(100, 1e9) < 114.6 for x in runs)}; "
              f"floor at Howrah {pct(now, .5)}, on the night of 1 August 2052 {pct(high, .1)}/{pct(high, .5)}/{pct(high, .9)}, record enough to win alone {sum(x >= 141 for x in high)/N:.0%}; "
              + "real hours to Howrah " + str(round(pct([real_hours(114.6, max([m for f, m in x['minutes'].items() if x['when'][f] <= 114.6] or [0])) for x in runs], .5))) + ", to the open hall " + str(round(pct([real_hours(163.6, max([m for f, m in x['minutes'].items() if x['when'][f] <= 163.6] or [0])) for x in runs], .5))))
        wait = [x["when"][21] - x["when"][20] for x in runs if 21 in x["when"]]
        print(f"    defeats in 14 years {pct([x['marks'][728][2] for x in runs],.5)}, one for every {sum(x['cleared'] for x in runs)/max(1,sum(x['falls'] for x in runs)):.2f} floors; on floors 1 to 5 {st.mean(x['early'] for x in runs):.1f}, on floor 21 {pct([x['wall'] for x in runs],.5)}; "
              f"levels lost {pct([x['lost'] for x in runs],.5)} (the ground held back {1 - sum(x['lost'] for x in runs)/max(1,sum(x['asked'] for x in runs)):.0%}); shut out {st.mean(x['marks'][728][3] for x in runs)/7/728:.0%} of 14 years; "
              f"weeks from floor 20 to 21: {pct(wait,.1):.0f}/{pct(wait,.5):.0f}/{pct(wait,.9):.0f}; longest time without a new floor: median {pct([x['stuck'] for x in runs],.5)/7:.0f} weeks, worst {max(x['stuck'] for x in runs)/7:.0f}; most levels below the own best {max(x['below'] for x in runs)}")
        if manner != "reckless":
            if sum(21 in x["when"] for x in runs) < N: bad.append(f"{name}: somebody never passed the wall")
            if max(x["stuck"] for x in runs) > 7 * 160: bad.append(f"{name}: somebody waited more than three years for a floor")
            if pct(wait, .5) < 10: bad.append(f"{name}: floor 21 is not a wall")
    for mode in ("all in", "mixed"):
        a, k = med[mode, "average"], med[mode, "reckless"]
        ratio = "never" if k[21] > 1e6 else f"{k[21] / a[21]:.1f} times as long"
        print(f"\n{mode}: reckless against average to floor 21: {ratio}; floor after five years careful {year5[mode,'careful']}, average {year5[mode,'average']}, reckless {year5[mode,'reckless']}")
        if k[21] < 1.3 * a[21] or year5[mode, "reckless"] > .8 * year5[mode, "average"]: bad.append(f"{mode}: reckless play does not hurt enough")
        if not 30 <= a[21] <= 110 or not 120 <= a[100] <= 330: bad.append(f"{mode}: the climb no longer fits the owner's record and a long game")
    for name, kw in (("gifted hands (85% to win at an even level)", dict(skill=.10)), ("weak hands (45%)", dict(skill=-.30)), ("alone, average", dict(party=1))):
        runs = [simulate(f"{name}/{seed}", "mixed", "average", **kw) for seed in range(N)]
        print(f"\n{name}, mixed: defeats in 14 years {pct([x['marks'][728][2] for x in runs],.5)}, floor after 1/5/14 years " + "/".join(str(pct([x["marks"][k][1] for x in runs], .5)) for k in (52, 260, 728)) + f"; worst wait {max(x['stuck'] for x in runs)/7:.0f} weeks")
        print_climb(name, runs)
    for L in (1, 10, 25, 50, 85, 100, 150, 300):
        lo = [top4([60 + (L - 1) * x for x in v[3]]) for v in C.values()]
        full = [top4([60 + (L - 1) * x + (L - 1) * (2.5 if x >= 6 else .5) for x in v[3]]) for v in C.values()]
        print(f"level {L:3d}: need {need(L)} xp, rating at even play about {st.median(full):.0f}, "
              f"class spread {min(lo)}..{max(lo)}")
    b = [bias([60 + 49 * x for x in v[3]], d) for v in C.values() for d in range(6)]
    print(f"dimension shares at level 50 with free points even: {min(b)} to {max(b)} thousandths")
    big = 1_000_000
    print("largest numbers at level and floor one million:", need(big), floor_xp(big) * 1500, "fit in 64 bits:", floor_xp(big) * 1500 < 2**63)
    for b in bad: print("BAD", b)
    print("PASS" if not bad and own == N and len(wide) == 24 else "FAIL")
    return bool(bad)


def tables():
    for key, (does, reach, dmg, ticks, charge) in BASIC.items():
        print(f"| {C[key][0]} | {does} | {reach} m | {dmg} / {ticks} | {solo_seconds(key):.0f} s |")
    print()
    for key, (name, family, tat, w, sig, skills) in C.items():
        print(f"| **{name}** | " + " | ".join(f"{s}: {ch}/{stam}, {cd} s, {su}/{ac}/{rec}, {reach} m, {d}/{p}/{c}" for s, ch, stam, cd, su, ac, rec, reach, d, p, c in skills) + " |")
    print()
    for key, (name, family, tat, w, sig, skills) in C.items():
        print(f"| {name} | {tat[0].title()}, {tat[1].title()} | " + " | ".join(map(str, w)) + " | " + ", ".join(f"{k} {v}" for k, v in sig.items()) + " |")


if __name__ == "__main__":
    sys.exit(tables() if "--tables" in sys.argv else main())
