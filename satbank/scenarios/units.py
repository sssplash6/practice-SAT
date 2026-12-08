"""Units, and printing a number with its unit the way an SAT page does.

Every quantity a scenario prints goes through `qty()`, so "1 feet", "3 foot" and "$4.5" cannot be written by
hand. A unit is (singular, plural, dimension, size in the dimension's base unit). The sizes are the conversions
the SAT itself states (1 mile = 5,280 feet, 1 inch = 2.54 centimeters, 1 pound = 16 ounces ...), as exact
fractions, so a conversion item computes them exactly.

Add a unit here (lead only) rather than spelling one in a case; check.py rejects a unit it does not know.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F

__all__ = ["Unit", "UNITS", "unit", "number", "qty", "word", "convert", "an"]


@dataclass(frozen=True)
class Unit:
    one: str
    many: str
    dim: str            # length, area, volume, mass, time, money, count, percent, temperature, speed, energy ...
    size: F = F(1)      # in the dimension's base unit (meter, square meter, liter, gram, second, dollar)
    money: bool = False


def _u(one, many, dim, size=1, money=False):
    return Unit(one, many, dim, F(size), money)


IN = F(254, 10000)           # 1 inch = 2.54 cm exactly
FT = 12 * IN
YD = 3 * FT
MI = 5280 * FT
LB = F(45359237, 100000)     # grams
GAL = F(3785411784, 10 ** 9)  # liters

UNITS: dict[str, Unit] = {
    # money and counts
    "dollar": _u("dollar", "dollars", "money", 1, True),
    "cent": _u("cent", "cents", "money", F(1, 100)),
    "percent": _u("percent", "percent", "percent"),
    "count": _u("", "", "count"),
    # length
    "millimeter": _u("millimeter", "millimeters", "length", F(1, 1000)),
    "centimeter": _u("centimeter", "centimeters", "length", F(1, 100)),
    "meter": _u("meter", "meters", "length"),
    "kilometer": _u("kilometer", "kilometers", "length", 1000),
    "inch": _u("inch", "inches", "length", IN),
    "foot": _u("foot", "feet", "length", FT),
    "yard": _u("yard", "yards", "length", YD),
    "mile": _u("mile", "miles", "length", MI),
    # area
    "square centimeter": _u("square centimeter", "square centimeters", "area", F(1, 10000)),
    "square meter": _u("square meter", "square meters", "area"),
    "square kilometer": _u("square kilometer", "square kilometers", "area", 10 ** 6),
    "square inch": _u("square inch", "square inches", "area", IN * IN),
    "square foot": _u("square foot", "square feet", "area", FT * FT),
    "square yard": _u("square yard", "square yards", "area", YD * YD),
    "square mile": _u("square mile", "square miles", "area", MI * MI),
    "acre": _u("acre", "acres", "area", 43560 * FT * FT),
    "hectare": _u("hectare", "hectares", "area", 10000),
    # volume and capacity
    "milliliter": _u("milliliter", "milliliters", "volume", F(1, 1000)),
    "liter": _u("liter", "liters", "volume"),
    "cubic centimeter": _u("cubic centimeter", "cubic centimeters", "volume", F(1, 1000)),
    "cubic meter": _u("cubic meter", "cubic meters", "volume", 1000),
    "cubic inch": _u("cubic inch", "cubic inches", "volume", IN ** 3 * 1000),
    "cubic foot": _u("cubic foot", "cubic feet", "volume", FT ** 3 * 1000),
    "cubic yard": _u("cubic yard", "cubic yards", "volume", YD ** 3 * 1000),
    "fluid ounce": _u("fluid ounce", "fluid ounces", "volume", GAL / 128),
    "cup": _u("cup", "cups", "volume", GAL / 16),
    "pint": _u("pint", "pints", "volume", GAL / 8),
    "quart": _u("quart", "quarts", "volume", GAL / 4),
    "gallon": _u("gallon", "gallons", "volume", GAL),
    # mass
    "milligram": _u("milligram", "milligrams", "mass", F(1, 1000)),
    "gram": _u("gram", "grams", "mass"),
    "kilogram": _u("kilogram", "kilograms", "mass", 1000),
    "metric ton": _u("metric ton", "metric tons", "mass", 10 ** 6),
    "ounce": _u("ounce", "ounces", "mass", LB / 16),
    "pound": _u("pound", "pounds", "mass", LB),
    "ton": _u("ton", "tons", "mass", 2000 * LB),
    # time
    "second": _u("second", "seconds", "time"),
    "minute": _u("minute", "minutes", "time", 60),
    "hour": _u("hour", "hours", "time", 3600),
    "day": _u("day", "days", "time", 86400),
    "week": _u("week", "weeks", "time", 7 * 86400),
    "month": _u("month", "months", "time_cal"),
    "year": _u("year", "years", "time_cal", 12),
    # rates printed as their own unit
    "mile per hour": _u("mile per hour", "miles per hour", "speed", MI / 3600),
    "kilometer per hour": _u("kilometer per hour", "kilometers per hour", "speed", F(1000, 3600)),
    "meter per second": _u("meter per second", "meters per second", "speed"),
    "foot per second": _u("foot per second", "feet per second", "speed", FT),
    # temperature (no conversion by size: an affine relation, the template states it)
    "degree Fahrenheit": _u("degree Fahrenheit", "degrees Fahrenheit", "temperature"),
    "degree Celsius": _u("degree Celsius", "degrees Celsius", "temperature"),
    "degree": _u("degree", "degrees", "angle"),
    # energy and other
    "calorie": _u("calorie", "calories", "energy"),
    "kilowatt-hour": _u("kilowatt-hour", "kilowatt-hours", "energy_kwh"),
    "gigabyte": _u("gigabyte", "gigabytes", "data", 1000),
    "megabyte": _u("megabyte", "megabytes", "data", 1),
}


def unit(name: str) -> Unit:
    try:
        return UNITS[name]
    except KeyError:
        raise KeyError(f"unknown unit {name!r}: add it to satbank/scenarios/units.py") from None


def number(v, places: int | None = None) -> str:
    """12, 1,250, 3.5, 0.75, 2,056.72: commas from four digits, no trailing zeros unless places is given."""
    v = F(v)
    neg = v < 0
    v = abs(v)
    if places is None:
        places = 0
        while (v * 10 ** places).denominator != 1:
            places += 1
            if places > 6:
                raise ValueError(f"{v} does not terminate within 6 decimal places")
    scaled = round(v * 10 ** places)
    whole, frac = divmod(scaled, 10 ** places)
    text = f"{whole:,}" + (f".{frac:0{places}d}" if places else "")
    return ("−" if neg else "") + text


def money(v) -> str:
    """$12, $3.50, $1,250: whole dollars bare, anything else to the cent. Refuses a fraction of a cent."""
    v = F(v)
    if (v * 100).denominator != 1:
        raise ValueError(f"{v} dollars is not a whole number of cents")
    return "$" + number(v, 0 if v.denominator == 1 else 2)


def word(v, name: str) -> str:
    """The unit's singular after exactly 1, its plural after anything else (0, 0.5, 1.5, 2)."""
    u = unit(name)
    return u.one if F(v) == 1 else u.many


def qty(v, name: str, places: int | None = None) -> str:
    """A printed quantity: '$3.50', '15%', '1 foot', '2.5 feet', '1,200 square meters'."""
    u = unit(name)
    if u.money and name == "dollar":
        return money(v)
    if name == "percent":
        return number(v, places) + "%"
    if name == "count":
        return number(v, places)
    return f"{number(v, places)} {word(v, name)}"


def convert(v, src: str, dst: str) -> F:
    """v in src as an exact number of dst (same dimension only)."""
    a, b = unit(src), unit(dst)
    if a.dim != b.dim or a.dim in ("temperature", "percent", "count", "angle"):
        raise ValueError(f"cannot convert {src} to {dst}")
    return F(v) * a.size / b.size


def an(text: str) -> str:
    """'a' or 'an' before a printed word or number, by how it is read aloud (an 8-foot, an 11-year, an hour)."""
    t = text.lstrip("$").replace(",", "")
    if t[:1].isdigit():
        digits = t.split(".")[0]
        lead = digits.lstrip("0") or "0"
        if lead[0] == "8" or (len(lead) % 3 == 2 and lead[:2] in ("11", "18")):
            return "an"
        return "a"
    low = t.lower()
    if low.startswith(("hour", "honest", "honor", "heir")):
        return "an"
    if low.startswith(("uni", "use", "usu", "eu", "one")):
        return "a"
    return "an" if low[:1] in "aeiou" else "a"
