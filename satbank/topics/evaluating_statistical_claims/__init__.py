"""Problem-Solving and Data Analysis -> Evaluating Statistical Claims.

Six templates over the 11 official items. Every item here is a sentence-valued
question, so the whole difficulty is that the answer must be *derived* rather
than written down: this topic was built twice before on a predicate that
matched the answer's text, and on a `correct_id` parameter that named it, and
both passed the full gate while reasoning about nothing.

So no file in this package -- not a template, not `sources.py`, not `audit.py`,
not `option_check.py` -- states which option is correct. Each template is given
a study: the population, the sampling frame, the method, whether there was
random assignment, and what was reported. It renders that study into the stem
and then works out which of the printed options the study supports, under four
rules:

* generalization reaches the frame the units were randomly selected from, and
  no further (`families/scope.py`);
* a causal claim needs random assignment, not merely random selection
  (`families/conclude.py`);
* a self-selected or convenience sample earns neither, and supports only a
  statement about the method (`families/method.py`);
* one sample estimates a population value and does not fix it, so a "must be
  true" claim that the percentage holds exactly, or repeats, is false
  (`families/claims.py`).

Because the stem is rendered from the same study the answer is derived from,
the two cannot disagree: changing the frame changes the printed stem and moves
the key with it, and a `wrongs=` list that names the licensed option is
refused rather than keyed.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import claims as C
from .families import conclude as K
from .families import method as M
from .families import scope as G
from .families import quality_easy as QE
from .families import supply as U
from .families import supply_alt as UA
from .families import table_alt as TA
from .families import generalize_med as GM
from .families import inference_med as IM
from .families import mean_claims as MC
from .families import table_wide as TW
from .families import supply_method_alt2 as UM
from .families import quality_easy_alt as QA
from .families import scenario as SC
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "esc.study_conclusion_supply": U.study_conclusion,
    "esc.sampling_method_supply": U.sampling_method,
    "esc.generalize": G.generalize,
    "esc.generalize_table": G.generalize_table,
    "esc.must_be_true": C.must_be_true,
    "esc.inference": C.inference,
    "esc.sample_quality": M.sample_quality,
    "esc.conclusion": K.conclusion,
    # wave m1: new wording (alt) and the easy tier (easy)
    "esc.study_conclusion_supply_alt1": UA.study_conclusion_alt,
    "esc.sampling_method_supply_alt1": UA.sampling_method_alt,
    "esc.generalize_table_alt1": TA.generalize_table_alt,
    "esc.sample_quality_easy1": QE.sample_quality_easy1,
    "esc.sample_quality_easy2": QE.sample_quality_easy2,
    # wave m2: the medium tier (items 2.1, 2.2, 2.3)
    "esc.generalize_med1": GM.generalize_med1,
    "esc.inference_med1": IM.inference_med1,
    "esc.mean_claims": MC.mean_claims,
    # meeting 2026-12-07 task 5: corrected siblings that replace a parent in
    # serving (satbank/serving.py REPLACED); the parents still generate by seed
    "esc.generalize_table_alt2": TW.generalize_table_wide,
    "esc.generalize_table_alt3": TW.generalize_table_wide_alt,
    "esc.sampling_method_supply_alt2": UM.sampling_method_alt2,
    "esc.sample_quality_easy1_alt1": QA.sample_quality_easy1_alt1,
    "esc.sample_quality_easy2_alt1": QA.sample_quality_easy2_alt1,
    # meeting 2026-12-07 task 3 (group T7): scenario siblings that serve in a
    # parent's place part of the time (satbank.serving.VARIANTS); situations
    # from satbank/scenarios, structure survey (families/scenario.py)
    "esc.inference_alt1": SC.inference_alt1,
    "esc.inference_med1_alt1": SC.inference_med1_alt1,
    "esc.sample_quality_alt1": SC.sample_quality_alt1,
    "esc.sampling_method_supply_alt3": SC.sampling_method_alt3,
    "esc.generalize_alt1": SC.generalize_alt1,
    "esc.must_be_true_alt1": SC.must_be_true_alt1,
    "esc.sample_quality_easy1_alt2": SC.sample_quality_easy1_alt2,
}

TOPIC = Topic(
    slug="evaluating_statistical_claims",
    name="Evaluating Statistical Claims",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
