"""Scenario-driven siblings, group T7 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's rule, difficulty labels, format and named wrong answers, and takes its situation from the
shared scenario library (satbank/scenarios, structure `survey`, wave s1), one case per seed, as the pattern in
satbank/topics/linear_equations_in_two_variables/families/scenario.py does.

  esc.inference_alt1                which inference a random sample's majority supports for the population it was
                                    drawn from (easy MCQ). Parent: claims.py `inference`.
  esc.inference_med1_alt1           the same, with the result given as a count of the sample rather than a
                                    percent, so the majority must be worked out first (medium MCQ). Parent:
                                    inference_med.py `inference_med1`.
  esc.must_be_true_alt1             two or three numbered statements about a random sample and the population it
                                    came from; which must be true (medium MCQ). Parent: claims.py `must_be_true`.
  esc.sample_quality_alt1           what the sampling method does and does not support: a random sample of the
                                    population (the case's own setup) or one that is not (the template's own text:
                                    whoever could be reached, whoever chose to answer, the most recent records, the
                                    units easiest to reach) (hard MCQ). Parent: method.py `sample_quality`.
  esc.sample_quality_easy1_alt2     a sample drawn from one age group only, asked about the whole population: which
                                    statement about the survey is true (easy MCQ). Parent: quality_easy.py
                                    `sample_quality_easy1`, REPLACED by quality_easy_alt.py
                                    `sample_quality_easy1_alt1`, whose corrected pool this uses.
  esc.sampling_method_supply_alt3   which way of choosing about n members of a population is least likely to
                                    produce selection bias (easy and medium MCQ, the tier by seed as the parent
                                    does). Parent: supply.py `sampling_method`; wrong answers from the corrected
                                    pool of supply_method_alt2.py (no word of the key's its own).
  esc.generalize_alt1               the largest group the results reach, when the sample was drawn at random from
                                    one age group of a population, or was made of volunteers from it (hard MCQ).
                                    Parent: scope.py `generalize`.

Every survey case describes a random sample (the contract asks for it). A template that needs a sample that is not
random writes that method in its own words; it never edits or contradicts the case's setup, which it then does not
print. Which option is correct is never stated here: it follows from the method the stem prints, by the rule of
the parent, and audit.py and option_check.py work it out again from the printed text.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....scenarios import draw, fill, pick, units
from .claims import KINDS, ROMAN, SHORT, _label, _series, _subsets

__all__ = ["inference_alt1", "inference_med1_alt1", "sample_quality_alt1", "sampling_method_alt3",
           "generalize_alt1", "must_be_true_alt1", "sample_quality_easy1_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _case(rng, ok, case_id):
    return pick(rng, "survey", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _n(v) -> str:
    return units.number(v)


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _the(actor: str) -> str:
    """"an airline" -> "the airline"."""
    for art in ("a ", "an "):
        if actor.startswith(art):
            return "the " + actor[len(art):]
    return actor


def _kind(case) -> str:
    return case.roles["population"].kind


def _people(case) -> bool:
    return _kind(case).startswith("count.people.")


def _draw3(rng, case):
    N = draw(rng, case, "population")
    n = draw(rng, case, "sample")
    p = draw(rng, case, "share")
    if not n < N:
        raise ItemError("the sample must be smaller than the population")
    if (n * p / 100).denominator != 1:
        raise ItemError("the share of the sample has to be a whole number of units")
    return N, n, p


# ------------------------------------------------------------- the inference

# The parent's misconceptions (claims.py `inference`) that keep to the sampling frame. The case names one
# population, the one its sample was drawn from, so the parent's three about other populations have no
# words here.
INFER_WHY = {
    "frame_strong": "kept to the sampling frame but read the sample's percentage as the population's",
    "frame_flip": "read the minority response of the sample as its majority response",
    "frame_all": "read a majority of the sample as every member of the population",
    # the same mistake the other way: "None of" when a minority of the sample has the trait
    "frame_none": "read a minority of the sample as no member of the population at all",
}


def inference_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Which inference the sampling frame and the sample's majority support, in a scenario-library situation."""
    case = _case(rng, lambda c: True, case_id)
    N, n, p = _draw3(rng, case)
    if not (p <= 35 or p >= 65):
        raise ItemError("a percentage this close to half supports no 'most' claim")
    # Most cases report a minority trait (a defect, a share who would pay more), so a free draw keeps only some
    # of its minority draws; the parent reports either response, and so keys "most" either way about as often.
    if p < 50 and rng.random() < 0.7:
        raise ItemError("this draw's minority result is left for another, to balance the two directions")
    many, trait = case.text["member_many"], case.text["trait"]
    pop = f"the {_n(N)} {many}"
    most, fewer = f"Most of {pop} {trait}.", f"Fewer than half of {pop} {trait}."
    if p > 50:
        key, flip = most, fewer
        strong, every = f"At least {_n(p)}% of {pop} {trait}.", f"All of {pop} {trait}."
    else:
        key, flip = fewer, most
        strong, every = f"At most {_n(p)}% of {pop} {trait}.", f"None of {pop} {trait}."
    wrong = [Mis(INFER_WHY["frame_strong"], strong), Mis(INFER_WHY["frame_flip"], flip),
             Mis(INFER_WHY["frame_all" if p > 50 else "frame_none"], every)]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    stem = (f"{fill(case, 'setup', {'sample': n, 'population': N})} Of these {_n(n)} {many}, {_n(p)}% {trait}. "
            "Which of the following inferences can appropriately be drawn from this result?")
    why = (f"The {many} were selected at random from {pop}, so a claim about that group is licensed; "
           f"{_n(p)}% of one sample estimates the population's percentage rather than fixing it, so only a "
           f"claim about most or fewer than half is supported. Here, {key[0].lower() + key[1:]}")
    P = dict(kind="esc.inference_alt1", case=case.id, N=int(N), n=int(n), p=int(p), many=many, trait=trait,
             texts=list(choices))
    return Item("esc.inference_alt1", "evaluating a statistical claim", "easy", seed, stem,
                "mcq", E(0), letter, why, choices, reasons, list(choices), params=P)



MED_ASKS = (
    "Which of the following inferences can appropriately be drawn from this sample?",
    "Based on this sample, which of the following inferences is most appropriate?",
    "Which of the following conclusions is best supported by this sample?",
)


def inference_med1_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Which inference a random sample supports, from a count rather than a percent, in a scenario-library
    situation."""
    case = _case(rng, lambda c: True, case_id)
    N, n, p = _draw3(rng, case)
    k = int(n * p / 100)
    if n == 100:
        raise ItemError("out of 100 the count is the percentage, and nothing is left to translate")
    if not (p <= 35 or p >= 65):
        raise ItemError("a count this close to half supports no 'most' claim")    # the parent's shares
    if k < 2:
        raise ItemError("the count must be a plural part of the sample")
    if p < 50 and rng.random() < 0.7:
        raise ItemError("this draw's minority result is left for another, to balance the two directions")
    ask = MED_ASKS[rng.randrange(len(MED_ASKS))]
    many, trait = case.text["member_many"], case.text["trait"]
    pop = f"the {_n(N)} {many}"
    most, fewer = f"Most of {pop} {trait}.", f"Fewer than half of {pop} {trait}."
    if p > 50:
        key, flip = most, fewer
        flip_why = "read the minority response of the sample as its majority response"
        strong, every = f"At least {_n(p)}% of {pop} {trait}.", f"All of {pop} {trait}."
    else:
        key, flip = fewer, most
        flip_why = "read the count the stem reports as the majority, although it is less than half of those surveyed"
        strong, every = f"At most {_n(p)}% of {pop} {trait}.", f"None of {pop} {trait}."
    wrong = [Mis(INFER_WHY["frame_strong"], strong), Mis(flip_why, flip),
             Mis(INFER_WHY["frame_all" if p > 50 else "frame_none"], every)]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    stem = (f"{fill(case, 'setup', {'sample': n, 'population': N})} Of these {_n(n)} {many}, {_n(k)} {trait}. "
            + ask)
    why = (f"{_n(k)} of the {_n(n)} {many} is {_n(p)}%, so {'most' if p > 50 else 'fewer than half'} of the "
           f"sample {trait}. The {many} were selected at random from {pop}, so only a claim about that group is "
           f"supported, and one sample estimates the group's share rather than fixing it, so only a claim about "
           f"most or fewer than half is supported.")
    P = dict(kind="esc.inference_med1_alt1", case=case.id, N=int(N), n=int(n), k=k, many=many, trait=trait,
             texts=list(choices))
    return Item("esc.inference_med1_alt1", "evaluating a statistical claim", "medium", seed, stem,
                "mcq", E(0), letter, why, choices, reasons, list(choices), params=P)

# ---------------------------------------------------- what the method supports

# How a sample that is not random was obtained, in the template's own words, by what the units are. Each is a
# sample the population as a whole had no fair route into.
NOT_RANDOM = {
    "people": "Only the first {n} {many} who could be reached by phone were included in the sample.",
    # visitors, guests and travelers over a day or a season: no one holds their phone numbers
    "visitors": "Only the first {n} {many} who could be reached were included in the sample.",
    # a case may call its households "homes", which cannot answer a phone or a survey: the method names them
    # households
    "households": "Only the first {n} households that could be reached by phone were included in the sample.",
    "records": "Only the {n} most recent {many} were included in the sample.",
    "listed": "Only the first {n} {many} on the list were included in the sample.",
    "things": "Only the {n} {many} that were easiest to reach were included in the sample.",
}
SELF_SELECTED = {
    "people": "The question was posted online, and only the first {n} {many} who chose to answer were included "
              "in the sample.",
    "households": "The question was posted online, and only the first {n} households that chose to answer were "
                  "included in the sample.",
}
SELF_SELECTED["visitors"] = SELF_SELECTED["people"]


def _units(case) -> str:
    k = _kind(case)
    if k in ("count.people.event", "count.people.visitors.period"):
        return "visitors"
    if k.startswith("count.people."):
        return "people"
    if k == "count.households":
        return "households"
    if k == "count.jobs.period":
        return "records"
    if k in ("count.items.inventory", "count.vehicles.period"):
        return "listed"
    if k == "count.items.sold.period":
        return "sold"           # already sold or shipped out: no handy way to reach some of them is honest
    return "things"


# The parent's statements (method.py SAYS, the "must be true" set), worded for a percent and a population the
# case names. Only a statement about the method can be the answer.
QUALITY = {
    "pop_value": "Of all {N} {label}, {p}% {trait}.",
    "too_small": "No conclusion should be drawn about all {N} {label} because the sample size is too small.",
    "flawed": "The sampling method is flawed and may produce a biased estimate of this percent for all {N} "
              "{label}.",
    "not_flawed": "The sampling method is not flawed and is likely to produce an unbiased estimate of this "
                  "percent for all {N} {label}.",
}
QUALITY_WHY = {
    "pop_value": "read the sample's own figure as the population's",
    "too_small": "blamed the size of the sample, when it is the way the sample was chosen that decides whether "
                 "the estimate is biased",
    ("flawed", True): "called a sound sampling method flawed",
    ("not_flawed", False): "read a sample that was not drawn at random from the population as if it had been",
}


def sample_quality_alt1(rng: random.Random, seed: int, *, case_id=None, method=None) -> Item:
    """What a sampling method does, and does not, entitle anyone to say, in a scenario-library situation."""
    case = _case(rng, lambda c: True, case_id)
    N, n, p = _draw3(rng, case)
    kind = _units(case)
    methods = ["random", "random", "convenience", "self_selected"] if kind in SELF_SELECTED else \
        ["random"] if kind == "sold" else ["random", "convenience"]
    method = method or methods[rng.randrange(len(methods))]
    if method == "self_selected" and kind not in SELF_SELECTED:
        raise ItemError("only people choose to answer")
    if method == "convenience" and kind not in NOT_RANDOM:
        raise ItemError("no convenience method fits units already sold or shipped out")
    sound = method == "random"
    many, trait = case.text["member_many"], case.text["trait"]
    label = case.roles["population"].label
    at = dict(n=_n(n), N=_n(N), p=_n(p), many=many, trait=trait, label=label)
    if sound:
        how = fill(case, "setup", {"sample": n, "population": N})
    else:
        intro = f"{_cap(case.actor)} wanted to estimate what percent of the {_n(N)} {label} {trait}."
        text = (NOT_RANDOM if method == "convenience" else SELF_SELECTED)[kind]
        how = intro + " " + text.format(**at)
    stem = f"{how} Of these {_n(n)} {many}, {_n(p)}% {trait}. Which of the following statements must be true?"

    names = ["pop_value", "too_small", "flawed", "not_flawed"]
    key_name = "not_flawed" if sound else "flawed"
    texts = {nm: QUALITY[nm].format(**at) for nm in names}
    wrong = []
    for nm in names:
        if nm == key_name:
            continue
        why = QUALITY_WHY.get(nm) or QUALITY_WHY[(nm, sound)]
        wrong.append(Mis(why, texts[nm]))
    choices, reasons, letter = assemble_text(texts[key_name], wrong, rng)
    how_word = {"random": "selected at random from the population the question is about",
                "convenience": "whichever units were easiest to get, not a random selection",
                "self_selected": "whoever chose to answer"}[method]
    why = (f"The sample was {how_word}, so the method "
           + ("supports an unbiased estimate for " if sound else "cannot be trusted to represent ")
           + f"all {_n(N)} {label}.")
    P = dict(kind="esc.sample_quality_alt1", case=case.id, method=method, N=int(N), n=int(n), p=int(p),
             says=names, statements=[texts[nm] for nm in names], texts=list(choices))
    return Item("esc.sample_quality_alt1", "evaluating a statistical claim", "hard", seed, stem, "mcq", E(0),
                letter, why, choices, reasons, list(choices), params=P)


# ------------------------------------------------------- choosing the sample

# The corrected pool of supply_method_alt2.py, worded for a scenario-library population whose records sort its
# members into age groups of very different sizes (the template's own fact, which every population of people
# with records has). "Randomly", "list" and "all" are shared by the key and wrong answers alike.
METHOD = {
    "random_population": "Randomly select {n} {many} from the list of all {N} {label}.",
    "voluntary": "Invite all {N} {label} to answer an online survey, and use the first {n} replies.",
    "convenience": "Survey the first {n} {many} who can be reached by phone.",
    "subgroup": "Randomly select {n} {many} from the list of all {many} in the largest age group.",
    "stratified_population": "Randomly select {many} from each age group, with the number from each group in "
                             "proportion to its share of all {N} {label}, for {n} in all.",
    "unequal_strata": "Randomly select {per} {many} from each of the {k} age groups, for {n} in all, although "
                      "the groups differ in size.",
    "quota_convenience": "From each age group, survey the first {many} who can be reached by phone, with the "
                         "number from each group in proportion to its share of all {N} {label}, for {n} in all.",
}
# The mistake a student makes by choosing each biased method ("you ..."): supply_method_alt2.py WHY, with "at
# hand in one place" said as "easiest to reach", since these methods reach people by phone or online.
METHOD_WHY = {
    "voluntary": "trusted replies from people who chose to answer, although they can differ from those who did "
                 "not",
    "convenience": "trusted whoever was easiest to reach to stand for the whole population",
    "subgroup": "let one part of the population stand for all of it, although no one from the other parts could "
                "be chosen",
    "unequal_strata": "took the same number from each part, although the parts differ in size, so the small "
                      "parts count too much",
    "quota_convenience": "kept each part at its share, but let whoever was easiest to reach fill each share "
                         "instead of choosing at random",
}
EASY_WRONG = ("voluntary", "convenience", "subgroup")
MEDIUM_WRONG = ("unequal_strata", "subgroup", "voluntary")


def _listed_people(case) -> bool:
    """Members, customers, patients, employees or account holders of one organization, which keeps a list of
    them (a town's residents or a train's riders are left out: no one list holds them with their ages)."""
    return _kind(case) == "count.people.members"


def sampling_method_alt3(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Which way of choosing the sample gives the whole population a fair route in, in a scenario-library
    situation."""
    tier = "easy" if seed % 2 == 0 else "medium"
    case = _case(rng, _listed_people, case_id)
    N = draw(rng, case, "population")
    n = draw(rng, case, "sample")
    k = rng.randint(3, 5)
    if not n < N:
        raise ItemError("the sample must be smaller than the population")
    if n % k:
        raise ItemError("the sample does not split evenly over the groups")
    many, trait = case.text["member_many"], case.text["trait"]
    label = case.roles["population"].label
    at = dict(n=_n(n), N=_n(N), many=many, label=label, k=k, per=_n(n // k))
    if tier == "easy":
        tags = ["random_population"] + list(EASY_WRONG)
    else:
        tags = ["stratified_population", "quota_convenience"] + rng.sample(MEDIUM_WRONG, 2)
    options = [(tag, METHOD[tag].format(**at)) for tag in tags]
    choices, reasons, letter = assemble_text(options[0][1], [Mis(METHOD_WHY[t], x) for t, x in options[1:]], rng)
    stem = (f"{_cap(case.actor)} wants to estimate what percent of the {_n(N)} {label} {trait}. Records show "
            f"that these {many} fall into {k} age groups of very different sizes. The plan is to survey about "
            f"{_n(n)} {many}. Which of the following methods is least likely to produce selection bias?")
    why = ("Every member of the target population needs a route into the sample, "
           + ("so the sample should be drawn at random from a list of everyone. " if tier == "easy" else
              "each part must keep its share of the population, and the members from each part must be chosen "
              "at random. ")
           + options[0][1])
    P = dict(kind="esc_supply_method_alt3", case=case.id, N=int(N), n=int(n), k=k, methods=tags,
             whole=f"the list of all {_n(N)} {label}", texts=list(choices))
    return Item("esc.sampling_method_supply_alt3", "representative samples", tier, seed, stem, "mcq", E(0),
                letter, why, choices, reasons, params=P)


# ------------------------------------------------------- how far results reach

# The parent's rule (scope.py): a random sample reaches the group it was drawn from and no further; volunteers
# reach only themselves. The case gives the population, its members and the trait; the template adds the one
# containment fact the question turns on, that the members fall into age groups, and draws from one of them.
# Each wrong answer carries the parent's name for the population it reaches for.
GEN_WHY = {
    ("sample", True): "stopped at the {many} who answered, although a random selection from one age group "
                      "reaches that whole age group",
    ("whole", True): "generalized from the one age group the sample was drawn from to the whole population, "
                     "although no one outside that age group could be chosen",
    ("other", True): "applied the result to a group the sample was never drawn from, rather than to the group it "
                     "was drawn from",
    ("frame", False): "read a sample that was not selected at random as if it had been, and generalized from it "
                      "to {text}",
    ("whole", False): "read a sample that was not selected at random as if it had been, and generalized from it "
                      "to {text}",
    ("other", False): "read a sample that was not selected at random as if it had been, and generalized from it "
                      "to {text}",
}
GEN_ENDS = ("youngest", "oldest")


def generalize_alt1(rng: random.Random, seed: int, *, case_id=None, method=None) -> Item:
    """Which group the results of a survey reach, in a scenario-library population split by age."""
    case = _case(rng, _listed_people, case_id)
    N = draw(rng, case, "population")
    n = draw(rng, case, "sample")
    p = draw(rng, case, "share")
    k = rng.randint(3, 5)
    if not 2 * n * k <= N:
        raise ItemError("the sample must be well inside one age group")
    if (n * p / 100).denominator != 1:
        raise ItemError("the share of the sample has to be a whole number of people")
    method = method or ("random", "volunteer")[rng.randrange(2)]
    end = GEN_ENDS[rng.randrange(2)]
    far = GEN_ENDS[1 - GEN_ENDS.index(end)]
    many, trait = case.text["member_many"], case.text["trait"]
    label = case.roles["population"].label
    if method == "random":
        took = f"{_cap(_the(case.actor))} selected {_n(n)} {many} at random from the {end} age group and surveyed them."
    else:
        took = (f"{_cap(_the(case.actor))} invited the {many} in the {end} age group to answer a survey, and "
                f"{_n(n)} of them volunteered.")
    stem = (f"{_cap(case.actor)} wanted to know what percent of the {_n(N)} {label} {trait}. Records show that "
            f"these {many} fall into {k} age groups. {took} Of the {_n(n)} {many} who answered, {_n(p)}% {trait}. "
            f"What is the largest group to which the results of this survey can be generalized?")
    texts = {"sample": f"All the {_n(n)} {many} who answered",
             "frame": f"All the {many} in the {end} age group",
             "whole": f"All of the {_n(N)} {label}",
             "other": f"All the {many} in the {far} age group"}
    sound = method == "random"
    key_name = "frame" if sound else "sample"
    wrong = [Mis(GEN_WHY[(nm, sound)].format(many=many, text=t[0].lower() + t[1:]), t)
             for nm, t in texts.items() if nm != key_name]
    choices, reasons, letter = assemble_text(texts[key_name], wrong, rng)
    why = (f"The {many} were selected at random from the {end} age group, so the results reach that group and no "
           f"wider one." if sound else
           f"The {many} were volunteers, not a random selection, so the results reach only the {_n(n)} {many} who "
           f"answered.")
    P = dict(kind="esc.generalize_alt1", case=case.id, method=method, N=int(N), n=int(n), p=int(p), k=k,
             end=end, many=many, label=label, texts=list(choices))
    return Item("esc.generalize_alt1", "evaluating a statistical claim", "hard", seed, stem, "mcq", E(0), letter,
                why, choices, reasons, list(choices), params=P)



# ------------------------------------------------- what one sample establishes

# The parent's statement kinds (claims.py KINDS), worded for the case's units and trait. A statement about the
# population, or about what another sample would show, does not have to be true; a statement about the sample
# itself is arithmetic. The parent's "a different town" statement has no words here: the case names one
# population.
MBT_FALSE = ("population_exact", "repeat_exact")
MBT_LIVE = ("sample_report", "count_sample", "majority_sample")
MBT_TEXT = {
    "population_exact": "Of all {N} {many}, {p}% {trait}.",
    "repeat_exact": "In any other random sample of {n} of the {N} {many}, exactly {p}% {trait}.",
    "sample_report": "Of the {n} {many} in the sample, {p}% {trait}.",
    "count_sample": "Of the {n} {many} in the sample, {count} {trait}.",
    "majority_sample": "More than half of the {n} {many} in the sample {trait}.",
}


def _mbt_holds(kind: str, n, p, count) -> bool:
    if kind in MBT_FALSE:
        return False                    # one sample estimates; it does not fix
    if kind == "sample_report":
        return True
    if kind == "count_sample":
        return count * 100 == p * n
    return p > 50                       # majority_sample


def must_be_true_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Two or three numbered statements; which of them a random sample establishes, in a scenario-library
    situation."""
    case = _case(rng, lambda c: True, case_id)
    N, n, p = _draw3(rng, case)
    count = int(n * p / 100)
    if p == 50:
        raise ItemError("exactly half is neither more nor less than half")
    total = rng.choice((2, 2, 3))
    pool = list(MBT_FALSE) + list(MBT_LIVE)
    rng.shuffle(pool)
    stmts = pool[:total]
    if total == 3 and not any(k in MBT_LIVE for k in stmts):
        stmts[rng.randrange(3)] = MBT_LIVE[rng.randrange(len(MBT_LIVE))]
    if len(set(stmts)) != total:
        raise ItemError("two or three different statements")
    many, trait = case.text["member_many"], case.text["trait"]
    at = dict(N=_n(N), n=_n(n), p=_n(p), count=_n(count), many=many, trait=trait)
    lines = [MBT_TEXT[k].format(**at) for k in stmts]
    truth = tuple(i for i, k in enumerate(stmts) if _mbt_holds(k, n, p, count))
    if total == 3 and not truth:
        raise ItemError("a free three-statement draw cannot print None as the key")
    stem = (f"{fill(case, 'setup', {'sample': n, 'population': N})} Of these {_n(n)} {many}, {_n(p)}% {trait}. "
            "Based on this information, which of the following statements must be true?\n"
            + "\n".join(f"{ROMAN[i]}. {t}" for i, t in enumerate(lines)))
    subsets = [s for s in _subsets(total) if s != truth]
    if total == 2:
        picked = subsets
    else:
        allowed = [s for s in subsets if s]
        rng.shuffle(allowed)
        picked = allowed[:3]
    wrong = []
    for s in picked:
        off = [i for i in range(total) if (i in s) != (i in truth)]
        fmt = dict(p=f"{_n(p)}%", n=_n(n), count=_n(count))
        if len(off) == 1 and stmts[off[0]] not in ("count_sample", "majority_sample"):
            why = KINDS[stmts[off[0]]]["if_in" if off[0] in s else "if_out"]
        elif len(off) == 1:
            why = SHORT[stmts[off[0]]]["if_in" if off[0] in s else "if_out"].format(**fmt)
        else:
            why = _series([SHORT[stmts[i]]["if_in" if i in s else "if_out"].format(**fmt) + f" ({ROMAN[i]})"
                           for i in off])
        wrong.append(Mis(why, _label(s, total)))
    choices, reasons, letter = assemble_text(_label(truth, total), wrong, rng)
    why = ("A single sample estimates the population but does not fix it, so "
           + ("no statement" if not truth else "only " + " and ".join(ROMAN[i] for i in truth))
           + " must be true.")
    P = dict(kind="esc.must_be_true_alt1", case=case.id, N=int(N), n=int(n), p=int(p), count=count,
             stmts=list(stmts), lines=lines, texts=list(choices), total=total)
    return Item("esc.must_be_true_alt1", "evaluating a statistical claim", "medium", seed, stem, "mcq", E(0),
                letter, why, choices, reasons, list(choices), params=P)



# ------------------------------------------------- one age group, easy tier

# The corrected easy pool (quality_easy_alt.py): one of three true ways of saying the sample is unsound, the group
# left out, a random draw from the group already asked, and one of the sample's result read as the population's
# ("most", "fewer than half" or "half", as the sample went) or more of the group already asked.
EASY_TRUE = {
    "biased": "The survey sample is biased because it is not representative of {pop_all}.",
    "not_random": "Those who responded to the survey were not a random sample of {pop_all}.",
    "random_remedy": "The survey sample should have been selected at random from {pop_all}.",
}
EASY1_WRONG = {
    "random_sub": ("The survey sample should have been selected at random from all the {sub}.",
                   "made the choice random but kept it within the same group, which still leaves out the rest of "
                   "the population"),
    "only_other": ("The survey sample should have consisted entirely of {othersub}.",
                   "swapped one unrepresentative group for another instead of sampling the whole population"),
    "pop_majority": ("It shows that {share} of {pop} {trait}.",
                     "read a result about the sample as a result about the population"),
    "more_sub": ("The survey sample should have included more {sub}.",
                 "proposed more of the very group that is already over-represented"),
}


def sample_quality_easy1_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """A sample of one age group, asked about the whole population, in a scenario-library situation."""
    case = _case(rng, _listed_people, case_id)
    N, n, p = _draw3(rng, case)
    k = rng.randint(3, 5)
    if not 2 * n * k <= N:
        raise ItemError("the sample must be well inside one age group")
    end = GEN_ENDS[rng.randrange(2)]
    many, trait = case.text["member_many"], case.text["trait"]
    label = case.roles["population"].label
    # the population is named without its size in the options, as the groups beside it are: a number only the
    # key printed would point at it
    at = dict(pop_all=f"all the {label}", pop=f"the {label}", sub=f"{many} in the {end} age group",
              othersub=f"{many} who are not in the {end} age group", trait=trait,
              share="most" if p > 50 else "fewer than half" if p < 50 else "half")
    key_name = ("biased", "not_random", "random_remedy")[rng.randrange(3)]
    # random_sub and only_other both say "The survey sample should have ...", so a key that does not (biased,
    # not_random) always has the sample's result read as the population's beside it, never a third "should
    # have" that would leave the key the only option of its kind
    third = "pop_majority" if key_name != "random_remedy" or rng.randrange(2) else "more_sub"
    names = ["random_sub", "only_other", third]
    key = EASY_TRUE[key_name].format(**at)
    wrong = [Mis(EASY1_WRONG[nm][1], EASY1_WRONG[nm][0].format(**at)) for nm in names]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    stem = (f"{_cap(case.actor)} wanted to know what percent of the {_n(N)} {label} {trait}. Records show that "
            f"these {many} fall into {k} age groups. {_cap(_the(case.actor))} surveyed {_n(n)} {many} from the "
            f"{end} age group. Of those surveyed, {_n(p)}% {trait}. Which of the following is true about the "
            f"survey?")
    why = (f"The sample was drawn only from the {end} age group, not selected at random from all the {label}, "
           f"so it cannot be trusted to represent them. Choosing at random from the same group would not change "
           f"that. {key}")
    statements = [key] + [w.value for w in wrong]
    P = dict(kind="esc.sample_quality_easy1_alt2", case=case.id, method="subgroup", N=int(N), n=int(n), p=int(p),
             k=k, end=end, pop_all=at["pop_all"], says=[key_name] + names, statements=statements,
             texts=list(choices))
    return Item("esc.sample_quality_easy1_alt2", "evaluating a statistical claim", "easy", seed, stem, "mcq",
                E(0), letter, why, choices, reasons, list(choices), params=P)
