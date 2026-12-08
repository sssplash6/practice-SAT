"""Scenes for the wave m1 siblings of the sentence templates.

Vocabulary only, exactly like `world.py`: how each scenario names its
population, its members and what was measured. Nothing here says which
sentence is right; `study.supported` decides that every time.

These live in their own dicts, never merged into `world.py`'s, because the
parents draw a scene with `rng.choice(sorted(...))` over their own dicts and
one more key there would move every old seed.

The same two constraints as `world.py`: no option may carry the letters "pi"
(`check._shape` reads them as a pi-bearing option), and in the table scenes
exactly one row name of the table appears in the stem, the row the estimate
was read from.
"""

from __future__ import annotations

from fractions import Fraction as Q

from .world import Scene

__all__ = ["TABLE_SCENES_ALT", "SUBGROUP_SCENES_ALT"]

PCT = dict(unit="%", unit_each=True)


# --------------------------------------------- the estimate read off a table

TABLE_SCENES_ALT = {
    "sleep": Scene(
        key="sleep", quantity="percent", style="plain",
        draw="A health researcher asked {n} randomly selected adults in a "
             "country how many hours they usually sleep on a weeknight and "
             "whether they exercise regularly. The data are summarized in the "
             "table above.",
        report="Based on the data, an estimate of the percent of adults in the "
               "country who are short sleepers is {est}, with an associated "
               "margin of error of {moe}.",
        ask="Which of the following conclusions is supported by the estimate "
            "and its margin of error?",
        subject="The percent of all adults in the country who are short sleepers",
        subject_lc="the percent of all adults in the country who are short "
                   "sleepers",
        pop_all="all adults in the country", trait="are short sleepers",
        count_np="the number of adults in the country who are short sleepers",
        members="adults", member="adult", label="short sleepers",
        mrange=(2, 5),
        extra=dict(corner="Sleep on a weeknight",
                   cols=("Exercises regularly", "Does not exercise regularly"),
                   rows=("Short sleeper", "Average sleeper", "Long sleeper"),
                   focus=0),
        **PCT),
    "homework": Scene(
        key="homework", quantity="percent", style="plain",
        draw="A school district surveyed {n} randomly selected high school "
             "students about how much time they spend on homework each night "
             "and whether they have a part-time job. The results are shown in "
             "the table above.",
        report="From these results, the district estimates that {est} of its "
               "high school students spend more than two hours on homework each "
               "night, with an associated margin of error of {moe}.",
        ask="Which of the following statements is supported by the estimate "
            "and margin of error?",
        subject="The percent of all high school students in the district who "
                "spend more than two hours on homework each night",
        subject_lc="the percent of all high school students in the district who "
                   "spend more than two hours on homework each night",
        pop_all="all high school students in the district",
        trait="spend more than two hours on homework each night",
        count_np="the number of high school students in the district who spend "
                 "more than two hours on homework each night",
        members="students", member="student",
        mrange=(2, 5),
        extra=dict(corner="Homework each night",
                   cols=("Has a part-time job", "Does not have a part-time job"),
                   rows=("Less than one hour", "One to two hours",
                         "More than two hours"),
                   focus=2),
        **PCT),
    "flyers": Scene(
        key="flyers", quantity="percent", style="plain",
        draw="An airline asked {n} randomly selected passengers how often they "
             "fly and whether they checked a bag for their current trip. The "
             "table above summarizes the answers.",
        report="Based on the data, an estimate of the percent of the airline's "
               "passengers who are frequent flyers is {est}, and the associated "
               "margin of error is {moe}.",
        ask="Based on the estimate and margin of error, which of the following "
            "statements is correct?",
        subject="The percent of all of the airline's passengers who are frequent "
                "flyers",
        subject_lc="the percent of all of the airline's passengers who are "
                   "frequent flyers",
        pop_all="all of the airline's passengers", trait="are frequent flyers",
        count_np="the number of the airline's passengers who are frequent flyers",
        members="passengers", member="passenger", label="frequent flyers",
        mrange=(2, 5),
        extra=dict(corner="How often they fly",
                   cols=("Checked a bag", "Did not check a bag"),
                   rows=("Rare flyer", "Occasional flyer", "Frequent flyer"),
                   focus=2),
        **PCT),
    "bank": Scene(
        key="bank", quantity="percent", style="plain",
        draw="A bank surveyed {n} randomly selected customers about how they "
             "usually pay for everyday purchases. The responses, sorted by age "
             "group, are shown in the table above.",
        report="Based on the survey, it is estimated that {est} of the bank's "
               "customers usually pay with cash, with a margin of error of {moe}.",
        ask="Which of the following is the most appropriate conclusion about "
            "all of the bank's customers?",
        subject="The percent of all of the bank's customers who usually pay with "
                "cash",
        subject_lc="the percent of all of the bank's customers who usually pay "
                   "with cash",
        pop_all="all of the bank's customers", trait="usually pay with cash",
        count_np="the number of the bank's customers who usually pay with cash",
        members="customers", member="customer",
        mrange=(2, 5),
        extra=dict(corner="Usual way to pay",
                   cols=("Under age 40", "Age 40 and over"),
                   rows=("Cash", "Card", "Phone app"), focus=0),
        **PCT),
    "concert": Scene(
        key="concert", quantity="percent", style="plain",
        draw="A concert hall asked {n} randomly chosen audience members how "
             "often they attend concerts at the hall and whether they are "
             "subscribers. The data are summarized in the table above.",
        report="Based on the data, an estimate of the percent of the hall's "
               "audience members who are regular visitors is {est}, with an "
               "associated margin of error of {moe}.",
        ask="Which of the following is a correct statement based on the given "
            "margin of error?",
        subject="The percent of all of the hall's audience members who are "
                "regular visitors",
        subject_lc="the percent of all of the hall's audience members who are "
                   "regular visitors",
        pop_all="all of the hall's audience members", trait="are regular visitors",
        count_np="the number of the hall's audience members who are regular "
                 "visitors",
        members="audience members", member="audience member",
        label="regular visitors",
        mrange=(2, 5),
        extra=dict(corner="Attendance",
                   cols=("Subscriber", "Not a subscriber"),
                   rows=("First visit", "Occasional visitor", "Regular visitor"),
                   focus=2),
        **PCT),
    "volunteer": Scene(
        key="volunteer", quantity="percent", style="plain",
        draw="A community foundation asked {n} randomly selected adults in a "
             "county how often they volunteer and whether they have children "
             "living at home. The responses are summarized in the table above.",
        report="Based on the responses, an estimate of the percent of adults in "
               "the county who often volunteer is {est}, and the associated "
               "margin of error is {moe}.",
        ask="Which of the following conclusions is best supported by the "
            "estimate and its margin of error?",
        subject="The percent of all adults in the county who often volunteer",
        subject_lc="the percent of all adults in the county who often volunteer",
        pop_all="all adults in the county", trait="often volunteer",
        count_np="the number of adults in the county who often volunteer",
        members="adults", member="adult",
        mrange=(2, 5),
        extra=dict(corner="How often they volunteer",
                   cols=("Children at home", "No children at home"),
                   rows=("Rarely", "Sometimes", "Often"), focus=2),
        **PCT),
    "phones": Scene(
        key="phones", quantity="percent", style="plain",
        draw="A phone company asked {n} randomly selected customers how much "
             "they use their phones each day and whether they have an unlimited "
             "data plan. The table above shows the results.",
        report="Based on the results, the company estimates that {est} of its "
               "customers are heavy users, with an associated margin of error "
               "of {moe}.",
        ask="Which of the following is a correct conclusion based on the given "
            "margin of error?",
        subject="The percent of all of the company's customers who are heavy users",
        subject_lc="the percent of all of the company's customers who are heavy "
                   "users",
        pop_all="all of the company's customers", trait="are heavy users",
        count_np="the number of the company's customers who are heavy users",
        members="customers", member="customer", label="heavy users",
        mrange=(2, 5),
        extra=dict(corner="Daily phone use",
                   cols=("Unlimited data plan", "No unlimited data plan"),
                   rows=("Light user", "Moderate user", "Heavy user"), focus=2),
        **PCT),
}


# ------------------------------------------ a statistic measured on a subgroup

SUBGROUP_SCENES_ALT = {
    "blackbirds": Scene(
        key="blackbirds", quantity="percent", style="plain",
        draw="A biologist captured a random sample of birds in a wetland and put "
             "a band on each one so that no bird was counted twice.",
        report="The sample contained {n} red-winged blackbirds, of which {est} "
               "were juveniles.",
        ask="Which of the following conclusions is best supported by the sample "
            "data?",
        subject="The percent of all red-winged blackbirds in the wetland that "
                "are juveniles",
        subject_lc="the percent of all red-winged blackbirds in the wetland that "
                   "are juveniles",
        pop_all="all red-winged blackbirds in the wetland", trait="are juveniles",
        members="red-winged blackbirds", member="red-winged blackbird",
        nrange=(100, 300), nstep=20, erange=(15, 60), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all birds in the wetland",
                   wider_claims=dict(
                       majority="The majority of all birds in the wetland are "
                                "adults.",
                       mean="The average age of all birds in the wetland is "
                            "approximately 1 year.")),
        **PCT),
    "trucks": Scene(
        key="trucks", quantity="percent", style="plain",
        draw="A traffic engineer recorded the speeds of a random sample of the "
             "vehicles that crossed a bridge during one week.",
        report="Of the {n} trucks in the sample, {est} were traveling faster "
               "than the speed limit.",
        ask="Which of the following conclusions is best supported by these "
            "data?",
        subject="The percent of all trucks crossing the bridge that week that "
                "were traveling faster than the speed limit",
        subject_lc="the percent of all trucks crossing the bridge that week that "
                   "were traveling faster than the speed limit",
        pop_all="all trucks crossing the bridge that week",
        trait="were traveling faster than the speed limit",
        members="trucks", member="truck",
        nrange=(100, 400), nstep=20, erange=(10, 45), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all vehicles crossing the bridge that week",
                   wider_claims=dict(
                       majority="The majority of all vehicles crossing the "
                                "bridge that week were traveling at or below the "
                                "speed limit.",
                       mean="The average speed of all vehicles crossing the "
                            "bridge that week is approximately equal to the "
                            "speed limit.")),
        **PCT),
    "library": Scene(
        key="library", quantity="percent", style="plain",
        draw="A university selected a random sample of its students for a "
             "survey about study habits.",
        report="The sample included {n} first-year students, of whom {est} said "
               "they study in the library at least once a week.",
        ask="Based on the survey, which of the following conclusions is best "
            "supported?",
        subject="The percent of all first-year students at the university who "
                "study in the library at least once a week",
        subject_lc="the percent of all first-year students at the university who "
                   "study in the library at least once a week",
        pop_all="all first-year students at the university",
        trait="study in the library at least once a week",
        members="first-year students", member="first-year student",
        nrange=(80, 300), nstep=20, erange=(20, 80), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all students at the university",
                   wider_claims=dict(
                       majority="The majority of all students at the university "
                                "study in the library at least once a week.",
                       mean="The average time all students at the university "
                            "spend in the library is approximately 4 hours a "
                            "week.")),
        **PCT),
    "allergy": Scene(
        key="allergy", quantity="percent", style="plain",
        draw="A medical center reviewed a random sample of the records of the "
             "patients it treated last year.",
        report="The sample included the records of {n} children, and {est} of "
               "those children had a seasonal allergy.",
        ask="Which of the following conclusions is best supported by the sample "
            "data?",
        subject="The percent of all children the medical center treated last "
                "year who had a seasonal allergy",
        subject_lc="the percent of all children the medical center treated last "
                   "year who had a seasonal allergy",
        pop_all="all children the medical center treated last year",
        trait="had a seasonal allergy",
        members="children", member="child",
        nrange=(100, 300), nstep=20, erange=(10, 40), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all patients the medical center treated last year",
                   wider_claims=dict(
                       majority="The majority of all patients the medical center "
                                "treated last year did not have a seasonal "
                                "allergy.",
                       mean="The average age of all patients the medical center "
                            "treated last year is approximately 40 years.")),
        **PCT),
    "night_games": Scene(
        key="night_games", quantity="percent", style="plain",
        draw="A sports league selected a random sample of the games played "
             "during its most recent season.",
        report="The sample included {n} night games, of which {est} were sold "
               "out.",
        ask="Which of the following conclusions is best supported by the sample?",
        subject="The percent of all night games played during the season that "
                "were sold out",
        subject_lc="the percent of all night games played during the season that "
                   "were sold out",
        pop_all="all night games played during the season", trait="were sold out",
        members="night games", member="night game",
        nrange=(60, 200), nstep=20, erange=(20, 80), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all games played during the season",
                   wider_claims=dict(
                       majority="The majority of all games played during the "
                                "season were not sold out.",
                       mean="The average attendance at all games played during "
                            "the season is approximately equal to the capacity "
                            "of the stadium.")),
        **PCT),
    "cattle": Scene(
        key="cattle", quantity="percent", style="plain",
        draw="A veterinarian examined a random sample of the animals on a large "
             "ranch.",
        report="The sample included {n} cattle, of which {est} needed a vaccine "
               "booster.",
        ask="Which of the following conclusions is best supported by the "
            "veterinarian's sample?",
        subject="The percent of all cattle on the ranch that need a vaccine "
                "booster",
        subject_lc="the percent of all cattle on the ranch that need a vaccine "
                   "booster",
        pop_all="all cattle on the ranch", trait="need a vaccine booster",
        members="cattle", member="animal",
        nrange=(60, 240), nstep=20, erange=(15, 60), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all animals on the ranch",
                   wider_claims=dict(
                       majority="The majority of all animals on the ranch do not "
                                "need a vaccine booster.",
                       mean="The average weight of all animals on the ranch is "
                            "approximately 500 kilograms.")),
        **PCT),
    "audiobooks": Scene(
        key="audiobooks", quantity="percent", style="plain",
        draw="A city library selected a random sample of the items borrowed "
             "from it last month.",
        report="Of the {n} audiobooks in the sample, {est} were borrowed through "
               "the library's app.",
        ask="Which of the following conclusions is best supported by the "
            "library's sample?",
        subject="The percent of all audiobooks borrowed from the library last "
                "month that were borrowed through the library's app",
        subject_lc="the percent of all audiobooks borrowed from the library last "
                   "month that were borrowed through the library's app",
        pop_all="all audiobooks borrowed from the library last month",
        trait="were borrowed through the library's app",
        members="audiobooks", member="audiobook",
        nrange=(100, 400), nstep=20, erange=(30, 85), estep=Q(5), mrange=(1, 1),
        extra=dict(wider_all="all items borrowed from the library last month",
                   wider_claims=dict(
                       majority="The majority of all items borrowed from the "
                                "library last month were borrowed in person.",
                       mean="The average loan period for all items borrowed "
                            "from the library last month is approximately 3 "
                            "weeks.")),
        **PCT),
}
