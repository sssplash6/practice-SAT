"""The situation a math item is about: one labeller shared by serving and the measure (meeting 2026-12-07, task 3).

Moved here from tools/scenario_measure.py (phase 1's heuristic, unchanged) so that server/practice.py and
server/blueprint.py avoid exactly what the measure counts:

  situation(stem)  -> (actor, kind, specific?): the earliest specific situation word in the stem in base form
                      (farm, orchard, aquarium, gym ...), else the earliest generic one (company, people ...);
                      kind is its LEXICON line. (None, None, False) for bare mathematics.
  label(stem)      -> the actor, or None.
  of_item(item)    -> the actor of a generated item: its stem's actor; a scenario variant whose stem names no
                      lexicon word falls back to its case (params["case"]). None for R&W (an item with a passage).
  at(template, seed) -> of_item(generate(template, seed)), cached: what a learner met at a seen (template, seed).
  family(template) -> the template less _alt / _easy / _med / _hard<k> (tools/math_wave.py family()).

The heuristic is a word list, not a parser; spot reads are in spec/meeting-2026-12-07/notes/scenarios-design.md.
"""
from __future__ import annotations

import functools
import re

# ------------------------------------------------------------------ the lexicon
# domain / canonical situation: the words that name it. Plurals are added automatically.
# Words that also mean mathematics (sign, field, box, frame, power, light, plan) are left out.
SPECIFIC = """
agriculture / farm: farm farmer ranch rancher orchard harvest harvested crop wheat corn soybean bushel tractor
    cattle cow hen chicken goat sheep alfalfa hay barley oats agronomist agricultural grower irrigation pasture
    plow dairy barn livestock pig silo apple pear
agriculture / beekeeping: beekeeper honey hive
garden / garden: garden gardener greenhouse nursery seed hedge groundskeeper seedling sunflower flower tulip daffodil lawn landscaper
    mulch topsoil compost planter tomato lettuce vegetable roses bouquet florist pumpkin plant
nature / tree: tree botanist forester maple oak birch willow spruce pine cedar redwood vine forest
nature / wildlife: wildlife ranger penguin bird frog deer whale trout fish salmon turtle tortoise butterfly
    beetle insect ant algae bacteria colony species ecologist entomologist zoologist biologist nest monkey sanctuary tern migration seal wolf nesting island hawk hummingbird
nature / pet: dog cat kitten puppy pet veterinarian rabbit horse animal shelter adoption
commerce / store: store shop bookstore retailer grocery boutique dealership dealer supermarket mall checkout
    shopper retail
commerce / seller: seller vendor roadside fundraiser stall
commerce / online: online website app download subscriber streaming video user forum message email virus
    follower channel
commerce / factory: factory manufacturer manufacturing machine assembly mill warehouse conveyor bolt
    casting inspector circuit machinist
commerce / printing: printer printing poster print_shop copies
food / bakery: bakery baker bread loaf loaves cookie cupcake scone sourdough cake muffin pie pan
food / restaurant: restaurant cafe caf cafeteria pizza caterer chef menu coffee espresso sandwich lunch dinner
    breakfast meal banquet diner
food / recipe: recipe juice drink punch smoothie soup broth pasta rice cereal granola snack milkshake
    chocolate candy cook
build / construction: contractor carpenter builder construction electrician plumber crane cement concrete
    tile patio fence fencing roof brick lumber plywood nail bridge tower cable courtyard mechanic
build / design: architect engineer designer surveyor blueprint
home / home: homeowner house apartment room kitchen basement garage backyard rug carpet painter tablecloth
    shelf bookshelf furniture window
travel / car: car driver vehicle truck taxi highway road gas gasoline fuel commute commuter
    parking scooter motorcycle
travel / transit: bus train subway ferry transit airline airplane aircraft flight helicopter airport passenger
    boat ship sail canoe
travel / trip: trip travel tour vacation hotel camping campsite road_trip camp camper counselor map
sport / cycling: bicycle bike cyclist
sport / running: runner marathon race jog sprint sprinter walk walked step track
sport / hiking: hiker hiking hike trail climb climber mountain elevation
sport / swimming: swimmer swim swimming diver
sport / team: basketball soccer baseball hockey tennis football volleyball league player tournament coach
    athlete stadium bowling golf goal rink skateboarder vault
container / tank: tank pool aquarium reservoir barrel rain rainfall pump hose bucket pond container jar
    bottle vase fishpond river
utility / phone: phone cellphone smartphone cellular mobile gigabyte megabyte internet data_plan texting
utility / energy: electricity kilowatt solar battery heater heating refrigerator furnace generator
money / savings: bank savings deposit deposited investment loan borrowed withdrawal interest_rate stock
money / wage: wage salary earnings income commission employee worker job technician paycheck tips
    workday reporter cleaning
health / fitness: gym fitness membership workout exercise yoga calories trainer
health / medicine: patient clinic hospital doctor nurse medicine medication dose vaccine flu blood therapy
    dentist pharmacy pediatrician
school / school: school student class teacher principal college university quiz exam homework classroom
    tutoring test pen pencil notebook binder
school / library: library book novel page paperback hardcover reading magazine audiobook
leisure / museum: museum exhibit gallery planetarium aquarium_visit zoo
leisure / show: theater movie concert festival fair amusement carnival circus band choir orchestra
    contestant
leisure / park: park playground picnic
leisure / event: party wedding guest reunion conference
leisure / games: card dice coin penny marble spinner chess trivia raffle lottery game
civic / survey: survey surveyed poll voter election ballot candidate vote opinion president
civic / town: population city town county village neighborhood council mayor household
science / weather: temperature weather snow snowfall storm wind hurricane rained pressure
science / lab: researcher scientist chemist laboratory lab experiment beaker saline alloy acid
    chemical physics geologist reaction trial microscope
science / motion: ball rocket projectile launched thrown drone satellite object cart elevator escalator
art / craft: art artist mural painting quilt quilter sculpture sculptor pottery canvas jeweler bead necklace
    photograph photo photographer ribbon fabric craft wire rope candle wax muralist paint logo banner
    seashell
shipping / delivery: shipping package parcel crate delivery courier freight cargo shipment pallet box
    stamp postcard post
civic / charity: club charity volunteer donation donor
objects / electronics: screen television tablet monitor computer laptop camera
objects / household: clock mirror candle drawer dresser ladder kite tent chessboard cooler cup mug toy
    wheel unicycle wagon fan glass trampoline fountain button tumbler doorstop flagpole ramp deck sealant
objects / music: guitar piano pianist drum drummer song singer musician
objects / clothing: sweater shirt jacket sock hat clothing
science / earth: rock sand soil glacier cave stalactite planet earth venus jupiter orbit isotope radioactive
    paraffin volcano
"""
# Who or what that carries little of the story: used only when no specific word appears.
GENERIC = """
generic / company: company business firm organization agency
generic / people: people person adult resident member customer visitor family owner manager staff group
    team participant cousin brother sister friend child children age
generic / money: dollars money price cost
generic / water: water
"""
# Mathematical phrases whose words would otherwise read as a situation.
MATH_PHRASES = re.compile(r"\b(box plots?|dot plots?|line plots?|stem-and-leaf|scatter ?plots?|"
                          r"line of best fit|frequency table|number line|unit circle|coordinate plane|"
                          r"sample space|random sample|data set|pie chart|bar graph)\b", re.I)


def _forms(word: str) -> set[str]:
    out = {word, word + "s", word + "es"}
    if word.endswith("y"):
        out.add(word[:-1] + "ies")
    if word.endswith("f"):
        out.add(word[:-1] + "ves")
    return out


def _lexicon(block: str, tier: int) -> dict[str, tuple[str, str, str, int]]:
    out: dict[str, tuple[str, str, str, int]] = {}
    current = None
    for raw in block.strip().splitlines():
        line = raw.strip()
        if ":" in line and "/" in line.split(":")[0]:
            head, words = line.split(":", 1)
            domain, canon = (p.strip() for p in head.split("/"))
            current = (domain, canon)
        else:
            words = line
        for w in words.split():
            if "_" in w:                       # an_underscore entry is a note, not a word
                continue
            for f in _forms(w.lower()):
                out.setdefault(f, (MERGE.get(w.lower(), w.lower()), current[1], current[0], tier))
    return out


# agent nouns and near synonyms that name the same actor as another entry
MERGE = {"farmer": "farm", "rancher": "ranch", "gardener": "garden", "baker": "bakery", "bike": "bicycle",
         "cyclist": "bicycle", "hiker": "hiking", "swimmer": "swim", "driver": "car", "beekeeper": "honey",
         "quilter": "quilt", "sculptor": "sculpture", "photographer": "photograph", "photo": "photograph",
         "printer": "printing", "manufacturer": "factory", "manufacturing": "factory", "shopper": "store",
         "subscriber": "streaming", "surveyed": "survey", "voter": "election", "vote": "election",
         "ballot": "election", "candidate": "election", "deposited": "deposit", "commuter": "commute",
         "loaves": "loaf", "caf": "cafe", "harvested": "harvest", "fencing": "fence", "landscaper": "lawn",
         "florist": "bouquet", "snowfall": "snow", "rainfall": "rain", "rained": "rain", "penny": "coin",
         "walked": "walk", "hike": "hiking", "swimming": "swim", "sprinter": "running", "drummer": "drum"}
LEX = {**_lexicon(GENERIC, 1), **_lexicon(SPECIFIC, 0)}
_WORDS = re.compile(r"[A-Za-z]+")


def situation(stem: str) -> tuple[str | None, str | None, bool]:
    """(actor, kind, specific?) of a stem. The actor is the earliest specific situation word in its base
    form (farm, orchard, aquarium, gym ...), else the earliest generic one (company, people ...); the
    kind is its LEXICON line (farm, tank, store ...). (None, None, False) for bare mathematics."""
    text = MATH_PHRASES.sub(" ", stem)
    best_generic = None
    for w in _WORDS.findall(text):
        hit = LEX.get(w.lower())
        if hit is None:
            continue
        actor, canon, _domain, tier = hit
        if tier == 0:
            return actor, canon, True
        if best_generic is None:
            best_generic = (actor, canon)
    if best_generic:
        return best_generic[0], best_generic[1], False
    return None, None, False


_SIBLING = re.compile(r"_(alt|easy|med|hard)\d*$")


def family(name: str) -> str:
    """A template and its _alt / _easy / _med / _hard siblings: one question with new numbers."""
    return _SIBLING.sub("", name)


def label(stem: str | None) -> str | None:
    """The actor of a stem, or None for bare mathematics."""
    return situation(stem)[0] if stem else None


@functools.lru_cache(maxsize=None)
def _case_actor(case_id: str) -> str | None:
    """A scenario case's actor as the labeller reads it ("a thrift shop" -> shop), else None."""
    try:
        from satbank import scenarios
        for cases in scenarios.all_cases().values():
            for c in cases:
                if c.id == case_id:
                    return label(f"{c.actor} {c.scene}")
    except Exception:                                        # noqa: BLE001 a label never breaks serving
        return None
    return None


def of_item(item) -> str | None:
    """The situation of a generated item: its stem's actor, as the measure reads it; for a scenario variant whose
    stem names no lexicon word, its case's actor (params["case"]), else the case id. None for an R&W item (a
    passage) and for bare mathematics. The stem comes first so serving avoids what tools/scenario_measure.py
    counts (the case actor read with its scene differs from the stem's first word in about 8% of draws)."""
    if getattr(item, "text", None):
        return None
    own = label(getattr(item, "stem", None))
    case = (getattr(item, "params", None) or {}).get("case")
    if own or not isinstance(case, str):
        return own
    return _case_actor(case) or f"case:{case}"


@functools.lru_cache(maxsize=200_000)
def at(template: str, seed: int) -> str | None:
    """of_item at a (template, seed): what a learner met there. Cached for the process (one regeneration per
    pair); None when the pair no longer generates."""
    from satbank.registry import generate
    try:
        return of_item(generate(template, seed))
    except Exception:                                        # noqa: BLE001
        return None
