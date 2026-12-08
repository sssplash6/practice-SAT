"""convert: one measurement converted to another unit of the same dimension (length, area, volume, mass, speed).

Roles:  amount  Qty   the measurement, in its own unit
Extra:  to_unit       the unit asked for (units.py, same dimension as amount's unit)
Text:   setup   the measurement in a sentence, with {amount}: "A hiking trail is {amount} long."
        what    the noun phrase the question asks about: "the length of the trail"
Derived: the converted amount at both ends of the range; inside limits["converted"] if given.
Templates: lin.affine_conversion (no: affine), rr.convert, rr.rate_convert, rr.density_convert.
"""
from .. import Case, Contract, Qty
from ..units import convert as conv


def derive(case, v):
    return {"converted": conv(v["amount"], case.roles["amount"].unit, case.extra["to_unit"])}


CONTRACT = Contract("convert", "cv", ("amount",), ("setup", "what"), derive=derive, doc=__doc__)

CASES = [
    Case("cv.trail.length", "s1", "convert", "sport", "a park ranger", "measures a hiking trail",
         roles={"amount": Qty("length", "mile", "1.5", 12, "0.5", kind="length.trail")},
         text={"setup": "A hiking trail in a state park is {amount} long.", "what": "the length of the trail"},
         extra={"to_unit": "foot"}, model=("ratios_rates_proportions_and_units/1.8",),
         note="day-hike trails run 1 to 15 miles"),
    Case("cv.aquarium.volume", "s1", "convert", "home", "a pet store", "fills a home aquarium",
         roles={"amount": Qty("volume", "gallon", 10, 75, 5, kind="volume.tank")},
         text={"setup": "A home aquarium holds {amount} of water.", "what": "the volume of water the aquarium holds"},
         extra={"to_unit": "quart"}, model=("ratios_rates_proportions_and_units/1.13",),
         note="home aquariums hold 5 to 125 gallons"),
    Case("cv.produce_crate.mass", "s1", "convert", "agriculture", "an orchard", "packs apples into crates",
         roles={"amount": Qty("mass", "pound", 20, 45, 1, kind="mass.produce")},
         text={"setup": "A crate of apples packed at an orchard weighs {amount}.", "what": "the weight of the crate"},
         extra={"to_unit": "ounce"}, model=("ratios_rates_proportions_and_units/1.20",),
         note="a standard apple box holds about 40 pounds"),
]
