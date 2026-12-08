"""New situations for the two study-design supply templates.

`esc.study_conclusion_supply_alt1` is `esc.study_conclusion_supply` in other
studies: random selection earns the population, random assignment earns a
cause, and the four options are the four combinations. The tier follows the
parent exactly (an even seed is easy, and the easy design has exactly one of
the two kinds of randomness; an odd seed is medium, with both or neither).

`esc.sampling_method_supply_alt1` is `esc.sampling_method_supply` in other
populations: one method gives every member of the target population a route
into the sample (and, at medium, keeps each part at its share of the
population); the other three are a self-selected sample, a convenience sample,
a single subgroup, or equal counts from parts of different sizes. Same tiers,
same named wrong answers.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text

__all__ = ["study_conclusion_alt", "sampling_method_alt", "DESIGNS", "POLLS"]


# ------------------------------------------------- association, cause, reach

CONCLUDE = {
    (True, True): "The {treatment} may have caused the difference, and the result "
                  "may apply to {pop}.",
    (False, True): "The {treatment} may have caused the difference, but "
                   "generalizing to {pop} is not supported.",
    (True, False): "The association may apply to {pop}, but causation is not "
                   "supported.",
    (False, False): "Neither causation nor generalizing to {pop} is supported.",
}

# Each study: `frame` with {sel} and {asg}; the two ways the units were chosen
# (with {n}); the two ways they got a treatment; and the question.
DESIGNS: dict[str, dict] = {
    "exercise": dict(
        treatment="exercise plan", pop="all of the clinic’s adult patients",
        frame="To compare two exercise plans, a doctor {sel}. The doctor then {asg}. "
              "After 12 weeks, the patients on one plan had lower blood pressure, on "
              "average, than the patients on the other plan.",
        sel={True: "selected {n} adult patients at random from all the adult "
                   "patients at a clinic",
             False: "recruited {n} adult patients at a clinic who volunteered for "
                    "the study"},
        asg={True: "randomly assigned each patient to one of the two plans",
             False: "let each patient choose which plan to follow"},
        ask="Which conclusion is best supported by the design of the study?",
        nrange=(60, 240), nstep=20),
    "fertilizer": dict(
        treatment="type of fertilizer", pop="all the plots on the farm",
        frame="An agronomist {sel}, and {asg}. At harvest, the plots given one of "
              "the two fertilizers produced more wheat per acre than the others.",
        sel={True: "chose {n} plots at random from all the plots on a large farm",
             False: "used {n} plots on a large farm that the farmer offered for the "
                    "study"},
        asg={True: "the two fertilizers were assigned to the plots at random",
             False: "the farmer decided which fertilizer each plot would get"},
        ask="Which conclusion is best supported?",
        nrange=(40, 120), nstep=10),
    "swim": dict(
        treatment="kick drill", pop="all the swimmers in the club",
        frame="A swim coach wants to know whether a new kick drill improves sprint "
              "times. The coach {sel}. The coach {asg}, and after six weeks the "
              "swimmers using the new drill had faster times, on average.",
        sel={True: "selected {n} swimmers at random from all the swimmers in a "
                   "large regional club",
             False: "worked with {n} swimmers from a large regional club who signed "
                    "up for the study"},
        asg={True: "randomly assigned half of them to the new drill and the rest to "
                   "the usual drill",
             False: "let each swimmer choose which drill to use"},
        ask="Which of the following conclusions is best supported?",
        nrange=(40, 120), nstep=10),
    "layout": dict(
        treatment="store layout", pop="all of the chain’s stores",
        frame="A grocery chain tested two store layouts. It {sel} and {asg}. Over "
              "the next month, sales grew more at the stores with one of the "
              "layouts.",
        sel={True: "selected {n} stores at random from all of its stores",
             False: "used {n} stores whose managers volunteered to take part"},
        asg={True: "randomly assigned one of the two layouts to each store",
             False: "let each store manager choose which layout to use"},
        ask="Which conclusion is most appropriate?",
        nrange=(40, 120), nstep=10),
    "reading_app": dict(
        treatment="reading app", pop="all the district’s third graders",
        frame="Which of two reading apps helps young students read faster? To find "
              "out, a school district {sel} and {asg}. At the end of the term, the "
              "students using one of the apps read more words per minute, on "
              "average.",
        sel={True: "selected {n} third graders at random from all the third graders "
                   "in the district",
             False: "enrolled {n} third graders whose parents signed them up for "
                    "the study"},
        asg={True: "randomly assigned each student to one of the two apps",
             False: "let each family choose which app the student would use"},
        ask="Which conclusion is best supported?",
        nrange=(100, 400), nstep=20),
    "sign_in": dict(
        treatment="screen design", pop="all of the company’s registered users",
        frame="A software company {sel}. It {asg}. On average, the users who saw "
              "one of the two designs signed in faster.",
        sel={True: "selected {n} users at random from all of its registered users",
             False: "invited its users to join a test, and {n} users signed up"},
        asg={True: "randomly assigned each user to one of two designs of its "
                   "sign-in screen",
             False: "let each user choose which of two designs of its sign-in "
                    "screen to try"},
        ask="Which conclusion is best supported?",
        nrange=(200, 600), nstep=50),
    "reminder": dict(
        treatment="type of reminder", pop="all the households in the city",
        frame="A city tested two kinds of reminders for its recycling program. The "
              "city {sel}, and it {asg}. Over three months, the households that got "
              "one kind of reminder recycled more, on average, than the others.",
        sel={True: "selected {n} households at random from all the households in "
                   "the city",
             False: "worked with {n} households that responded to an advertisement "
                    "for volunteers"},
        asg={True: "randomly assigned each household to get either a text message "
                   "or a postcard",
             False: "let each household choose which kind of reminder it would get"},
        ask="Which conclusion is best supported?",
        nrange=(200, 800), nstep=50),
    "audio_guide": dict(
        treatment="audio guide", pop="all the museum’s visitors that Saturday",
        frame="A museum compared two audio guides. On a Saturday, the museum {sel}. "
              "It then {asg}. Visitors who used one of the guides spent more time in "
              "the galleries, on average.",
        sel={True: "selected {n} visitors at random from everyone who entered",
             False: "asked for volunteers among its visitors, and {n} visitors "
                    "agreed to take part"},
        asg={True: "randomly assigned each of these visitors one of the two guides",
             False: "let each of these visitors choose which guide to use"},
        ask="Which conclusion is best supported by this study?",
        nrange=(60, 200), nstep=20),
}


def _why_conclusion(said: tuple, truth: tuple) -> str:
    """The mistake behind a wrong conclusion. `said` and `truth` are (reach,
    cause): what the option claims and what the design earns. Swapping the two
    is the parent's misconception; a wrong answer that differs on one claim, or
    on both the same way, names that claim."""
    (r1, c1), (r0, c0) = said, truth
    if r1 != r0 and c1 != c0:
        if r0 != c0:
            return "confused random selection with random assignment"
        return ("overlooked both the random selection and the random assignment"
                if r0 else
                "claimed both a cause and the population, with neither random "
                "assignment nor random selection")
    if c1 != c0:
        return ("claimed a cause without random assignment" if c1 else
                "overlooked the random assignment, which supports a cause")
    return ("generalized from a sample that was not selected at random" if r1 else
            "overlooked the random selection, which supports generalizing")


def study_conclusion_alt(rng: random.Random, seed: int, *, ctx=None, n=None,
                         selected=None, assigned=None) -> Item:
    """Association or cause, and for whom: the parent's question in new studies."""
    tier = "easy" if seed % 2 == 0 else "medium"
    d = DESIGNS[ctx] if ctx is not None else DESIGNS[rng.choice(sorted(DESIGNS))]
    selected = rng.choice((True, False)) if selected is None else bool(selected)
    if assigned is None:
        assigned = not selected if tier == "easy" else selected
    lo, hi = d["nrange"]
    n = int(n) if n is not None else rng.randrange(lo, hi + 1, d["nstep"])
    options = {state: text.format(treatment=d["treatment"], pop=d["pop"])
               for state, text in CONCLUDE.items()}
    key_text = options[selected, assigned]
    wrongs = [Mis(_why_conclusion(state, (selected, assigned)), text)
              for state, text in options.items() if state != (selected, assigned)]
    choices, reasons, letter = assemble_text(key_text, wrongs, rng)
    stem = (d["frame"].format(sel=d["sel"][selected].format(n=n),
                              asg=d["asg"][assigned])
            + " " + d["ask"])
    stem = stem[0].upper() + stem[1:]
    why = ("Random selection supports generalizing to the population the units "
           "were selected from; random assignment supports a causal conclusion. "
           f"Here the units were {'' if selected else 'not '}selected at random, "
           f"and they were {'' if assigned else 'not '}randomly assigned to the "
           f"treatments. {key_text}")
    return Item(
        "esc.study_conclusion_supply_alt1", "study design", tier, seed, stem,
        "mcq", E(0), letter, why, choices, reasons,
        params={"kind": "esc_supply_conclusion_alt1", "selected": selected,
                "assigned": assigned, "pop": d["pop"], "treatment": d["treatment"],
                "texts": choices},
    )


# ------------------------------------------------------ a representative sample

# The mistake a student makes by choosing each biased method, as a verb phrase
# ("you ..."): the parent's misconceptions, named as mistakes (meeting
# 2026-12-07 task 5) rather than as facts about the method.
WHY_METHOD = {
    "voluntary": "trusted replies from people who chose to answer, although they "
                 "can differ from those who did not",
    "convenience": "trusted whoever was at hand in one place to stand for the whole "
                   "population",
    "subgroup": "let one part of the population stand for all of it, although no "
                "one from the other parts could be chosen",
    "unequal_strata": "took the same number from each part, although the parts "
                      "differ in size, so the small parts count too much",
}

# Each population: the stem (with {n}, {k}), the list that covers every member
# (`whole`), what one part is called, and how each method reads. {per} is the
# equal count per part, {k} the number of parts.
POLLS: dict[str, dict] = {
    "library": dict(
        stem="The manager of a public library wants to know how satisfied the "
             "library’s cardholders are with its e-book collection. The library "
             "has {k} branches, and the branches have very different numbers of "
             "cardholders. The manager plans to survey about {n} cardholders. "
             "Which method is least likely to produce selection bias?",
        whole="the library’s list of all cardholders",
        random_population="Randomly select {n} cardholders from the library’s list "
                          "of all cardholders.",
        voluntary="Post a link to the survey on the library’s website and use the "
                  "first {n} responses.",
        convenience="Survey the first {n} people who walk into the main branch on "
                    "a Saturday morning.",
        subgroup="Randomly select {n} cardholders from the cardholders of the "
                 "largest branch only.",
        stratified_population="Randomly select cardholders from each branch, with the "
                              "number from each branch in proportion to its share of "
                              "all the library’s cardholders, for {n} in all.",
        unequal_strata="Randomly select {per} cardholders from each of the {k} "
                       "branches, although the branches differ in size.",
        k=(3, 5), nrange=(120, 360), nstep=60),
    "flu_shot": dict(
        stem="A county health department wants to estimate the percentage of "
             "adults in the county who get a flu shot each year. The county has "
             "{k} towns with very different populations, and the department will "
             "survey about {n} adults. Which of the following methods is most "
             "likely to produce a sample that represents all adults in the county?",
        whole="the county’s list of all adult residents",
        random_population="Randomly select {n} adults from the county’s list of "
                          "all adult residents.",
        voluntary="Place a sign-up sheet at the county office and survey the first "
                  "{n} adults who sign it.",
        convenience="Survey {n} adults in the waiting room of a pharmacy that gives "
                    "flu shots.",
        subgroup="Randomly select {n} adults from the residents of the largest "
                 "town only.",
        stratified_population="Randomly select adults from each town, with the "
                              "number from each town in proportion to its share of "
                              "all the county’s adults, for {n} in all.",
        unequal_strata="Randomly select {per} adults from each of the {k} "
                       "towns, although the towns differ in size.",
        k=(4, 6), nrange=(240, 600), nstep=120),
    "parents": dict(
        stem="A school district is surveying parents about a proposed change to "
             "the school calendar. The district has {k} schools of very different "
             "sizes, and it plans to survey about {n} parents. Which method of "
             "choosing the parents is least likely to produce selection bias?",
        whole="the district’s list of all parents",
        random_population="Randomly select {n} parents from the district’s list of "
                          "all parents.",
        voluntary="Email every parent a link to an optional survey and use the "
                  "first {n} replies.",
        convenience="Survey the first {n} parents who arrive at a school concert.",
        subgroup="Randomly select {n} parents from the parents at the largest "
                 "school only.",
        stratified_population="Randomly select parents from each school, with the "
                              "number from each school in proportion to its share of "
                              "all the district’s parents, for {n} in all.",
        unequal_strata="Randomly select {per} parents from each of the {k} "
                       "schools, although the schools differ in size.",
        k=(3, 6), nrange=(180, 540), nstep=60),
    "workweek": dict(
        stem="A company with {k} offices of very different sizes wants to learn "
             "what its employees think of a four-day workweek. It will survey about "
             "{n} employees. Which method is least likely to produce selection "
             "bias?",
        whole="the company’s list of all employees",
        random_population="Randomly select {n} employees from the company’s list "
                          "of all employees.",
        voluntary="Announce the survey in a company newsletter and use the first "
                  "{n} employees who reply.",
        convenience="Survey the first {n} employees who arrive at the main office "
                    "on Monday.",
        subgroup="Randomly select {n} employees from the employees of the largest "
                 "office only.",
        stratified_population="Randomly select employees from each office, with the "
                              "number from each office in proportion to its share of "
                              "all the company’s employees, for {n} in all.",
        unequal_strata="Randomly select {per} employees from each of the {k} "
                       "offices, although the offices differ in size.",
        k=(3, 5), nrange=(120, 300), nstep=60),
    "coop": dict(
        stem="An agricultural cooperative wants to estimate how many of its member "
             "farmers plan to plant soybeans next year. Its members farm in {k} "
             "counties, and the counties have very different numbers of members. "
             "The cooperative will contact about {n} members. Which method is least "
             "likely to produce selection bias?",
        whole="the cooperative’s list of all members",
        random_population="Randomly select {n} members from the cooperative’s list "
                          "of all members.",
        voluntary="Print a reply card in the cooperative’s newsletter and use the "
                  "first {n} cards returned.",
        convenience="Ask the first {n} members who stop by the cooperative’s grain "
                    "elevator in July.",
        subgroup="Randomly select {n} members from the members in the largest "
                 "county only.",
        stratified_population="Randomly select members from each county, with the "
                              "number from each county in proportion to its share of "
                              "all the cooperative’s members, for {n} in all.",
        unequal_strata="Randomly select {per} members from each of the {k} "
                       "counties, although the counties differ in size.",
        k=(3, 5), nrange=(120, 300), nstep=60),
    "museum": dict(
        stem="An art museum has members at {k} levels of membership, and the "
             "levels have very different numbers of members. To learn which new "
             "exhibits its members would most like to see, the museum will survey "
             "about {n} members. Which of the following methods is least likely to "
             "produce selection bias?",
        whole="the museum’s list of all members",
        random_population="Randomly select {n} members from the museum’s list of "
                          "all members.",
        voluntary="Leave survey forms at the front desk and use the first {n} "
                  "forms that members fill out.",
        convenience="Survey the first {n} members who attend the museum’s next "
                    "evening lecture.",
        subgroup="Randomly select {n} members from the members at the highest level "
                 "only.",
        stratified_population="Randomly select members from each level, with the "
                              "number from each level in proportion to its share of "
                              "all the museum’s members, for {n} in all.",
        unequal_strata="Randomly select {per} members from each of the {k} "
                       "levels, although the levels differ in size.",
        k=(3, 4), nrange=(120, 360), nstep=60),
    "league": dict(
        stem="A youth sports league wants to know whether its players would like "
             "games to start later on Saturdays. The league has {k} age divisions "
             "of very different sizes. Which method of choosing about {n} players "
             "to survey is least likely to produce selection bias?",
        whole="the league’s list of all players",
        random_population="Randomly select {n} players from the league’s list of "
                          "all players.",
        voluntary="Post the question on the league’s social media page and use the "
                  "first {n} answers.",
        convenience="Survey the first {n} players who arrive at the fields one "
                    "Saturday.",
        subgroup="Randomly select {n} players from the players in the oldest "
                 "division only.",
        stratified_population="Randomly select players from each division, with the "
                              "number from each division in proportion to its share of "
                              "all the league’s players, for {n} in all.",
        unequal_strata="Randomly select {per} players from each of the {k} "
                       "divisions, although the divisions differ in size.",
        k=(3, 5), nrange=(120, 300), nstep=60),
    "airline": dict(
        stem="An airline wants to estimate how satisfied the members of its rewards "
             "program are with the program. Members belong to {k} levels, and the "
             "levels have very different numbers of members. The airline will "
             "survey about {n} members. Which method is least likely to produce "
             "selection bias?",
        whole="the airline’s list of all rewards members",
        random_population="Randomly select {n} members from the airline’s list of "
                          "all rewards members.",
        voluntary="Add an optional survey link to the airline’s website and use the "
                  "first {n} responses.",
        convenience="Survey {n} members waiting at one gate of the airline’s "
                    "busiest airport.",
        subgroup="Randomly select {n} members from the members at the top level "
                 "only.",
        stratified_population="Randomly select members from each level, with the "
                              "number from each level in proportion to its share of "
                              "all the program’s members, for {n} in all.",
        unequal_strata="Randomly select {per} members from each of the {k} "
                       "levels, although the levels differ in size.",
        k=(3, 4), nrange=(240, 600), nstep=120),
    "utility": dict(
        stem="A power company serves customers in {k} service areas of very "
             "different sizes. To estimate the percentage of its customers who "
             "would pay extra for wind power, the company will survey about {n} "
             "customers. Which method is least likely to produce selection bias?",
        whole="the company’s list of all customers",
        random_population="Randomly select {n} customers from the company’s list "
                          "of all customers.",
        voluntary="Print the question on every bill and use the first {n} answers "
                  "mailed back.",
        convenience="Survey the first {n} customers who visit the company’s office "
                    "downtown.",
        subgroup="Randomly select {n} customers from the customers in the largest "
                 "service area only.",
        stratified_population="Randomly select customers from each service area, with the "
                              "number from each service area in proportion to its share of "
                              "all the company’s customers, for {n} in all.",
        unequal_strata="Randomly select {per} customers from each of the {k} "
                       "service areas, although the service areas differ in size.",
        k=(3, 5), nrange=(240, 600), nstep=120),
}


def sampling_method_alt(rng: random.Random, seed: int, *, ctx=None, n=None,
                        k=None) -> Item:
    """Which way of choosing the sample gives the whole population a route in."""
    tier = "easy" if seed % 2 == 0 else "medium"
    d = POLLS[ctx] if ctx is not None else POLLS[rng.choice(sorted(POLLS))]
    k = int(k) if k is not None else rng.randint(*d["k"])
    lo, hi = d["nrange"]
    n = int(n) if n is not None else rng.randrange(lo, hi + 1, d["nstep"])
    if n % k:
        raise ItemError("the sample does not split evenly over the parts")
    at = dict(n=n, k=k, per=n // k)
    tags = (("random_population", "voluntary", "convenience", "subgroup")
            if tier == "easy" else
            ("stratified_population", "unequal_strata", "voluntary", "subgroup"))
    options = [(tag, d[tag].format(**at)) for tag in tags]
    key_text = options[0][1]
    choices, reasons, letter = assemble_text(
        key_text, [Mis(WHY_METHOD[tag], text) for tag, text in options[1:]], rng)
    why = ("Every member of the target population needs a route into the sample, "
           + ("so the sample should be drawn at random from a list of everyone. "
              if tier == "easy" else
              "and each part must keep its share of the population. ")
           + key_text)
    return Item(
        "esc.sampling_method_supply_alt1", "representative samples", tier, seed,
        d["stem"].format(**at), "mcq", E(0), letter, why, choices, reasons,
        params={"kind": "esc_supply_method_alt1", "methods": list(tags),
                "whole": d["whole"], "texts": choices},
    )
