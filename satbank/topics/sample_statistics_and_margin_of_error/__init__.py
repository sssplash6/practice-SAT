"""Problem-Solving and Data Analysis -> Sample Statistics and Margin of Error.

Twelve templates over the 18 official items. Half of them answer with a
number -- a sample statistic scaled up to the population it came from -- and
half answer with a sentence about what an estimate and its margin of error
do and do not license. The second half is where the topic is hard, and it is
built the way `evaluating_statistical_claims` is built: **nothing states
which option is correct.**

`study.py` holds the whole of the reasoning. A template is handed a study --
how the units were chosen, how many, what was estimated, with what margin,
and whether the page states the size of the population -- renders that study
into the stem, renders four claims into four sentences, and then asks
`study.supported` which of the four the study licenses. Exactly one must, or
the draw is refused. Move any part of the study and the page moves with it:
take the margin away and the interval claims stop holding; take the
randomness away and nothing about the population is licensed at all, so "no
conclusion can be made" becomes the answer; state the population's size and
a claim about a *count* becomes readable, which is the only difference
between official item 2.7, where such a claim is the key, and official item
1.4, where the same shape of sentence is a distractor.

The four confusions the topic exists to separate are the distractor pool,
and each one falls out of the rule rather than being asserted:

* the interval is **plausible, not certain** -- a claim carrying "it is not
  possible", "must" or "exactly" asks for a confidence a sample never gives;
* the margin describes the **population parameter**, not the sample and not
  individuals -- those are not things the study reports at all;
* a **larger sample narrows** the interval, and the stem's "the same method"
  closes off every other explanation (`sstat.margin_size`);
* the statistic is a **point estimate**, so "the value is E" is false even
  though E is the number the study reported.

`audit.py` writes the rule out a second time, over its own value sets, and
takes the printed sentences apart with its own patterns. `option_check.py`
writes it a third time and reads the numbers off the printed **stem** rather
than out of `item.params`.
"""

from __future__ import annotations

from ...topic import Topic
from ...multikey import keyed_all
from .audit import AUDITS
from .families import design as D
from .families import estimate as E
from .families import interpret as I
from .families import supply as U
from .families import estimate_alt as EA
from .families import bluebook_kinds as BK
from .families import interpret_alt as IA
from .families import supply_alt as UA
from .families import depth as DP
from .families import traps_alt as TA
from .families import scenario as SC
from .families import scenario_w3 as SW3
from .families import fixes_t5 as T5F
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "sstat.sample_percent_grid": U.sample_percent,
    "sstat.population_estimate_grid": U.population_estimate,
    "sstat.margin_lower_grid": U.interval_lower,
    "sstat.scale_count": E.scale_count,
    "sstat.scale_group": E.scale_group,
    "sstat.scale_range": E.scale_range,
    "sstat.scale_two_way": E.scale_two_way,
    "sstat.scale_frequency": E.scale_frequency,
    "sstat.interpret_mean": I.interpret_mean,
    "sstat.interpret_percent": I.interpret_percent,
    "sstat.interpret_table": I.interpret_table,
    "sstat.subgroup_claim": I.subgroup_claim,
    "sstat.count_claim": I.count_claim,
    "sstat.plausible_count": D.plausible_count,
    "sstat.margin_size": D.margin_size,
    # wave m1: the same mathematics in new situations and sentence shapes
    "sstat.sample_percent_grid_alt1": UA.sample_percent_alt,
    "sstat.population_estimate_grid_alt1": UA.population_estimate_alt,
    "sstat.margin_lower_grid_alt1": UA.interval_lower_alt,
    "sstat.scale_count_alt1": EA.scale_count_alt,
    "sstat.scale_group_alt1": EA.scale_group_alt,
    "sstat.scale_range_alt1": EA.scale_range_alt,
    "sstat.scale_two_way_alt1": EA.scale_two_way_alt,
    "sstat.scale_frequency_alt1": EA.scale_frequency_alt,
    "sstat.interpret_table_alt1": IA.interpret_table_alt,
    "sstat.subgroup_claim_alt1": IA.subgroup_claim_alt,
    "sstat.count_claim_alt1": IA.count_claim_alt,
    "sstat.margin_size_alt1": IA.margin_size_alt,
    # wave m1 C2: new kinds met in the Bluebook practice tests
    "sstat.poll_margin": BK.poll_margin,
    "sstat.mean_money": BK.mean_money,
    # wave m2 D: medium and hard depth
    "sstat.interpret_mean_med1": DP.interpret_mean_med1,
    "sstat.margin_lower_grid_med1": DP.margin_lower_grid_med1,
    "sstat.count_interval": DP.count_interval,
    "sstat.plausible_count_hard1": DP.plausible_count_hard1,
    "sstat.count_interval_hard1": DP.count_interval_hard1,
    # meeting 2026-12-07 task 5: corrected siblings, each replacing its
    # parent(s) in serving (satbank.serving.REPLACED)
    "sstat.scale_group_alt2": TA.scale_group_alt2,
    "sstat.poll_margin_alt1": TA.poll_margin_alt1,
    "sstat.scale_count_alt2": TA.scale_count_alt2,
    "sstat.scale_count_alt3": TA.scale_count_alt3,
    # meeting 2026-12-07 task 3 (group T7): scenario siblings that serve in a
    # parent's place part of the time (satbank.serving.VARIANTS); situations
    # from satbank/scenarios, structure survey (families/scenario.py)
    "sstat.sample_percent_grid_alt2": SC.sample_percent_alt2,
    "sstat.population_estimate_grid_alt2": SC.population_estimate_alt2,
    "sstat.scale_count_alt4": SC.scale_count_alt4,
    # meeting 2026-12-07 task 3 wave 3 (group W3g): scenario siblings, structure
    # survey (families/scenario_w3.py)
    "sstat.count_interval_alt1": SW3.count_interval_alt1,
    "sstat.count_claim_alt2": SW3.count_claim_alt2,
    "sstat.scale_two_way_alt2": SW3.scale_two_way_alt2,
    # meeting 2026-12-07 task 5: corrected siblings, served in place of their
    # parents (families/fixes_t5.py; satbank.serving.REPLACED)
    "sstat.scale_two_way_alt3": T5F.scale_two_way_alt3,
}

# "the best estimate of the number of people" never says how to round 3,523.6: whole numbers on both sides are
# right (2026-12-30). alt3 asks for the nearest whole number, so it keeps the one.
for _name in ("sstat.scale_two_way", "sstat.scale_two_way_alt1"):
    TEMPLATES[_name] = keyed_all(TEMPLATES[_name])

TOPIC = Topic(
    slug="sample_statistics_and_margin_of_error",
    name="Sample Statistics and Margin of Error",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
