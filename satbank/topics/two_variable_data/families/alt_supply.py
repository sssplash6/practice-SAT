"""New wording for the linear-model grid-in (math wave m1, item A).

A sibling of `supply.model_prediction`: substitute one value into a stated
linear model. The same three named wrong answers, in situations where the
slope and the intercept each mean something, with numbers drawn from ranges
that situation could really produce.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, Mis, gridin_mistakes

__all__ = ["model_prediction_alt1"]

# s: the slope's range (lo, hi, step); b: the intercept's; x: the asked value's.
PREDICT_ALT = [
    dict(stem="A plumber charges a fixed fee plus an hourly rate. The total charge C, in "
              "dollars, for a job that takes h hours is given by C = {s}h + {b}. What is "
              "the total charge, in dollars, for a job that takes {x} hours?",
         var="h", s=(60, 95, 5), b=(40, 120, 10), x=(2, 8, 1)),
    dict(stem="The height h, in centimeters, of a sunflower t weeks after it was "
              "transplanted into a garden is modeled by h = {s}t + {b}. According to the "
              "model, what is the height, in centimeters, of the sunflower {x} weeks after "
              "it was transplanted?",
         var="t", s=(8, 15, 1), b=(5, 20, 1), x=(3, 10, 1)),
    dict(stem="A train is {b} miles from a city when it begins traveling directly away "
              "from the city at a constant speed. The equation d = {s}t + {b} gives the "
              "train's distance d, in miles, from the city t hours later. How far, in "
              "miles, is the train from the city after {x} hours?",
         var="t", s=(40, 75, 5), b=(10, 40, 5), x=(2, 6, 1)),
    dict(stem="The number of members n of a library's reading club m months after the "
              "club started is modeled by n = {s}m + {b}. How many members does the model "
              "predict the club will have {x} months after it started?",
         var="m", s=(2, 6, 1), b=(8, 20, 1), x=(6, 15, 1)),
    dict(stem="A phone plan charges a flat monthly fee plus a charge for each gigabyte of "
              "data used. The monthly cost c, in dollars, for g gigabytes of data is "
              "c = {s}g + {b}. What is the monthly cost, in dollars, for a month in which "
              "{x} gigabytes of data are used?",
         var="g", s=(3, 9, 1), b=(20, 45, 5), x=(2, 12, 1)),
    dict(stem="On a ranch, the weight w, in pounds, of a calf d days after it was born is "
              "modeled by w = {s}d + {b}. What weight, in pounds, does the model predict "
              "for the calf {x} days after it was born?",
         var="d", s=(2, 3, 1), b=(60, 90, 5), x=(20, 60, 1)),
    dict(stem="A school's art club is selling handmade cards to raise money. The total "
              "amount A, in dollars, the club has raised after selling c cards is modeled "
              "by A = {s}c + {b}, which includes a donation the club received before the "
              "sale began. How many dollars will the club have raised after selling {x} "
              "cards?",
         var="c", s=(2, 6, 1), b=(20, 60, 5), x=(15, 50, 1)),
    dict(stem="In a chemistry lab, the temperature T, in degrees Celsius (°C), of a "
              "solution m minutes after a heater is switched on is modeled by "
              "T = {s}m + {b}. What temperature, in °C, does the model predict {x} minutes "
              "after the heater is switched on?",
         var="m", s=(2, 5, 1), b=(18, 25, 1), x=(5, 15, 1)),
]


def _draw(rng, r):
    lo, hi, step = r
    return rng.randrange(lo, hi + 1, step)


def model_prediction_alt1(rng: random.Random, seed: int, *, ctx=None, slope=None,
                          intercept=None, x=None) -> Item:
    d = PREDICT_ALT[rng.randrange(len(PREDICT_ALT))] if ctx is None else PREDICT_ALT[ctx]
    slope = _draw(rng, d["s"]) if slope is None else slope
    intercept = _draw(rng, d["b"]) if intercept is None else intercept
    x = _draw(rng, d["x"]) if x is None else x
    key = E(slope * x + intercept)
    v = d["var"]
    return Item(
        "tvdata.model_prediction_grid_alt1", "linear model predictions", "medium", seed,
        d["stem"].format(s=slope, b=intercept, x=x),
        "spr", key, key.gridin(),
        f"Substitute {v} = {x}: {slope}({x}) + {intercept} = {slope * x + intercept}.",
        params={"kind": "tvdata_supply_predict_alt1", "slope": slope,
                "intercept": intercept, "x": x},
        spr_mistakes=gridin_mistakes(key, [
            Mis("used only the slope times x and omitted the intercept", E(slope * x)),
            Mis("added x to the intercept without multiplying by the slope", E(x + intercept)),
            Mis("multiplied x by the sum of slope and intercept", E(x * (slope + intercept))),
        ]),
    )
