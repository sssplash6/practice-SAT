# Task 3, phase 1: math scenario diversity, measured and designed

Task 3 of `spec/meeting-2026-12-07/TASKS.md`. Notes, verbatim: "Diversify math questions with about 1,000 scenario
cases (farmer, seller, retailer)." Phase 1 is measure and design only: no template and no case is written yet.
Written 2026-12-07 (box clock). The numbers come from `tools/scenario_measure.py` (this phase's script, read only).

Rerun it on any tree:

```
SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/scenario_measure.py --sittings 300 --sets 200
```

It points `SATF_DB` at a throwaway file before importing the server, so it never touches a real database, and it
makes no HTTP request. About 5 minutes under `nice` on this box.

## 1. What students see now

### How a situation is read

Each draw's stem is labelled with the earliest *specific* situation word it holds (farm, orchard, aquarium, gym,
phone, bakery ...; about 600 words in `LEXICON` in the script), or failing that the earliest *generic* one (company,
people, dollars, water). The label has two levels:

- **actor**: the word itself in base form (farm, orchard, taxi, gym): "who or what";
- **kind**: its lexicon line (farm, tank, store, school): the kind of situation.

A draw with a label is a word problem; a template is a word problem when at least half its draws are.

Checks on the heuristic: none of the 135 exempted templates in `spec/math/m2/exempt.txt` (bare mathematics, each
confirmed by a reviewer) is classified a word problem; a spot read of 40 random draws classified 40 of 40 correctly
as word problem or bare, and gave a sensible actor for about 36 of the 40 (the misses name a minor noun, e.g.
"sand" for a building site). `--templates` prints every template with its labels for more spot reads.

### The bank (886 math templates, 40 draws each)

| | |
|---|---|
| word-problem templates (situation in half or more of draws) | **464** (52%); 23 mixed; 399 bare |
| draws with a situation | 18,032 of 35,440 (51%) |
| distinct actors per word-problem template | median **5**, mean 5.6; 32 templates have exactly 1, 80 have 2 to 3, 242 have 4 to 7, 110 have 8+ |
| distinct actors per word-problem family (280 families) | median **8**, mean 8.8; 6 families have 1, 20 have 2 to 3, 78 have 4 to 7, 176 have 8+ |
| distinct kinds per template / family | median 5 / 7 |
| draws that repeat an actor their template already showed | **85%** (15,134 of 17,716); by family 86% |
| distinct actors bank-wide | 494 over 17,716 labelled draws; 56 kinds |
| distinct first sentences per word-problem template (numbers, names flattened) | median 7 |

So over 40 draws a word-problem template shows about 5 situations: a student who meets a template eight times sees
the same situation again most of the time, with new numbers. 31 templates show one situation only, for example
`ineq.budget_max_grid` (a club buying tickets, 40 of 40), `le2.mixture_solve` (saline), `rr.exchange_fee`,
`pct.percent_table`, `lin.affine_conversion`, `nlfunc.exp_reach`, `sstat.sample_percent_grid`; 41 templates give
60% or more of their draws to one actor.

**Most used situations bank-wide** (actor, draws over 40 seeds per template, templates using it): school 530 (79),
student 489 (62), farm 426 (70), garden 372 (60), city 330 (49), population 281 (20), car 269 (31), survey 245 (24),
temperature 243 (19), bakery 219 (28), researcher 210 (20), bicycle 207 (35), store 196 (22), museum 191 (31),
tree 186 (17), factory 185 (15), club 177 (20). By kind: school 1,444 draws in 179 templates, town 957, garden 804,
farm 793, craft 725, car 636. School and school-adjacent scenes are 10% of all labelled draws; school, town, garden,
farm and craft together are 32%.

**Per topic** (templates, word-problem templates, distinct actors in the topic, share of the topic's labelled draws
taken by its top 5 actors):

| topic | tmpl | word | actors | top 5 | most used |
|---|---|---|---|---|---|
| area_and_volume | 58 | 42 | 104 | 25% | garden, factory, glass, rug |
| circles | 47 | 7 | 45 | 27% | track, lawn, clock, garden |
| equivalent_expressions | 36 | 0 | 0 | | |
| evaluating_statistical_claims | 16 | 16 | 59 | 33% | researcher, student, town, employee |
| linear_equations_in_one_variable | 45 | 18 | 86 | 20% | garden, factory, bicycle, car |
| linear_equations_in_two_variables | 67 | 39 | 126 | 18% | school, bakery, city, garden |
| linear_functions | 51 | 30 | 112 | 17% | temperature, bicycle, calories, school |
| linear_inequalities | 47 | 33 | 123 | 22% | farm, school, club, earnings |
| lines_angles_and_triangles | 53 | 5 | 18 | 43% | tree, biologist, silo, photograph |
| nonlinear_equations_and_systems | 62 | 4 | 39 | 25% | window, ferry, parking, room |
| nonlinear_functions | 84 | 45 | 129 | 22% | population, object, temperature, online |
| one_variable_data | 47 | 38 | 106 | 26% | student, book, player, employee |
| percentages | 29 | 24 | 111 | 24% | survey, box, city, company |
| probability | 29 | 28 | 79 | 21% | school, student, employee, farm |
| ratios_rates_proportions_and_units | 48 | 40 | 142 | 19% | population, school, farm, dollars |
| right_triangles_and_trigonometry | 50 | 12 | 37 | 31% | ladder, kite, designer, swim |
| sample_statistics_and_margin_of_error | 34 | 34 | 80 | 25% | student, survey, researcher, city |
| systems_of_linear_equations | 37 | 13 | 56 | 25% | school, farm, bicycle, survey |
| two_variable_data | 46 | 36 | 109 | 20% | temperature, car, student, experiment |

A topic is not short of situations in total (80 to 140 actors in the big word-problem topics); the shortage is per
template. Each template owns a private list of 3 to 8 contexts written into its own code, so variety stays inside
the template that holds it.

### A student's view

Built in process (`blueprint.module()` as `api_tests.fresh_module()` does: module 1, then module 2 with module 1's
templates as `avoid`, one Builder per learner; papers through `papers._build()` and `blueprint.twin_slots()`), 300
fresh sections and 300 paper sittings, every item labelled on its own:

| | fresh section | paper |
|---|---|---|
| word problems per module of 22 | 8.9 (40% of module items) | 8.6 |
| P(some actor twice in one module) | **22%** | 20% |
| P(some actor twice in one section of 44) | **63%** | 62% |
| items repeating an actor already shown, per section | 0.98 | 0.93 |
| P(some kind twice in one module / section) | 64% / 97% | 59% / 96% |
| items repeating a kind, per section | 3.6 | 3.4 |
| P(two templates of one family in one module) | 11% | 18% |

Actors most often met twice in one section: school, garden, farm, student, object (a thrown object), temperature,
city, car, population, bakery, store. By kind: school (131 of 300 sections), garden, town, farm, car, craft.

**Across sittings, which is where "only the numbers change" comes from.** 40 learners each sat 5 fresh sections in a
row on one Builder (nothing served twice). Of the word problems in sections 2 to 5:

- **79%** come from a family the learner already met;
- **34%** come from a family the learner already met *in the same situation* (same template family, same actor, new
  numbers);
- 46% show an actor already met in any family.

Topic practice (a mimic of `drill._pick`'s default path, 200 sets on random math topics): a set of 10 has 5.1 word
problems and P(some actor twice) 18% (kind: 38%); a set of 20 has 10.4 word problems, P(actor twice) 44%, 1.0
repeated items (kind: 68%, 2.3 items).

**Reading.** Inside one sitting the repetition is moderate and comes from crowded scenes shared by many families
(school, garden, farm). The stronger effect is over time: a template carries about 5 situations, so a returning
student keeps meeting the same family in the same story with new numbers (a third of word problems by the fifth
section). Both shrink only if one template can show many situations, which is what the library is for.

## 2. How serving chooses among a family's templates

There is **no per-template weight anywhere**. Every template is one entry in its pool, so a family with k siblings
gets about k times the traffic of a family with none, and a sibling is drawn about as often as its parent.

Measured over 600 built modules: families with siblings 219; module draws per template, parent mean 14.3 against
sibling mean 12.1 (siblings are slightly lower only because some are tier variants that fit fewer slots).

Where it happens:

- **Module building** (`server/blueprint.py`). `fill()` walks the slots from `slots(form, module)` (domain, tier,
  grid-in or not). For each slot the pool is every template of the slot's domain that can make that tier and format
  (`abilities()`, an 18-seed survey per template). It is ranked by `order_key()`: `shuffle` = (uses in this module,
  sha1(learner, template)) for test-day sittings, papers and Compete; `exposure` = (uses, the learner's exposure, the
  hash) for Training and custom tests. The first `practice.CANDIDATES` = 7 templates that yield a card of the right
  tier and format are drawn and the one with the lowest `practice.penalty()` is kept (sameness with the last 8
  items on template 100, opening words 62, skill 38, answer shape 9, difficulty 8, format 6, figure 5; plus 46 per
  earlier use of the template), with `SPR_PULL` = 400 for a wrong format. `module()` wraps `fill()`.
- **Sittings** (`server/api_tests.py`): `fresh_module()` (section, module, full SAT; shuffle, or exposure in
  Training); `_module2()` passes module 1's templates as `avoid` (they count as used once, by template id, not by
  family); papers (`server/papers.py _build()`, then `blueprint.twin_slots()` per learner: the same template per slot
  on the learner's own seed, falling back inside the topic); twins (`blueprint.twin()`); custom tests
  (`blueprint.custom()`: least-exposed template per topic).
- **Practice** (`server/drill.py _pick()`): per topic, the templates whose tiers are allowed, ranked by (uses in this
  set, crc32(session, template)), 7 candidates, the lowest `penalty + 3 x number of named reasons`. For Me's zone
  (`_aim()`) scores each (template, tier) by rating odds plus 0.05 per use. Open traps, repairs, review slots and
  queues ask for a named template. `server/practice.py build()` is the older practice path (`api_legacy.py`).
- **Every path draws through `practice.Builder.draw(key)`** (`_make()` walks the learner's seeds from
  crc32(learner, template), skips seen (template, seed) pairs and seen stems), which is the one place a scenario
  sibling can be swapped in for its parent without touching the ranking code.

The opening-words penalty (62) already favours a candidate whose first words differ from the last 8 items, so a
scenario-driven template, whose openings vary with the case, wins slightly more of the slots it is a candidate for.

## 3. The scenario library

### Goal

About 1,000 real-world cases that word-problem templates draw from, one case per seed, so one scenario template shows
hundreds of situations instead of 5. Targets, measured with `tools/scenario_measure.py` after the work:

- a scenario template shows at least 30 distinct actors in 40 draws;
- per 44-question section, the chance that the same actor appears twice falls well below today's (see the student
  view above), and the share of word problems repeating a (family, actor) the learner met in an earlier section
  falls to under a third of today's;
- no actor and no kind takes more than 3% of a structure's cases (school and farm are today's crowding).

### File layout

```
satbank/scenarios/
  __init__.py        Case, Qty and Var dataclasses; pool(structure, upto=wave); pick(rng, structure, upto)
                     (the serving map lives in satbank/serving.py, see 3.5)
  units.py           the unit table: singular, plural, abbreviation, dimension, factor to SI; qty(v, unit) renders
                     "1 foot", "2.5 feet", "$3.50"; conversions the SAT prints (1 mile = 5,280 feet ...)
  plausible.py       outer bounds per quantity kind ("speed.walk": 2 to 4.5 mph, "wage.hour": $8 to $150, ...)
  names.py           one shared, diverse pool of first names (no name that reads as a variable: no "X", "Al")
  structures/
    initial_rate.py  y = b + m x: a starting amount plus a constant rate (fee plus per unit, start plus growth)
    rate.py          y = m x: unit rate, proportional relationship, rate times time
    convert.py       unit conversion and density in context
    percent.py       percent of, percent change, markup and discount, successive changes
    ratio_mix.py     ratio, parts of a whole, mixtures and concentrations
    exponential.py   growth or decay by a percent or a factor per period, doubling, half-life
    two_item.py      two items with prices, weights or points: a x + b y = c and systems
    budget.py        an inequality budget: fixed plus per unit at most or at least a limit; two-variable limits
    survey.py        a sample from a population, a two-way table of two categories, margin of error
    data_set.py      measurements of a group of objects or people: mean, median, range, spread
    scatter.py       two measured variables with a linear or exponential trend
    shape.py         area, perimeter, volume, surface of a real object (garden, tank, rug, box, silo)
    motion.py        projectile height and quadratic revenue (small)
    triangle.py      right-triangle contexts: ladder, ramp, kite, shadow (small)
  frozen.json        case id -> sha1 of its content, per wave: a shipped case never changes
  check.py           the automated checks (3.7); python -m satbank.scenarios.check [--structure S]
  render.py          prints a structure's cases at their range corners, for writers and reviewers
```

Cases are Python literals (data, not code) so they carry comments and `Q` fractions and need no loader. One module
per structure keeps parallel writers out of each other's files.

`satbank/scenarios/` is new shared code outside any topic dir: under the m2 rules the lead creates it (step 0 below)
and records it. It changes nothing existing.

### Case schema

```python
Case(
    id="ir.equipment_yard.tractor",   # <structure prefix>.<scene>.<thing>; unique, never reused or renamed
    since="s1",                       # wave; a template pins the waves it reads, so later cases never move old seeds
    structure="initial_rate",
    domain="agriculture",             # controlled list (agriculture, commerce, travel, health, school, ...)
    actor="a farmer", actor_again="the farmer",
    scene="rents a tractor from an equipment yard",
    roles={                           # the structure's role contract, every role filled
        "fixed": Qty("delivery fee", unit="dollar", lo=25, hi=90, step=5, kind="fee.delivery"),
        "rate":  Qty("rental charge", unit="dollar", per="hour", lo=35, hi=95, step=5, kind="rental.equipment.hour"),
        "x":     Var("time", unit="hour", lo=2, hi=10, step=1, letter="h", whole=True),
        "y":     Var("total cost", unit="dollar", letter="C"),
    },
    sign=+1,                          # does y grow or fall with x
    text={                            # SAT voice, one sentence each; {role} placeholders only
        "setup": "Renting a tractor from an equipment yard costs {rate} per hour plus a one-time delivery fee of {fixed}.",
        "x_def": "the number of hours the tractor is rented",
        "y_def": "the total cost, in dollars, of renting the tractor for {x} hours",
    },
    limits={"y": (0, 1500)},          # derived values must stay inside (checked at the range corners)
    model="t9.m1.12, linear_functions 1.4",   # the official SAT items whose shape this follows (ids must exist)
    note="compact tractor rental, about $40 to $120 an hour",  # the real-world basis of the ranges
)
```

- `Qty.kind` comes from `plausible.py`; a writer cannot invent a kind, only ask the lead for one.
- `Var.whole` marks counts (people, tickets): never a fraction, never "2.5 tickets".
- Each structure module's docstring states its role contract and its text slots (3 to 5: `setup`, `x_def`,
  `y_def`, an `ask` phrase, an `interpret` phrase for "what does m mean" items). The checker enforces them.
- A case may name another structure's case with the same `scene` (a farm in `budget` and in `initial_rate`), but a
  structure counts each scene once.

### How cases plug into templates

- **New templates only.** Each scenario template is a sibling named on its parent, `<parent>_alt<k>` (so
  `math_wave.family()` and task 2's family-level avoid group it with the parent), or a new kind where no parent
  fits. Existing templates stay byte-identical; `math_wave.py status --topic` confirms it.
- A scenario sibling keeps the parent's mathematics, its named misconception pool and its difficulty labels; only
  where the words come from changes: `case = scenarios.pick(rng, "initial_rate", upto="s1")`, the numbers drawn
  from the case's ranges with the same `rng`, the stem from the case's text slots plus the template's own question
  sentence. `params` records `case` (the id) and every number; the audit recomputes from the numbers alone.
- **Stability.** `pool(structure, upto="s1")` returns the cases of waves up to s1 in a fixed order, so an appended
  wave never shifts an old seed. `frozen.json` holds a digest of every shipped case and `check.py` fails if one
  changes; a fix to a shipped case ships as a new id and the old one is retired from new waves only.
- Each scenario template must still pass the m2 contract: its own kind, audit entry, option_check reader where
  options are text, 100% named distractors, key letters 15% to 35% over 1,000 seeds, capacity 300+, no pinned draw,
  no em dash, the closest/nearest and money guard.

**Target families, ranked by how often students meet their word problems** (module items per 1,000 that are word
problems of the family, from 600 built modules; practice share from 200 one-topic practice sets; distinct actors
the family shows now):

Word problems are 40% of module items and spread thin: the top 60 families carry 57% of them. So the first wave
takes the top of the list, one scenario sibling each, and the library is shared, so later siblings cost little.

Wave s1 (first 30, in traffic order; "mod" = word-problem items per 1,000 module items, "prac" = items per 1,000 in
one-topic practice sets, "now" = distinct actors the family shows):

| # | family | structure | mod | prac | now |
|---|---|---|---|---|---|
| 1 | le2.graph_combinations | two_item | 11.7 | 1.3 | 8 |
| 2 | le2.coefficient_gridin | two_item | 8.3 | 1.8 | 8 |
| 3 | nlfunc.graph_context | motion / scatter | 7.1 | 2.3 | 20 |
| 4 | ineq.model_one_var | budget | 6.2 | 1.8 | 23 |
| 5 | ineq.whole_number_bound | budget | 6.1 | 5.0 | 32 |
| 6 | prob.freq_grouped | data_set | 6.1 | 6.5 | 11 |
| 7 | nlfunc.exp_rate | exponential | 6.0 | 0.5 | 9 |
| 8 | lin.model_value | initial_rate | 5.6 | 2.3 | 20 |
| 9 | nlfunc.quad_feature | motion | 5.6 | 1.5 | 22 |
| 10 | le2.graph_budget_equation | two_item | 5.1 | 1.5 | 9 |
| 11 | ovd.hist_mean_gap | data_set | 4.7 | 4.3 | 8 |
| 12 | nlfunc.exp_model | exponential | 4.7 | 0.8 | 14 |
| 13 | tvdata.interpret_slope | scatter | 4.6 | 4.8 | 13 |
| 14 | lin.affine_conversion | convert | 4.5 | 1.8 | 8 (parent: 1) |
| 15 | rr.rate_expression | rate | 4.4 | 5.0 | 14 |
| 16 | nlfunc.exp_reach | exponential | 4.3 | 1.5 | 10 (parent: 1) |
| 17 | ovd.new_data_set | data_set | 4.3 | 6.0 | 13 |
| 18 | tvdata.fit_slope | scatter | 4.2 | 2.3 | 11 |
| 19 | context.container_percent | shape | 4.1 | 1.3 | 13 (parent: 1) |
| 20 | le2.mixture_solve | ratio_mix | 4.0 | 1.3 | 9 (parent: 1) |
| 21 | ineq.band_scale | rate | 4.0 | 2.0 | 12 |
| 22 | le2.model_percent | ratio_mix | 3.9 | 1.3 | 13 |
| 23 | le2.model_rates | two_item | 3.7 | 1.3 | 14 |
| 24 | le2.graph_unit_mass | two_item | 3.7 | 0.8 | 7 |
| 25 | le2.interpret_coefficient | two_item | 3.5 | 1.0 | 8 |
| 26 | nlfunc.exp_period | exponential | 3.3 | 0.3 | 3 |
| 27 | lin.graph_read | initial_rate | 3.0 | 0.3 | 5 |
| 28 | nlfunc.interpret_value | exponential | 3.0 | 1.5 | 14 |
| 29 | pct.growth_factor | percent | 3.0 | 3.0 | 6 |
| 30 | sys.relation_pair | two_item | 3.0 | 4.5 | 10 |

Then, for practice (one-topic sets weight a small topic's templates heavily) and for the single-situation templates:
`esc.sample_quality`, `esc.study_conclusion_supply`, `esc.sampling_method_supply`, `esc.generalize`,
`esc.inference` (survey; 8 to 14 items per 1,000 in practice), `prob.two_way.nearest_row`,
`prob.two_way.percent_columns`, `prob.two_way.joint` (survey), `lin1.model_context`, `le2.rate_plus_fixed`,
`lin1.context_solve` (initial_rate), `sys.model_total_value` (two_item), `rr.coverage_equation` (rate),
`ineq.budget_max_grid` (budget; one situation, a club buying tickets, in 40 of 40 draws), `rr.exchange_fee`,
`pct.percent_table`, `sstat.sample_percent_grid` (one situation each).

Left out on purpose: `rtt.equilateral_logo` (2nd by traffic, but the figure carries the item and a case adds only a
noun) and families whose word share is a minority of draws (`nlfunc.evaluate`, `nlfunc.y_intercept`).

Demand per structure in wave s1: two_item 8 families, exponential 6, data_set 3, budget 2 (+1), scatter 2,
initial_rate 2 (+3), rate 2 (+1), ratio_mix 2, motion 2, survey 0 (+8), convert, shape, percent 1 each. The case
split below follows it.

### 3.5 Serving: making students see the variety

Two options.

**A. No server change.** Scenario siblings are ordinary pool entries. Each adds one entry, so a family with one new
sibling doubles its share of its domain and the skill mix of a module shifts toward the families that got siblings.
Acceptable for a handful of families, wrong for 40.

**B. Variants (approved and built in phase 2).** `satbank/serving.py` VARIANTS maps a parent template to its
scenario siblings with a share each (and REPLACED, task 5's always-swap map). Two edits in `server/practice.py`:

1. `catalogue()` leaves variants out of `by_topic`, so pools, mixes, type lists and `pool_counts` are unchanged.
2. `Builder.draw(parent)` walks to a variant with probability `p` (by crc32(learner, parent, cursor), so it is
   deterministic per learner), and only when the variant can make every (tier, format) the parent can
   (`abilities()`; the checker asserts it). The card keeps `card.key` = the variant, so seen pairs, attempts,
   mistakes, reviews and exact replays all name the template that made the item; `keep()` must also clear the
   parent's stash entry (and `drill._slot_card`'s `b.stash.pop(card.key)` likewise).

Every path (modules, papers, twins, custom tests, practice, repairs) draws through `Builder.draw`, so one change
covers them. Task 2's module-2 avoid must compare by family, or a module-1 variant would let its parent back in.
Start with `p = 0.6` for families whose parent shows 8 or fewer actors; measure with `scenario_measure.py`; the lead
or laptop decides the value. B needs `test_flow` and the laptop's deploy; if it is not approved before launch,
ship A for the top 15 families only and B after.

### Splitting the writing

Phase order and agents (m2 discipline: writer, then a fresh reviewer, then the lead's checks; at most 20 agents):

0. **Lead, before any writer (about 1.5 h).** Create `satbank/scenarios/` with the schema, `units.py`,
   `plausible.py` (outer bounds for every kind the 14 structures need), `names.py`, `check.py`, `render.py`, and 3
   worked cases per structure. Run the checker on them.
1. **Case writers, 10 in parallel, about 100 cases each** (one structure module each, so no shared file):

   | batch | structure(s) | cases |
   |---|---|---|
   | W1 | initial_rate | 110 |
   | W2 | rate 60 + convert 40 | 100 |
   | W3 | percent | 100 |
   | W4 | two_item | 100 |
   | W5 | budget | 90 |
   | W6 | exponential | 90 |
   | W7 | ratio_mix 60 + motion 20 + triangle 20 | 100 |
   | W8 | survey | 100 |
   | W9 | data_set 60 + scatter 40 | 100 |
   | W10 | shape | 100 |
   | | **total** | **990** |

   Each writer reads this note, TOPIC-GUIDE.md (closest/nearest and money guard), REPORT.md's m2 lessons and the
   official items whose shapes the structure serves (`material/transcripts`, `material/bluebook/transcript.json`;
   SAT only), spreads cases over at least 12 domains, and runs `python -m satbank.scenarios.check --structure S`
   until clean.
2. **Case reviewers, one fresh agent per batch.** Renders every case at its range corners (`render.py`), reads all
   of them, and checks: is each range what that actor really sees (a car at 15 to 75 mph, a hand-made quilt square
   at 6 to 18 inches, a phone plan at $15 to $90 a month); units and plurals; SAT voice and no whimsy; no brand,
   no real person, no sensitive topic; a fresh scene against the bank's crowded ones (school, farm, garden). Fixes
   small things, sends big ones back.
3. **Template writers, one per topic cluster (6 to 8 agents)**, each writing scenario siblings for its targets from
   the list above, in topic dirs only, under the m2 contract.
4. **Template reviewers, one fresh agent per topic** (the m2 REVIEWER.md list, plus: the case's numbers survive the
   template's own arithmetic, e.g. no "2.5 tickets" after a division).
5. **Blind solve, one fresh agent per topic** that sees only rendered items (stem, figure, options; no key, no
   reasons): 40 items per new template, 20 at random seeds and 20 at range corners. It solves each and flags "two
   answers", "no answer", "not answerable from the page" and "a number a student would find odd". Every
   disagreement with the key is resolved before the topic counts; report the agreement rate before fixes.
6. **Lead:** `check --topic <slug>` (full) and `status --topic <slug>` per topic, `scenario_measure.py` before and
   after, then the serving change and `test_flow` on the final tree.

Time: steps 0 to 6 are about 10 to 12 hours of wall time with the agents in parallel. Against the Tue Dec 8 18:00
deadline that is tight; the fallback is cases plus siblings for the top 15 families with serving option A.

### 3.7 Automated realism checks (`satbank/scenarios/check.py`)

1. **Schema:** unique ids, known structure and domain, every role of the contract present, every text slot present,
   placeholders exactly the roles, no stray brace; `model` ids exist in the SAT transcripts; frozen digests unchanged.
2. **Ranges:** `lo < hi`, step divides the span, every value representable; each `Qty` inside its kind's outer
   bounds in `plausible.py`; derived values at every range corner (the structure's own formula: end amount, total
   cost, time to empty, final population) inside `limits`: no negative remaining amount, no tank past capacity, no
   share over 100%, no trip longer than a day at walking speed, no price per item above the total.
3. **Units and the "1 feet" family:** every unit in `units.py`; every quantity printed through `qty()`; a regex scan
   of rendered setups at every grid value including 1 and 1.5 for a plural after 1 ("1 feet", "1 hours") and a
   singular after anything else ("3 foot"); a or an before a printed number by how it is read ("an 8-foot", "an
   11-year").
4. **Money:** amounts at whole cents; rate times count lands on whole cents; any template that rounds or prints
   money uses `values.unambiguous()` (the closest/nearest and money guard); no half-cent.
5. **Wording:** no em dash, no double space, sentences end in . or ?, first word capitalised, no "pi" as a word in a
   phrase that can reach an option, no brand or real-person blocklist hit, names only from `names.py`, no variable
   letter that is also an English word in the sentence ("a", "I").
6. **Diversity:** per structure at least 60 distinct actors per 100 cases, no domain above 15% and no actor above
   3%; near-duplicate setups (word overlap above 0.7) flagged; crowded actors (the bank's top 10 today) capped.
7. **Not an official stem:** no rendered setup shares a sentence with `material/transcripts` or the Bluebook
   transcript (similarity above 0.8 fails), so no scenario draw is ever `pinned()`.

The m2 lessons each map to a check: unrealistic numbers (2, plus the reviewers' range read), units and "1 feet"
(3), the closest/nearest and money guard (4), giveaway options and two correct answers (the template contract and
the blind solve), labels a teacher would use (the template reviewer).
