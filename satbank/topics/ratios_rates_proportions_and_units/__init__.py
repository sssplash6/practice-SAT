"""Problem-Solving and Data Analysis -> Ratios, Rates, Proportional
Relationships, and Units.

Fifty-seven official items collapse to twenty-two templates in three families:
the ratio itself (`ratios`), a quantity per unit of another (`rates`), and a
measure carried from one unit to another (`units`).

One mistake runs through the whole topic, and it is the reason the family
lines fall where they do: the inverted rate. A student who divides where the
factor multiplies gets 22,032 yards out of 612 inches, 324 meters a second
out of 90 kilometers an hour, and $98,000 out of 7,500 pesos -- and College
Board prints exactly those numbers as options. So every template that applies
a factor carries the inversion as a named option, and no rationale in this
package names a conversion factor without also saying which way it goes.

The second mistake is the additive one: comparing two rows of a proportional
table by subtracting rather than by multiplying. It is what makes 36 and 28
the wrong answers beside 160, and what makes "3 ounces more than the first
batch" the wrong answer beside "1.5 times as much".
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import ratios as R
from .families import rates as T
from .families import units as U
from .families import variety as V
from .families import kinds as K
from .families import depth as M2
from .families import traps as X
from .families import scenario_t8 as SC8
from .families import scenario_w2 as SW2
from .families import scenario_w3 as SW3
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "rr.partner": R.partner,
    "rr.equivalent": R.equivalent,
    "rr.table_constant": R.table_constant,
    "rr.simplify": R.simplify,
    "rr.similar_rect": R.similar_rect,
    "rr.dimension_shift": R.dimension_shift,
    "rr.mix_statement": R.mix_statement,
    "rr.expression": R.expression,
    "rr.multiple": R.multiple,
    "rr.chain_unknown": R.chain_unknown,
    "rr.repeated_factor": R.repeated_factor,
    "rr.unit_rate": T.unit_rate,
    "rr.rate_convert": T.rate_convert,
    "rr.rate_product": T.rate_product,
    "rr.gap": T.gap,
    "rr.growth_table": T.growth_table,
    "rr.table_unit_price": T.table_unit_price,
    "rr.exchange_fee": T.exchange_fee,
    "rr.convert": U.convert,
    "rr.convert_chain": U.convert_chain,
    "rr.pop_density": U.pop_density,
    "rr.cube_density": U.cube_density,
    # math wave m1: second wordings and easy variants (families/variety.py)
    "rr.table_constant_alt1": V.table_constant_alt1,
    "rr.dimension_shift_alt1": V.dimension_shift_alt1,
    "rr.multiple_alt1": V.multiple_alt1,
    "rr.table_unit_price_alt1": V.table_unit_price_alt1,
    "rr.growth_table_alt1": V.growth_table_alt1,
    "rr.cube_density_alt1": V.cube_density_alt1,
    "rr.equivalent_easy1": V.equivalent_easy1,
    "rr.cube_density_easy1": V.cube_density_easy1,
    # math wave m1, item C2: Bluebook shapes (families/kinds.py)
    "rr.partner_alt1": K.partner_alt1,
    "rr.convert_alt1": K.convert_alt1,
    "rr.area_convert": K.area_convert,
    "rr.ratio_expression": K.ratio_expression,
    "rr.rate_expression": K.rate_expression,
    "rr.coverage_equation": K.coverage_equation,
    "rr.accel_convert": K.accel_convert,
    "rr.pop_density_easy1": K.pop_density_easy1,
    "rr.part_rate": K.part_rate,
    # math wave m2: wording variety and hard depth (families/depth.py)
    "rr.accel_convert_alt1": M2.accel_convert_alt1,
    "rr.rate_expression_alt1": M2.rate_expression_alt1,
    "rr.coverage_equation_alt1": M2.coverage_equation_alt1,
    "rr.rate_expression_hard1": M2.rate_expression_hard1,
    "rr.coverage_equation_hard1": M2.coverage_equation_hard1,
    "rr.volume_cost": M2.volume_cost,
    "rr.density_convert": M2.density_convert,
    "rr.scale_area": M2.scale_area,
    "rr.ratio_difference": M2.ratio_difference,
    # meeting 2026-12-07, task 5: corrected siblings that replace a parent in
    # serving (satbank/serving.py REPLACED; families/traps.py)
    "rr.exchange_fee_alt1": X.exchange_fee_alt1,
    "rr.rate_product_alt1": X.rate_product_alt1,
    "rr.cube_density_alt2": X.cube_density_alt2,
    "rr.cube_density_easy1_alt1": X.cube_density_easy1_alt1,
    "rr.area_convert_alt1": X.area_convert_alt1,
    "rr.part_rate_alt1": X.part_rate_alt1,
    "rr.chain_unknown_alt1": X.chain_unknown_alt1,
    "rr.repeated_factor_alt1": X.repeated_factor_alt1,
    "rr.convert_chain_alt1": X.convert_chain_alt1,
    # meeting 2026-12-07, task 3 group T8: scenario siblings that serve in a share
    # of the parent's draws (satbank/serving.py VARIANTS; families/scenario_t8.py)
    "rr.rate_expression_alt2": SC8.rate_expression_alt2,
    "rr.coverage_equation_alt2": SC8.coverage_equation_alt2,
    "rr.rate_convert_alt1": SC8.rate_convert_alt1,
    # task 3 wave 2: scenario sibling (families/scenario_w2.py)
    # "rr.rate_product_alt2": SW2.rate_product_alt2,  # lead 2026-12-07: unregistered with its VARIANTS line (long_run frame is medium work in a hard slot)
    # task 3 wave 3, group W3d: scenario siblings (VARIANTS; families/scenario_w3.py)
    "rr.convert_alt2": SW3.convert_alt2,
    "rr.pop_density_alt1": SW3.pop_density_alt1,
}

TOPIC = Topic(
    slug="ratios_rates_proportions_and_units",
    name="Ratios, Rates, Proportional Relationships, and Units",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
