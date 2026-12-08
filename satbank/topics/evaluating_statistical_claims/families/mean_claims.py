"""`esc.mean_claims`: which numbered statements about a sample mean must be true.

A new kind, modelled on the medium items 2.1 and 2.3. Those report the
percentage of a random sample that gave one answer and print two or three
numbered statements; the medium step is to see that one sample estimates its
population and does not fix it, so neither the population's value nor a
second sample's has to equal the first sample's. Here the sample reports a
mean (as 3.5 does, at hard, for a convenience sample), and the statements a
mean invites are added to the ones 2.1 and 2.3 print:

* the population's mean, a second random sample's, and another population's
  equal the sample's mean: none of these must be true (2.1, 2.3);
* every unit in the sample has the mean as its own value: not true, a mean
  says nothing about any one unit;
* at least one unit in the sample is at or above the mean: true, a mean is
  never larger than every value it averages;
* the sample's total is the mean times the number of units: true exactly when
  the printed total is that product, which is arithmetic;
* the sample's mean is the printed value: true, it restates the data;
* the sample's mean is an estimate of the population's mean: true, the units
  were selected at random from that population (the other side of 2.1 and
  2.3's lesson).

Every draw prints at least one statement about the population (the first
group, or the estimate), so each item asks the topic's own question; the
mean-only statements never make up a whole item.

Every statement's truth is decided by `_holds` from its kind and the printed
numbers; nothing here names the keyed option. The options print in the order
2.1 and 2.3 print them (fewest statements first).
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis

__all__ = ["mean_claims", "MEANS"]

ROMAN = ("I", "II", "III")

# Each study: the stem (with {n} and {m}); the population, where another sample
# would come from, a different population; and the phrases a statement is
# built from. {m} is the sample mean as printed, {t} a printed total.
MEANS: dict[str, dict] = {
    "sleep": dict(
        unit="students", pop="all students at the college", source="the college",
        other="a different college",
        qty="number of hours of sleep per night", per="hours per night",
        each="sleeps {m} hours per night",
        some="sleeps {m} hours or more per night",
        total="sleep a total of {t} hours per night",
        draw="To estimate the mean number of hours of sleep per night for the "
             "students at a large college, a researcher selected {n} students at "
             "random from all the students at the college. For the students in the "
             "sample, the mean was {m} hours per night.",
        nrange=(40, 200, 20), mrange=(58, 84)),
    "commute": dict(
        unit="employees", pop="all employees of the company", source="the company",
        other="a different company",
        qty="commute time, in minutes,", per="minutes",
        each="has a commute time of {m} minutes",
        some="has a commute time of {m} minutes or longer",
        total="have commute times that add up to {t} minutes",
        draw="A company wanted to know how long its employees take to travel to "
             "work. It chose a random sample of {n} employees from all of its "
             "employees, and the mean commute time for the employees in the sample "
             "was {m} minutes.",
        nrange=(30, 120, 10), mrange=(184, 462)),
    "apples": dict(
        unit="apples", pop="all the apples harvested at the orchard this year",
        source="this year’s harvest at the orchard",
        other="the harvest at a different orchard",
        qty="weight, in grams,", per="grams",
        each="weighs {m} grams", some="weighs {m} grams or more",
        total="weigh a total of {t} grams",
        draw="An orchard manager weighed {n} apples selected at random from this "
             "year’s harvest at the orchard. The mean weight of the apples in the "
             "sample was {m} grams.",
        nrange=(20, 80, 10), mrange=(1_504, 2_196)),
    "batteries": dict(
        unit="batteries", pop="all the batteries the factory made that week",
        source="that week’s production", other="a different factory’s production",
        qty="life, in hours,", per="hours",
        each="lasted {m} hours", some="lasted {m} hours or longer",
        total="lasted a total of {t} hours",
        draw="To check the batteries a factory made in one week, an engineer tested "
             "{n} batteries selected at random from that week’s production. The "
             "batteries tested lasted a mean of {m} hours.",
        nrange=(20, 60, 10), mrange=(96, 148)),
    "water": dict(
        unit="households", pop="all households in the town", source="the town",
        other="a different town",
        qty="water use, in gallons per day,", per="gallons per day",
        each="uses {m} gallons of water per day",
        some="uses {m} gallons of water or more per day",
        total="use a total of {t} gallons of water per day",
        draw="A town’s water department randomly selected {n} households in the "
             "town and recorded each household’s water use. For the households in "
             "the sample, the mean water use was {m} gallons per day.",
        nrange=(50, 250, 50), mrange=(1_602, 3_196)),
    "screen": dict(
        unit="students", pop="all students at the high school",
        source="the high school", other="a different high school",
        qty="screen time, in hours per day,", per="hours per day",
        each="spends {m} hours per day looking at a screen",
        some="spends {m} hours or more per day looking at a screen",
        total="spend a total of {t} hours per day looking at screens",
        draw="In a study of screen time, {n} students selected at random from a "
             "high school kept a record of the time they spent looking at a screen "
             "each day. For the {n} students, the mean was {m} hours per day.",
        nrange=(40, 160, 20), mrange=(32, 74)),
    "deliveries": dict(
        unit="packages", pop="all the packages the company delivered in March",
        source="the packages the company delivered in March",
        other="a different month’s deliveries",
        qty="delivery time, in hours,", per="hours",
        each="took {m} hours to deliver", some="took {m} hours or longer to deliver",
        total="took a total of {t} hours to deliver",
        draw="A delivery company tracked {n} packages selected at random from all "
             "the packages it delivered in March. The mean delivery time for these "
             "packages was {m} hours.",
        nrange=(40, 120, 20), mrange=(182, 468)),
    "trout": dict(
        unit="trout", pop="all the trout in the lake", source="the lake",
        other="a different lake",
        qty="length, in centimeters,", per="centimeters",
        each="measures {m} centimeters", some="measures {m} centimeters or more",
        total="measure a total of {t} centimeters",
        draw="A biologist measured {n} trout selected at random from the trout in "
             "a certain lake. The mean length of the trout measured was {m} "
             "centimeters.",
        nrange=(20, 60, 10), mrange=(224, 418)),
}

# The statements. `if_in` is the mistake of counting a false one in, or a true
# one in for a wrong reason; `if_out` the mistake of leaving a true one out.
KINDS: dict[str, dict] = {
    "pop_mean": dict(
        text="The mean {qty} for {pop} is {m}.",
        if_in="read the sample's mean as the population's, although one sample "
              "only estimates it"),
    "repeat_mean": dict(
        text="If another {n} {unit} were selected at random from {source}, their "
             "mean would be {m} {per}.",
        if_in="expected a second random sample to repeat the first sample's mean "
              "exactly"),
    "other_mean": dict(
        text="If {n} {unit} were selected at random from {other}, their mean would "
             "be {m} {per}.",
        if_in="carried the result across to a population that was never sampled"),
    "all_equal": dict(
        text="Each of the {n} {unit} in the sample {each}.",
        if_in="read the mean as every unit's own value, although values can sit "
              "above and below their mean"),
    "estimate": dict(
        text="The sample’s mean is an estimate of the mean {qty} for {pop}.",
        if_out="overlooked that a random sample's mean is an estimate of the mean "
               "of the population it was selected from"),
    "sample_mean": dict(
        text="The mean {qty} for the {n} {unit} in the sample is {m}.",
        if_out="overlooked that the statement only restates the sample's own mean, "
               "which cannot fail to be true"),
    "some_at_least": dict(
        text="At least one of the {n} {unit} in the sample {some}.",
        if_out="overlooked that a mean can never be larger than every value it "
               "averages, so some value is at least the mean"),
    "total": dict(
        text="Together, the {n} {unit} in the sample {total}.",
        if_in="did not check the total against the sample: the total is the mean "
              "times the number of units",
        if_out="overlooked that the total is exactly the mean times the number of "
               "units in the sample"),
}

# The same mistakes, short, for a wrong option that gets two or more statements
# wrong: its name lists every one of them, each with its numeral, so the name
# gives exactly the printed set. {right} is n x m as the page would print it.
SHORT: dict[str, dict] = {
    "pop_mean": dict(if_in="took the sample's mean as the population's"),
    "repeat_mean": dict(if_in="expected a second sample to repeat the mean exactly"),
    "other_mean": dict(if_in="carried the mean to a population that was never "
                             "sampled"),
    "all_equal": dict(if_in="read the mean as every unit's own value"),
    "estimate": dict(if_out="missed that a random sample's mean estimates its "
                            "population's mean"),
    "sample_mean": dict(if_out="rejected a statement that only restates the "
                               "sample's mean"),
    "some_at_least": dict(if_out="missed that some value in the sample must be at "
                                 "least the mean"),
    "total": dict(if_in="accepted a total that is not {n} × {m} = {right}",
                  if_out="missed that the total is exactly {n} × {m} = {right}"),
}


def _series(parts: list[str]) -> str:
    if len(parts) <= 2:
        return " and ".join(parts)
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


# The rationale's sentence for each statement other than the total.
WHY = {
    "pop_mean": "one sample estimates the population's mean but does not fix it.",
    "repeat_mean": "a second random sample will usually have a different mean.",
    "other_mean": "the sample says nothing about a population it was not drawn from.",
    "all_equal": "a mean says nothing about any one unit, and values can sit above "
                 "and below it.",
    "sample_mean": "it restates the mean of the sample.",
    "estimate": "the sample was selected at random from that population, so its "
                "mean estimates the population's mean.",
    "some_at_least": "if every value were below the mean, their mean would be below "
                     "it too, so at least one value is at least the mean.",
}

FALSE_KINDS = ("pop_mean", "repeat_mean", "other_mean", "all_equal", "total")
TRUE_KINDS = ("sample_mean", "some_at_least", "total", "estimate", "estimate")
# the topic's own question (2.1, 2.3): what does one random sample say about a
# population? Every draw prints at least one of these.
SAMPLING_KINDS = ("pop_mean", "repeat_mean", "other_mean", "estimate")
STATEMENT_COUNTS = (2, 3)


def _num(x: Q) -> str:
    """A printed number: thousands separated, one decimal place when needed."""
    if x.denominator == 1:
        return f"{int(x):,}"
    if (x * 10).denominator != 1:
        raise ItemError("only tenths are printed")
    whole, tenth = divmod(int(x * 10), 10)
    return f"{whole:,}.{tenth}"


def _holds(kind: str, n: int, m: Q, t: Q | None) -> bool:
    """Is this statement true of a sample of `n` units whose mean is `m`?"""
    if kind in ("pop_mean", "repeat_mean", "other_mean"):
        return False                    # one sample estimates; it does not fix
    if kind == "all_equal":
        return False                    # a mean says nothing about any one unit
    if kind in ("sample_mean", "some_at_least", "estimate"):
        return True                     # the data, and the largest value >= mean
    if kind == "total":
        return t == n * m
    raise ItemError(f"no rule for the statement kind {kind!r}")


def _label(sub: tuple, total: int) -> str:
    names = [ROMAN[i] for i in sub]
    if not names:
        return "Neither" if total == 2 else "None"
    if total == 2:
        return "I and II" if len(names) == 2 else f"{names[0]} only"
    if len(names) == 1:
        return f"{names[0]} only"
    if len(names) == 2:
        return f"{names[0]} and {names[1]} only"
    return "I, II, and III"


def _subsets(total: int) -> list[tuple]:
    out = [()]
    for i in range(total):
        out += [s + (i,) for s in out]
    return sorted(set(out), key=lambda s: (len(s), s))


def mean_claims(rng: random.Random, seed: int, *, ctx=None, n=None, m10=None,
                stmts=None, slip=None, wrongs=None, tier="medium") -> Item:
    """Two or three numbered statements about a random sample's mean; which must hold."""
    name = ctx if ctx is not None else rng.choice(sorted(MEANS))
    d = MEANS[name]
    n0, n1, nstep = d["nrange"]
    n = int(n) if n is not None else rng.randrange(n0, n1 + 1, nstep)
    m10 = int(m10) if m10 is not None else rng.randint(*d["mrange"])
    if m10 % 10 == 0:
        raise ItemError("a mean with nothing after the decimal point reads as rounded")
    m = Q(m10, 10)

    if stmts is None:
        total_n = rng.choice(STATEMENT_COUNTS)
        stmts = []
        while len(stmts) < total_n:
            true_side = rng.randrange(2)
            pool = TRUE_KINDS if true_side else FALSE_KINDS
            kind = pool[rng.randrange(len(pool))]
            if kind not in stmts:
                stmts.append(kind)
                if kind == "total" and slip is None:
                    # printed as the true product, or with the decimal point
                    # moved one place
                    slip = 1 - true_side
    stmts = list(stmts)
    total_n = len(stmts)
    if total_n not in (2, 3) or len(set(stmts)) != total_n:
        raise ItemError("two or three different statements")
    if not any(k in SAMPLING_KINDS for k in stmts):
        raise ItemError("every draw asks what one sample says about a population")
    t = n * m if "total" in stmts else None
    if t is not None and slip:
        t = t * 10                       # the decimal point moved one place
    if t is not None and t.denominator != 1:
        raise ItemError("the total is not a whole number")

    fill = dict(n=f"{n:,}", m=_num(m), t=_num(t) if t is not None else "",
                unit=d["unit"], pop=d["pop"], source=d["source"], other=d["other"],
                qty=d["qty"], per=d["per"])
    fill.update(each=d["each"].format(**fill), some=d["some"].format(**fill),
                total=d["total"].format(**fill))
    lines = [KINDS[k]["text"].format(**fill) for k in stmts]
    truth = tuple(i for i, k in enumerate(stmts) if _holds(k, n, m, t))
    if total_n == 3 and not truth:
        # `check._prose` reads a bare "None" as an unrendered placeholder, so a
        # three-statement draw never lands on, or prints, the empty answer
        raise ItemError("a three-statement draw cannot print None")

    subsets = [s for s in _subsets(total_n) if s != truth]
    if wrongs is None:
        if total_n == 2:
            picked = subsets
        else:
            allowed = [s for s in subsets if s]
            rng.shuffle(allowed)
            picked = allowed[:3]
    else:
        picked = [tuple(sorted(ROMAN.index(r) for r in w.split())) if w else ()
                  for w in wrongs]
        if truth in picked:
            raise ItemError("a named wrong answer is the set the study establishes")
    if len(picked) != 3 or len(set(picked)) != 3:
        raise ItemError("need exactly three different wrong option sets")

    rows = []
    right = _num(n * m)
    for s in picked:
        # every statement this set gets wrong: a false one counted in, or a true
        # one left out. One mistake takes its full name; two or more are listed,
        # each with its numeral, so the name gives exactly this set.
        off = [i for i in range(total_n) if (i in s) != (i in truth)]
        if len(off) == 1:
            i = off[0]
            rows.append((s, KINDS[stmts[i]]["if_in" if i in s else "if_out"]))
            continue
        rows.append((s, _series([
            SHORT[stmts[i]]["if_in" if i in s else "if_out"].format(
                n=fill["n"], m=fill["m"], right=right) + f" ({ROMAN[i]})"
            for i in off])))
    rows.append((truth, ""))
    rows.sort(key=lambda r: (len(r[0]), r[0]))
    choices = [_label(s, total_n) for s, _ in rows]
    reasons = [r for _, r in rows]
    letter = "ABCD"[next(i for i, (s, _) in enumerate(rows) if s == truth)]

    stem = (d["draw"].format(n=f"{n:,}", m=_num(m))
            + " Based on this information, which of the following statements must "
              "be true?\n"
            + "\n".join(f"{ROMAN[i]}. {line}" for i, line in enumerate(lines)))
    said = []
    for i, k in enumerate(stmts):
        if k == "total":
            right = _num(n * m)
            said.append(f"{ROMAN[i]} is true: the total is {fill['n']} × {fill['m']} = "
                        f"{right}." if i in truth else
                        f"{ROMAN[i]} is false: the total is {fill['n']} × {fill['m']} "
                        f"= {right}, not {fill['t']}.")
        else:
            said.append(f"{ROMAN[i]} {'is true' if i in truth else 'need not be true'}"
                        f": {WHY[k]}")
    why = (" ".join(said) + " So "
           + ("no statement" if not truth else
              "every statement" if len(truth) == total_n else
              "only " + " and ".join(ROMAN[i] for i in truth))
           + " must be true.")
    P = dict(kind="esc.mean_claims", ctx=name, n=n, m10=m10, stmts=stmts,
             lines=lines, texts=list(choices), total=total_n)
    return Item("esc.mean_claims", "evaluating a statistical claim", tier, seed,
                stem, "mcq", E(0), letter, why, choices, reasons, list(choices),
                params=P)
