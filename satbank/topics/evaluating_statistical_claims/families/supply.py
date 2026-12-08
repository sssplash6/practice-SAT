"""Study-design claims for the easy and medium multiple-choice pools.

These are sentence-valued questions, as every official item in this topic is.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, Mis, assemble_text
from .supply_alt import _why_conclusion

# The mistake a student makes by choosing each biased method, as a verb phrase
# ("you ..."), true of both the easy and the medium wording.
WHY_METHOD = {
    "voluntary": "trusted an opt-in poll, although people who choose to reply can "
                 "differ from those who do not",
    "convenience": "trusted the first people into one cafe to stand for the whole "
                   "population",
    "subgroup": "let one part of the population stand for all of it, although no "
                "one from the other parts could be chosen",
    "unequal_strata": "took the same number from each part, although the parts "
                      "differ in size, so the small parts count too much",
}


def study_conclusion(rng: random.Random, seed: int) -> Item:
    tier = "easy" if seed % 2 == 0 else "medium"
    selected = rng.choice((True, False))
    assigned = not selected if tier == "easy" else selected
    n = rng.randint(80, 600)
    options = {
        (True, True): "The program may have caused the difference, and the result may apply to the school's students.",
        (False, True): "The program may have caused the difference, but school-wide generalization is not supported.",
        (True, False): "The association may apply to the school's students, but causation is not supported.",
        (False, False): "Neither causation nor school-wide generalization is supported.",
    }
    selected_text = (f"selected {n} students at random from the school" if selected
                     else f"recruited {n} students who volunteered")
    assigned_text = ("randomly assigned them to two tutoring programs" if assigned
                     else "let each student choose one of two tutoring programs")
    key_text = options[selected, assigned]
    # each wrong conclusion is named by the claim it gets wrong (the same rule
    # as the alt1 wording): a cause without random assignment, a reach without
    # random selection, or the two swapped
    wrongs = [Mis(_why_conclusion(state, (selected, assigned)), text)
              for state, text in options.items() if state != (selected, assigned)]
    choices, reasons, letter = assemble_text(key_text, wrongs, rng)
    return Item(
        "esc.study_conclusion_supply", "study design", tier, seed,
        f"Researchers {selected_text} and {assigned_text}. Students in one "
        "program later earned higher scores. Which conclusion is best supported?",
        "mcq", E(0), letter,
        "Random selection supports generalizing an association to the sampled "
        "population; random assignment supports a causal conclusion. "
        f"Here, {key_text}",
        choices, reasons,
        params={"kind": "esc_supply_conclusion", "selected": selected,
                "assigned": assigned, "texts": choices},
    )


def sampling_method(rng: random.Random, seed: int) -> Item:
    tier = "easy" if seed % 2 == 0 else "medium"
    population = rng.choice(("students at a school", "residents of a town"))
    n = rng.randint(50, 350)
    if tier == "easy":
        options = [
            ("random_population", f"Randomly select {n} people from all {population}."),
            ("voluntary", f"Invite all {population} to answer an optional online poll until {n} reply."),
            ("convenience", f"Survey the first {n} people to enter a nearby cafe."),
            ("subgroup", f"Survey {n} people from one group within the {population}."),
        ]
    else:
        options = [
            ("stratified_population", f"Randomly select {n} people from all parts of the {population} in proportion to each part's size."),
            ("unequal_strata", f"Randomly select {n} people from each part of the {population}, despite different sizes."),
            ("voluntary", f"Let any of the {population} reply to a public invitation until {n} reply."),
            ("subgroup", f"Randomly select {n} people only from one part of the {population}."),
        ]
    key_text = options[0][1]
    choices, reasons, letter = assemble_text(
        key_text,
        [Mis(WHY_METHOD[tag], text) for tag, text in options[1:]], rng)
    return Item(
        "esc.sampling_method_supply", "representative samples", tier, seed,
        f"A researcher wants to estimate the opinion of all {population} "
        f"using a sample of about {n} people. "
        "Which method is least likely to produce selection bias?",
        "mcq", E(0), letter,
        "Every member of the target population needs a route into the sample, "
        f"and groups must keep their population weights. {key_text}",
        choices, reasons,
        params={"kind": "esc_supply_method", "methods": [tag for tag, _ in options],
                "texts": choices},
    )
