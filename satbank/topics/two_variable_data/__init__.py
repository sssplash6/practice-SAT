"""Problem-Solving and Data Analysis -> Two-Variable Data: Models and Scatterplots.

Eighteen templates over the 39 official items. Almost every item is a question
about a picture, so the picture is the thing that has to be right:
`plot.chart_scatter` and its two siblings draw to a stated window with stated
gridlines -- this topic wrote that layer and it now lives in the core --
`common.fit_scatter` builds the scatter so that the drawn line really is its
least-squares line, and `option_check.py` reads both back out of the finished
SVG and refits.

The two guards that decide whether a chart item is answerable at all live in
`common.py`. `separated` refuses a draw whose options are closer together than
the chart's own gridlines; `closest_guard` refuses one whose true value does
not clearly pick a single printed answer.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import describe as D
from .families import fit as F
from .families import models as M
from .families import read as R
from .families import supply as U
from .families import alt_describe as AD
from .families import alt_fit as AF
from .families import alt_models as AM
from .families import alt_read as AR
from .families import alt_supply as AU
from .families import extra as X
from .families import m2 as M2
from .families import scenario as SC
from .families import scenario2 as SC2
from .families import scenario_w3 as SC3
from .families import fixes_t5 as T5
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "tvdata.table_slope_grid": U.table_slope,
    "tvdata.model_prediction_grid": U.model_prediction,
    "tvdata.residual_grid": U.residual,
    "tvdata.point_read": R.point_read,
    "tvdata.interval_change": R.interval_change,
    "tvdata.series_extreme": R.series_extreme,
    "tvdata.curve_read": R.curve_read,
    "tvdata.rate_of_change": R.rate_of_change,
    "tvdata.predict_from_line": F.predict_from_line,
    "tvdata.fit_slope": F.fit_slope,
    "tvdata.fit_equation": F.fit_equation,
    "tvdata.residual": F.residual,
    "tvdata.slope_scaled": F.slope_scaled,
    "tvdata.association": D.association,
    "tvdata.interpret_slope": D.interpret_slope,
    "tvdata.model_type": D.model_type,
    "tvdata.graph_statement": D.graph_statement,
    "tvdata.best_model": M.best_model,
    "tvdata.growth_compare": M.growth_compare,
    "tvdata.invest_compare": M.invest_compare,
    "tvdata.nonlinear_table": M.nonlinear_table,
    # math wave m1: new wording, same mathematics (families/alt_*.py)
    "tvdata.model_prediction_grid_alt1": AU.model_prediction_alt1,
    "tvdata.interval_change_alt1": AR.interval_change_alt1,
    "tvdata.series_extreme_alt1": AR.series_extreme_alt1,
    "tvdata.curve_read_alt1": AR.curve_read_alt1,
    "tvdata.rate_of_change_alt1": AR.rate_of_change_alt1,
    "tvdata.fit_slope_alt1": AF.fit_slope_alt1,
    "tvdata.residual_alt1": AF.residual_alt1,
    "tvdata.slope_scaled_alt1": AF.slope_scaled_alt1,
    "tvdata.association_alt1": AD.association_alt1,
    "tvdata.interpret_slope_alt1": AD.interpret_slope_alt1,
    "tvdata.graph_statement_alt1": AD.graph_statement_alt1,
    "tvdata.best_model_alt1": AM.best_model_alt1,
    "tvdata.invest_compare_alt1": AM.invest_compare_alt1,
    # math wave m1, C2: siblings and new kinds for the Bluebook practice tests
    "tvdata.fit_equation_alt1": AF.fit_equation_alt1,
    "tvdata.predict_from_line_alt1": AF.predict_from_line_alt1,
    "tvdata.model_type_alt1": AD.model_type_alt1,
    "tvdata.above_line": X.above_line,
    "tvdata.scaled_fit": X.scaled_fit,
    # math wave m2: new wording for fit_equation_alt1, and hard practice in depth
    "tvdata.fit_equation_alt1_alt1": M2.fit_equation_alt1_alt1,
    "tvdata.fit_equation_alt1_hard1": M2.fit_equation_alt1_hard1,
    "tvdata.best_model_hard1": M2.best_model_hard1,
    "tvdata.fit_slope_hard1": M2.fit_slope_hard1,
    "tvdata.nonlinear_table_hard1": M2.nonlinear_table_hard1,
    "tvdata.interpret_slope_hard1": M2.interpret_slope_hard1,
    "tvdata.shifted_fit": M2.shifted_fit,
    # meeting 2026-12-07, task 5: a corrected sibling that serves in its parent's
    # place (satbank/serving.py REPLACED)
    "tvdata.predict_from_line_alt2": F.predict_from_line_alt2,
    # meeting 2026-12-07, task 3: scenario-driven siblings, situations from
    # satbank/scenarios (families/scenario.py; served through satbank/serving.py VARIANTS)
    "tvdata.interpret_slope_alt2": SC.interpret_slope_alt2,
    "tvdata.fit_slope_alt2": SC.fit_slope_alt2,
    "tvdata.best_model_alt2": SC.best_model_alt2,
    "tvdata.fit_equation_alt1_alt2": SC.fit_equation_alt1_alt2,
    "tvdata.association_alt2": SC.association_alt2,
    "tvdata.predict_from_line_alt3": SC.predict_from_line_alt3,
    # wave 2 (spec/meeting-2026-12-07/scenarios/WAVE2.md, families/scenario2.py)
    "tvdata.residual_alt2": SC2.residual_alt2,
    "tvdata.above_line_alt1": SC2.above_line_alt1,
    "tvdata.fit_equation_alt2": SC2.fit_equation_alt2,
    # wave 3 (spec/meeting-2026-12-07/scenarios/WAVE3.md, families/scenario_w3.py)
    "tvdata.scaled_fit_alt1": SC3.scaled_fit_alt1,
    "tvdata.graph_statement_alt2": SC3.graph_statement_alt2,
    # meeting 2026-12-07, task 5: corrected siblings that serve in their parents' place, the peak never on the
    # start of "the last N minutes" (families/fixes_t5.py; satbank/serving.py REPLACED)
    "tvdata.graph_statement_alt3": T5.graph_statement_alt3,
    "tvdata.graph_statement_alt4": T5.graph_statement_alt4,
}

TOPIC = Topic(
    slug="two_variable_data",
    name="Two-Variable Data: Models and Scatterplots",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
