"""The One-Variable Data items of the Bluebook practice tests 4 to 11 (math wave m1).

Encoded the way `sources.py` encodes the official set: each record drives a
template with the item's own numbers, and the check compares the engine's answer
with the transcript in `material/bluebook/transcript.json`. No answer is written
here. Where an item's data are printed only in a chart, the chart is drawn again
from the counts the transcriber read off it.
"""

from __future__ import annotations

from ...topic import S, Source
from .families.basic import BAR_CONTEXTS, bar_read, list_stat
from .families.compare import new_data_set
from .families.easy import freq_stat_easy1, new_data_set_easy1
from .families.kinds import (append_compare, dot_pair, grouped_median, hist_mean_gap,
                             line_read, table_gap)
from .families.means import mean_totals

BAR = {c["xlabel"]: c for c in BAR_CONTEXTS}
DOT_VALUES = ("values", "samples", "sample", "samples")

ALL: list[Source] = [
    S("t4.m1.1", lambda r: bar_read(r, 0, values=[29, 31, 39, 43, 48], ask="value",
                                    target=2, context=BAR["Activity"],
                                    only=("bar_4", "top", "bar_0"))),
    S("t4.m2.24", lambda r: new_data_set(
        r, 0, mode="shift", c=56, context=DOT_VALUES,
        values=[22] * 5 + [23] * 4 + [24] * 3 + [25] * 2 + [26],
        intro="The dot plot represents the 15 values in data set A. Data set B is "
              "created by adding 56 to each of the values in data set A.",
        ask_phrase="Which of the following correctly compares the medians and the "
                   "ranges of data sets A and B?")),
    S("t5.m1.7", lambda r: list_stat(r, 0, values=[23, 27, 27, 32, 35, 36, 52],
                                     stat="range", presentation="list",
                                     frame="count_shown", fmt="spr")),
    S("t5.m2.15", lambda r: append_compare(r, 0, show="table",
                                           values=[149, 144, 148, 136, 139], x=121,
                                           frame=0)),
    S("t6.m1.19", lambda r: grouped_median(r, 0, start=2, width=6,
                                           counts=[2, 4, 2, 7, 2], options=[2, 9, 15, 21],
                                           frame=0)),
    S("t6.m2.15", lambda r: list_stat(r, 0, values=[4, 10, 18, 4, 4, 5, 6, 5],
                                      stat="median", presentation="list",
                                      frame="data_shown", fmt="mcq",
                                      only=("mode", "mean", "range"))),
    S("t7.m1.5", lambda r: new_data_set_easy1(
        r, 0, counts={0: 6, 8: 1, 9: 2, 11: 4, 16: 1, 23: 1}, ask="exactly", v=0,
        presentation="bars", xlabel="Charge (kWh)", ylabel="Number of days",
        intro="The bar graph summarizes the charge, in kilowatt-hours (kWh), a battery "
              "received each day for 15 days.",
        ask_phrase="For how many of these 15 days did the battery receive a charge of "
                   "0 kWh?",
        wrongs=["next", "tallest_other", "total"])),
    S("t8.m1.23", lambda r: append_compare(r, 0, show="freq",
                                           values=[13, 14, 15, 16, 17, 18, 19, 20],
                                           freqs=[12, 8, 5, 7, 9, 10, 13, 7], x=39,
                                           frame=0)),
    S("t8.m2.2", lambda r: table_gap(
        r, 0, rows=[("Warehouse store", "warehouse stores"),
                    ("Department store", "department stores"),
                    ("Supermarket", "supermarkets")],
        values=[365, 213, 130], a=0, b=2,
        intro="For a certain region, the table shows the average number of store "
              "employees in 2016 by type of store.",
        corner="Type of store", head="Average number of employees",
        ask_phrase="Based on the table, how much greater was the average number of "
                   "store employees in warehouse stores than in supermarkets?",
        wrongs=["1_minus_b", "a_minus_1", "sum"])),
    S("t8.m2.19", lambda r: dot_pair(r, 0, ask="one_two", start_a=10,
                                     counts_a=[1, 4, 2, 3, 2, 4, 1], start_b=10,
                                     counts_b=[2, 4, 2, 1, 2, 4, 2], frame=0)),
    S("t9.m1.6", lambda r: list_stat(r, 0, values=[6, 10, 13, 2, 15, 22, 10, 4, 4, 4],
                                     stat="mean", presentation="list",
                                     frame="list_intro", fmt="spr")),
    S("t9.m1.14", lambda r: freq_stat_easy1(
        r, 0, values=[6, 7, 8, 9, 10, 11, 12, 13, 14], freqs=[3, 3, 8, 8, 9, 11, 9, 0, 6],
        ask="max", fmt="spr", head="Data value",
        intro="The frequency table summarizes the 57 data values in a data set.",
        ask_phrase="What is the maximum data value in the data set?")),
    S("t9.m2.17", lambda r: dot_pair(r, 0, ask="sd", start_a=1,
                                     counts_a=[1, 1, 3, 4, 5, 6, 7], start_b=14,
                                     counts_b=[1, 1, 3, 4, 5, 6, 7], frame=0)),
    S("t10.m1.1", lambda r: line_read(r, 0, years=list(range(2010, 2020)),
                                      values=[12, 12, 12, 8, 4, 9, 10, 10, 11, 11],
                                      ask="least", frame=0,
                                      wrongs=["before", "after", "first"])),
    S("t10.m2.6", lambda r: list_stat(r, 0, values=[73, 74, 75, 77, 79, 82, 84, 85, 91],
                                      stat="median", presentation="list",
                                      frame="data_shown", fmt="spr")),
    S("t10.m2.26", lambda r: hist_mean_gap(r, 0, ask="smallest", start=10, width=10,
                                           counts_a=[0, 3, 4, 7, 9],
                                           counts_b=[3, 4, 7, 9, 0], frame=0)),
    S("t11.m1.22", lambda r: mean_totals(
        r, 0, mode="combined", n1=240, n2=120, m1=88, m2=94, fmt="mcq",
        context=("gray seals", "lengths", "inches"),
        intro="A scientist measured the lengths of 240 gray seals from Muskeget Island "
              "and 120 gray seals from Sable Island. The scientist determined that the "
              "mean length of the 240 gray seals from Muskeget Island was 88 inches and "
              "the mean length of the 120 gray seals from Sable Island was 94 inches.",
        ask_phrase="What was the mean length of all 360 gray seals the scientist "
                   "measured for this study?")),
    S("t11.m2.2", lambda r: new_data_set_easy1(
        r, 0, counts={16: 6, 17: 4, 18: 1, 19: 2, 20: 3}, ask="exactly", v=16,
        presentation="dots", xlabel="Diameter (inches)",
        intro="To study the characteristics of sea stars in a group of tide pools, "
              "researchers measured the diameter of the sea stars within the tide pools. "
              "The dot plot gives the diameter, to the nearest inch, of each of the sea "
              "stars in these tide pools.",
        ask_phrase="Based on the dot plot, how many sea stars had a diameter, to the "
                   "nearest inch, of 16 inches?",
        wrongs=["value", "next", "shortest"])),
    S("t11.m2.25", lambda r: append_compare(r, 0, show="hist", start=0,
                                            counts=[0, 0, 0, 4, 7, 27, 12], x=18,
                                            frame=0)),
]

# Every item is encoded; each chart is regenerated from the counts printed in it.
EXCLUDED: dict[str, str] = {}
