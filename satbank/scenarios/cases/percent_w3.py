"""percent cases, writer W3 (task 3, wave s1).

Contract: satbank/scenarios/structures/percent.py. Each case gives a starting amount (`base`) and a percent
(`pct`); sign +1 when the amount grows by the percent (a raise, a markup, a tax, more riders), -1 when it falls
or a part is taken away (a sale, a drop, the part the patient pays after the plan pays its share).

Number hygiene: every range is stepped so that base x pct / 100 (the part) and the new amount are whole cents for
money and whole numbers for counts at every grid value, not only at the corners.
"""
from .. import Case, Qty

NEW_KINDS = {
    "price.tool": ("dollar", 2, 1500, "hardware store shelf prices: a hand tool about $2 to $40, a power drill "
                   "$50 to $250, a table saw, a generator or a tall extension ladder up to about $1,500"),
    "price.lodging.night": ("dollar", 10, 1500, "one night: a tent site about $10 to $60, a motel or hotel "
                            "room about $70 to $400, a resort or a city hotel suite up to about $1,500"),
    "count.events.period": ("count", 1, 2000000, "calls, rides, sessions, packages or containers an "
                            "organization handles in a day, a month or a year"),
    "count.materials.job": ("count", 10, 50000, "bricks, tiles, boards or shingles for one building job: a "
                            "kitchen floor takes a few hundred tiles, a house wall several thousand bricks"),
    "volume.material.job": ("cubic yard", "0.5", 2000, "concrete, gravel, mulch or soil for one job: a patio "
                            "about 3 cubic yards, a house foundation about 20 to 100"),
    "mass.goods.period": ("pound", 10, 100000000, "food, recyclables or goods an organization takes in, sells "
                          "or ships in a week, a month or a year: a small food bank about 2 to 8 tons a month, a "
                          "regional food bank or a county recycling center up to about 50,000 tons a year"),
    "volume.liquid.period": ("gallon", 10, 10000000, "milk, juice or water a home or a business produces or "
                             "uses in a day or a month: a household about 3,000 to 12,000 gallons a month"),
}

_DISCOUNT = ("percentages/1.12", "bluebook/t8.m2.21")
_RISE = ("percentages/2.10", "percentages/2.8")
_COUNT_UP = ("percentages/1.10", "bluebook/t9.m2.16")
_SHARE = ("percentages/1.8", "bluebook/t8.m1.7")
_DROP = ("percentages/3.14", "percentages/2.11")

CASES = [
    # ---------------------------------------------------------------- commerce
    Case("pc.shoe_store.running_shoes", "s1", "percent", "commerce", "a shoe store", "marks down running shoes",
         roles={"base": Qty("regular price", "dollar", 40, 150, 5, kind="price.clothing"),
                "pct": Qty("markdown", "percent", 10, 50, 5, kind="percent.discount")},
         text={"setup": "A shoe store lists a pair of running shoes at {base}. At the end of the season, the "
                        "store lowers that price by {pct}.",
               "base_def": "the original price of the running shoes",
               "new_def": "the marked-down price of the running shoes"},
         sign=-1, model=_DISCOUNT, note="running shoes list for about $40 to $160; end-of-season markdowns "
                                        "run 10% to 50%"),
    Case("pc.furniture_store.sofa", "s1", "percent", "commerce", "a furniture store",
         "offers a holiday discount on sofas",
         roles={"base": Qty("usual price", "dollar", 400, 1800, 50, kind="price.furniture"),
                "pct": Qty("discount", "percent", 10, 40, 5, kind="percent.discount")},
         text={"setup": "A furniture store usually charges {base} for a three-seat sofa. For a holiday weekend, "
                        "every sofa in the store is {pct} off.",
               "base_def": "the usual price of the sofa", "new_def": "the holiday price of the sofa"},
         sign=-1, model=_DISCOUNT, note="a three-seat sofa sells for about $400 to $2,000; holiday sales take "
                                        "10% to 40% off"),
    Case("pc.appliance_dealer.washer_markup", "s1", "percent", "commerce", "an appliance dealer",
         "marks up washing machines",
         roles={"base": Qty("dealer's cost", "dollar", 300, 900, 50, kind="price.appliance"),
                "pct": Qty("markup", "percent", 10, 60, 5, kind="percent.markup")},
         text={"setup": "An appliance dealer pays {base} for each washing machine it buys from the maker. The "
                        "dealer sets its selling price {pct} above what it paid.",
               "base_def": "the dealer's cost for one washing machine",
               "new_def": "the dealer's selling price for one washing machine"},
         model=("percentages/3.17",), note="a dealer's cost for a washer is about $300 to $900; appliance "
                                           "markups run about 10% to 60%"),
    Case("pc.electronics_store.headphones_tax", "s1", "percent", "commerce", "an electronics store",
         "adds sales tax to the price of headphones",
         roles={"base": Qty("price before tax", "dollar", 30, 250, 10, kind="price.electronics"),
                "pct": Qty("sales tax", "percent", 4, 10, "0.5", kind="percent.tax")},
         text={"setup": "Wireless headphones are priced at {base} at an electronics store. A sales tax of {pct} "
                        "is added to the price at the register.",
               "base_def": "the price of the headphones before tax",
               "new_def": "the total cost of the headphones, including tax"},
         model=("percentages/1.2",), note="wireless headphones cost about $30 to $250; US sales tax is about "
                                          "4% to 10%"),
    Case("pc.flower_shop.roses", "s1", "percent", "commerce", "a flower shop",
         "raises the price of roses before a holiday",
         roles={"base": Qty("usual price", "dollar", 25, 90, 5, kind="price.plant"),
                "pct": Qty("increase", "percent", 5, 30, 5, kind="percent.change.moderate")},
         text={"setup": "A flower shop sells a dozen roses for {base} most of the year. The week before a "
                        "holiday, the shop raises that price by {pct}.",
               "base_def": "the usual price of a dozen roses",
               "new_def": "the holiday-week price of a dozen roses"},
         model=_RISE, note="a dozen roses costs about $25 to $90; florists raise prices 5% to 30% before a "
                           "holiday"),
    Case("pc.hardware_store.cordless_drill", "s1", "percent", "commerce", "a hardware store",
         "takes a coupon off power tools",
         roles={"base": Qty("shelf price", "dollar", 60, 200, 10, kind="price.tool"),
                "pct": Qty("coupon discount", "percent", 15, 35, 5, kind="percent.discount")},
         text={"setup": "A hardware store has a cordless drill on its shelf for {base}. A weekend coupon takes "
                        "{pct} off the price of any power tool.",
               "base_def": "the shelf price of the drill", "new_def": "the price of the drill with the coupon"},
         sign=-1, model=_DISCOUNT, note="a cordless drill is about $60 to $200; tool coupons take 15% to 35% off"),
    Case("pc.thrift_store.wool_coat", "s1", "percent", "commerce", "a thrift store",
         "discounts items by the color of their tags",
         roles={"base": Qty("tagged price", "dollar", 12, 60, 2, kind="price.clothing"),
                "pct": Qty("tag discount", "percent", 20, 50, 10, kind="percent.discount")},
         text={"setup": "A wool coat at a thrift store has a price tag of {base}. This week, every item with a "
                        "green tag, including the coat, sells for {pct} less than its tagged price.",
               "base_def": "the tagged price of the coat", "new_def": "the price paid for the coat this week"},
         sign=-1, model=("percentages/1.12",), note="a used wool coat is tagged about $12 to $60; color-tag "
                                                    "sales take 20% to 50% off"),
    # -------------------------------------------------------------------- food
    Case("pc.food_truck.taco_plate", "s1", "percent", "food", "a food truck",
         "raises the price of a taco plate",
         roles={"base": Qty("original price", "dollar", 8, 16, "0.5", kind="price.meal"),
                "pct": Qty("increase", "percent", 6, 24, 2, kind="percent.change.moderate")},
         text={"setup": "A food truck has sold a taco plate for {base} since it opened. Because its costs went "
                        "up, the owner raises the price of the plate by {pct}.",
               "base_def": "the original price of a taco plate", "new_def": "the new price of a taco plate"},
         model=_RISE, note="a food truck plate is about $8 to $16; a price rise is a few percent to about 25%"),
    Case("pc.dinner_group.tip", "s1", "percent", "food", "a group of friends", "leaves a tip after dinner",
         roles={"base": Qty("bill", "dollar", 40, 180, 1, kind="money.budget.household"),
                "pct": Qty("tip", "percent", 15, 25, 1, kind="tip.percent")},
         text={"setup": "A group of friends ate dinner together, and their bill came to {base}. They added a "
                        "tip equal to {pct} of the bill.",
               "base_def": "the amount of the dinner bill",
               "new_def": "the amount the friends paid, including the tip"},
         model=("percentages/1.14", "bluebook/t6.m2.7"), note="a sit-down dinner for a few friends is about $40 "
                                                              "to $180; tips run 15% to 25%"),
    Case("pc.coffee_roaster.house_blend", "s1", "percent", "food", "a coffee roaster",
         "raises the price of its beans",
         roles={"base": Qty("price per pound", "dollar", 9, 15, "0.5", kind="price.produce.lb", per="pound"),
                "pct": Qty("increase", "percent", 4, 20, 2, kind="percent.change.moderate")},
         text={"setup": "A coffee roaster sells its house blend for {base} per pound. After a poor harvest "
                        "abroad, the roaster raises the price per pound by {pct}.",
               "base_def": "the old price of one pound of the house blend",
               "new_def": "the new price of one pound of the house blend"},
         model=("percentages/2.8",), note="roasted coffee sells for about $9 to $15 a pound; a bad harvest "
                                          "lifts prices 4% to 20%"),
    Case("pc.juice_bar.oranges", "s1", "percent", "food", "a juice bar", "squeezes more oranges in summer",
         roles={"base": Qty("weekly oranges", "pound", 100, 600, 10, kind="mass.produce"),
                "pct": Qty("increase", "percent", 10, 60, 5, kind="percent.change.moderate")},
         text={"setup": "In a typical spring week, a juice bar squeezes {base} of oranges. In a typical summer "
                        "week, it uses {pct} more oranges than in a spring week.",
               "base_def": "the weight of oranges the juice bar uses in a spring week",
               "new_def": "the weight of oranges the juice bar uses in a summer week"},
         model=("percentages/1.15", "percentages/2.10"), note="a busy juice bar presses about 100 to 600 "
                                                              "pounds of oranges a week; summer adds 10% to 60%"),
    Case("pc.grocery_store.eggs", "s1", "percent", "food", "a grocery store",
         "charges more for eggs",
         roles={"base": Qty("price of a dozen", "dollar", 2, 6, "0.25", kind="price.grocery"),
                "pct": Qty("increase", "percent", 4, 40, 4, kind="percent.change.moderate")},
         text={"setup": "A grocery store charged {base} for a dozen eggs in January. By March, the price of a "
                        "dozen eggs at the store had gone up by {pct}.",
               "base_def": "the price of a dozen eggs in January",
               "new_def": "the price of a dozen eggs in March"},
         model=("percentages/2.8", "bluebook/t9.m2.16"), note="a dozen eggs is about $2 to $6; egg prices have "
                                                              "risen up to 40% in a few months"),
    Case("pc.caterer.service_charge", "s1", "percent", "food", "a caterer",
         "adds a service charge to a lunch order",
         roles={"base": Qty("food cost", "dollar", 200, 2000, 50, kind="money.small_total"),
                "pct": Qty("service charge", "percent", 10, 20, 1, kind="tip.percent")},
         text={"setup": "A caterer's bill for the food at an office lunch is {base}. The caterer adds a service "
                        "charge of {pct} of the food cost.",
               "base_def": "the cost of the food for the lunch",
               "new_def": "the total amount of the caterer's bill, including the service charge"},
         model=("percentages/1.11",), note="an office lunch for 15 to 100 people is about $200 to $2,000; "
                                           "catering service charges are 10% to 20%"),
    # ------------------------------------------------------------------ travel
    Case("pc.bus_line.summer_fare", "s1", "percent", "travel", "an intercity bus line",
         "raises fares for the summer",
         roles={"base": Qty("regular fare", "dollar", 25, 90, 1, kind="price.ticket"),
                "pct": Qty("increase", "percent", 5, 20, 5, kind="percent.change.moderate")},
         text={"setup": "A one-way ticket on an intercity bus route costs {base}. For the summer season, the "
                        "bus line increases the fare on that route by {pct}.",
               "base_def": "the regular one-way fare", "new_def": "the summer one-way fare"},
         model=_RISE, note="intercity bus fares run about $25 to $90 one way; summer fares are 5% to 20% higher"),
    Case("pc.hotel.lodging_tax", "s1", "percent", "travel", "a hotel", "adds a lodging tax to the room charge",
         roles={"base": Qty("room charge", "dollar", 90, 260, 10, kind="price.lodging.night"),
                "pct": Qty("lodging tax", "percent", 8, 15, 1, kind="percent.tax")},
         text={"setup": "A hotel charges {base} for one night in a standard room. A lodging tax of {pct} is "
                        "added to the room charge.",
               "base_def": "the room charge for one night before tax",
               "new_def": "the total charge for one night, including the lodging tax"},
         model=("percentages/1.2",), note="a standard hotel room is about $90 to $260 a night; lodging taxes "
                                          "are about 8% to 15%"),
    Case("pc.campground.tent_site", "s1", "percent", "travel", "a campground", "raises its nightly fee",
         roles={"base": Qty("nightly fee", "dollar", 18, 48, 2, kind="price.lodging.night"),
                "pct": Qty("increase", "percent", 10, 25, 5, kind="percent.change.moderate")},
         text={"setup": "Last season, a campground charged {base} per night for a tent site. This season, the "
                        "nightly fee for a tent site is {pct} higher.",
               "base_def": "last season's nightly fee for a tent site",
               "new_def": "this season's nightly fee for a tent site"},
         model=("percentages/1.15", "percentages/2.10"), note="tent sites cost about $18 to $48 a night; fees "
                                                              "rise 10% to 25% between seasons"),
    Case("pc.walking_tour.group_rate", "s1", "percent", "travel", "a walking tour company",
         "gives large groups a discount",
         roles={"base": Qty("price per person", "dollar", 25, 80, 5, kind="price.ticket"),
                "pct": Qty("group discount", "percent", 10, 30, 5, kind="percent.discount")},
         text={"setup": "A guided walking tour of historic neighborhoods costs {base} for each person. Groups "
                        "of 10 or more people get {pct} off the price for each person.",
               "base_def": "the regular price of the tour for one person",
               "new_def": "the group price of the tour for one person"},
         sign=-1, model=_DISCOUNT, note="guided walking tours are about $25 to $80 a person; group rates take "
                                        "10% to 30% off"),
    Case("pc.travel_agency.beach_package", "s1", "percent", "travel", "a travel agency",
         "offers an early booking discount",
         roles={"base": Qty("package price", "dollar", 800, 3000, 100, kind="money.budget.household"),
                "pct": Qty("early booking discount", "percent", 5, 20, 1, kind="percent.discount")},
         text={"setup": "A travel agency sells a week-long beach vacation package for {base}. Travelers who "
                        "book at least 6 months ahead pay {pct} less.",
               "base_def": "the regular price of the vacation package",
               "new_def": "the early booking price of the vacation package"},
         sign=-1, model=_DISCOUNT, note="a week-long package for one or two travelers is about $800 to $3,000; "
                                        "early booking saves 5% to 20%"),
    Case("pc.car_rental.holiday_rate", "s1", "percent", "travel", "a car rental agency",
         "charges more on holiday weekends",
         roles={"base": Qty("daily rate", "dollar", 35, 90, 5, kind="rate.daily.rental", per="day"),
                "pct": Qty("increase", "percent", 10, 30, 5, kind="percent.change.moderate")},
         text={"setup": "A car rental agency rents a midsize car for {base} per day. On holiday weekends, the "
                        "agency raises the daily rate by {pct}.",
               "base_def": "the regular daily rate for a midsize car",
               "new_def": "the holiday weekend daily rate for a midsize car"},
         model=_RISE, note="a midsize rental car is about $35 to $90 a day; holiday rates are 10% to 30% higher"),
    # --------------------------------------------------------------- transport
    Case("pc.transit_agency.monthly_pass", "s1", "percent", "transport", "a transit agency",
         "raises the price of a monthly pass",
         roles={"base": Qty("pass price", "dollar", 40, 120, 5, kind="fee.monthly"),
                "pct": Qty("increase", "percent", 5, 15, 1, kind="percent.change.moderate")},
         text={"setup": "A transit agency sells a monthly pass for unlimited bus and train rides for {base}. "
                        "Next year, the price of the monthly pass will go up by {pct}.",
               "base_def": "this year's price of a monthly pass",
               "new_def": "next year's price of a monthly pass"},
         model=("bluebook/t9.m2.16", "percentages/2.10"), note="monthly transit passes cost about $40 to $130; "
                                                               "fare increases are 5% to 15%"),
    Case("pc.ferry.july_riders", "s1", "percent", "transport", "a ferry service",
         "carries more passengers in July",
         roles={"base": Qty("June passengers", "count", 2000, 9000, 100, kind="count.people.event"),
                "pct": Qty("increase", "percent", 8, 30, 1, kind="percent.change.moderate")},
         text={"setup": "A ferry service carried {base} passengers across the bay in June. In July, the number "
                        "of passengers was {pct} greater than in June.",
               "base_def": "the number of passengers in June", "new_def": "the number of passengers in July"},
         model=_COUNT_UP, note="a small bay ferry carries a few thousand riders a month; July traffic is 8% to "
                               "30% above June"),
    Case("pc.trucking_company.fuel_bill", "s1", "percent", "transport", "a trucking company",
         "pays more for diesel fuel",
         roles={"base": Qty("weekly fuel cost", "dollar", 2000, 9000, 100, kind="money.business_total"),
                "pct": Qty("increase", "percent", 3, 18, 1, kind="percent.change.moderate")},
         text={"setup": "A small trucking company spent {base} on diesel fuel in the first week of May. Higher "
                        "fuel prices made its fuel cost for the last week of May {pct} greater than "
                        "for the first week.",
               "base_def": "the company's fuel cost for the first week of May",
               "new_def": "the company's fuel cost for the last week of May"},
         model=("percentages/2.8",), note="a fleet of 3 to 8 trucks burns about $2,000 to $9,000 of diesel a "
                                          "week; fuel prices move 3% to 18% in a month"),
    Case("pc.bike_share.rides", "s1", "percent", "transport", "a bike-share program", "counts its monthly rides",
         roles={"base": Qty("April rides", "count", 12000, 40000, 1000, kind="count.events.period"),
                "pct": Qty("increase", "percent", 5, 35, 1, kind="percent.change.moderate")},
         text={"setup": "A bike-share program recorded {base} rides in April. The number of rides in May was "
                        "{pct} more than the number in April.",
               "base_def": "the number of rides in April", "new_def": "the number of rides in May"},
         model=_COUNT_UP, note="a small bike-share system logs about 12,000 to 40,000 rides a month; spring "
                               "growth is 5% to 35% a month"),
    Case("pc.parking_garage.daily_max", "s1", "percent", "transport", "a parking garage",
         "raises its daily maximum charge",
         roles={"base": Qty("daily maximum", "dollar", 12, 40, 1, kind="fee.per_use"),
                "pct": Qty("increase", "percent", 5, 25, 5, kind="percent.change.moderate")},
         text={"setup": "The most a downtown parking garage charges for one day of parking is {base}. The "
                        "garage plans to raise this daily maximum by {pct}.",
               "base_def": "the current daily maximum charge",
               "new_def": "the daily maximum charge after the increase"},
         model=_RISE, note="downtown garages cap a day at about $12 to $40; increases are 5% to 25%"),
    Case("pc.used_car_lot.sedan", "s1", "percent", "transport", "a used car dealer",
         "lowers the asking price of a sedan",
         roles={"base": Qty("asking price", "dollar", 6000, 24000, 500, kind="price.vehicle"),
                "pct": Qty("price cut", "percent", 5, 12, 1, kind="percent.discount")},
         text={"setup": "A used car dealer has had a sedan for sale at {base} for two months. To sell it "
                        "sooner, the dealer cuts the asking price by {pct}.",
               "base_def": "the original asking price of the sedan",
               "new_def": "the reduced asking price of the sedan"},
         sign=-1, model=_DISCOUNT, note="used sedans sell for about $6,000 to $24,000; a slow seller is cut "
                                        "5% to 12%"),
    # ------------------------------------------------------------------- sport
    Case("pc.soccer_league.registration", "s1", "percent", "sport", "a youth soccer league",
         "raises its registration fee",
         roles={"base": Qty("registration fee", "dollar", 60, 180, 10, kind="fee.one_time"),
                "pct": Qty("increase", "percent", 5, 20, 5, kind="percent.change.moderate")},
         text={"setup": "A youth soccer league charged a registration fee of {base} for each player last fall. "
                        "This fall, the fee is {pct} more than last fall's fee.",
               "base_def": "last fall's registration fee", "new_def": "this fall's registration fee"},
         model=_RISE, note="recreational youth soccer costs about $60 to $180 a season; fees rise 5% to 20%"),
    Case("pc.baseball_team.attendance", "s1", "percent", "sport", "a minor league baseball team",
         "draws bigger crowds after a winning season",
         roles={"base": Qty("average attendance", "count", 3000, 9000, 100, kind="count.people.event"),
                "pct": Qty("increase", "percent", 4, 25, 1, kind="percent.change.moderate")},
         text={"setup": "A minor league baseball team averaged {base} fans per home game last season. After a "
                        "winning season, its average attendance per home game rose by {pct}.",
               "base_def": "last season's average attendance per home game",
               "new_def": "this season's average attendance per home game"},
         model=_COUNT_UP, note="minor league teams average about 3,000 to 9,000 fans a game; a good year adds "
                               "4% to 25%"),
    Case("pc.climbing_gym.annual_plan", "s1", "percent", "sport", "a climbing gym",
         "discounts memberships paid a year ahead",
         roles={"base": Qty("monthly price", "dollar", 45, 110, 5, kind="fee.monthly", per="month"),
                "pct": Qty("discount", "percent", 10, 25, 5, kind="percent.discount")},
         text={"setup": "A climbing gym charges members {base} per month. Members who pay for a full year at "
                        "once get {pct} off the monthly price.",
               "base_def": "the regular monthly price of a membership",
               "new_def": "the monthly price of a membership paid a year ahead"},
         sign=-1, model=_DISCOUNT, note="climbing gym memberships are about $45 to $110 a month; paying a year "
                                        "ahead saves 10% to 25%"),
    Case("pc.half_marathon.entrants", "s1", "percent", "sport", "a half marathon", "grows its field of runners",
         roles={"base": Qty("third-year runners", "count", 800, 5000, 100, kind="count.people.event"),
                "pct": Qty("increase", "percent", 5, 40, 1, kind="percent.change.moderate")},
         text={"setup": "A half marathon had {base} registered runners in its third year. In its fourth year, "
                        "registration was up {pct} over the third year.",
               "base_def": "the number of registered runners in the third year",
               "new_def": "the number of registered runners in the fourth year"},
         model=_COUNT_UP, note="a regional half marathon draws about 800 to 5,000 runners; young races grow "
                               "5% to 40% a year"),
    Case("pc.swim_club.race_time", "s1", "percent", "sport", "a competitive swimmer",
         "lowers a race time over a season",
         roles={"base": Qty("best time", "second", 120, 200, 1, kind="time.event.seconds"),
                "pct": Qty("time cut", "percent", 2, 8, 1, kind="percent.change.moderate")},
         text={"setup": "At the start of the season, a swimmer's best time in the 200-meter freestyle was "
                        "{base}. By the end of the season, the swimmer had lowered that time by {pct}.",
               "base_def": "the swimmer's best time at the start of the season",
               "new_def": "the swimmer's best time at the end of the season"},
         sign=-1, model=("percentages/1.12",), note="teen club swimmers swim 200 meters free in about 2 to 3 "
                                                    "and a third minutes; a season's training cuts 2% to 8%"),
    Case("pc.tennis_center.court_rate", "s1", "percent", "sport", "a tennis center",
         "gives members a lower court rate",
         roles={"base": Qty("hourly court rate", "dollar", 20, 60, 2, kind="rate.hourly.rental", per="hour"),
                "pct": Qty("member discount", "percent", 10, 30, 5, kind="percent.discount")},
         text={"setup": "Renting an indoor court at a tennis center costs {base} per hour. Members of the "
                        "center pay {pct} less than that hourly rate.",
               "base_def": "the hourly court rate for nonmembers",
               "new_def": "the hourly court rate for members"},
         sign=-1, model=_DISCOUNT, note="indoor tennis courts rent for about $20 to $60 an hour; members save "
                                        "10% to 30%"),
    # ------------------------------------------------------------------ health
    Case("pc.urgent_care.flu_season", "s1", "percent", "health", "an urgent care clinic",
         "sees more patients during flu season",
         roles={"base": Qty("weekly patients", "count", 300, 900, 25, kind="count.people.event"),
                "pct": Qty("increase", "percent", 8, 40, 4, kind="percent.change.moderate")},
         text={"setup": "An urgent care clinic saw {base} patients in a typical week in September. In a "
                        "typical week in January, the clinic saw {pct} more patients than that.",
               "base_def": "the number of patients the clinic sees in a typical September week",
               "new_def": "the number of patients the clinic sees in a typical January week"},
         model=_COUNT_UP, note="an urgent care clinic sees about 40 to 130 patients a day; flu season adds "
                               "8% to 40%"),
    Case("pc.pharmacy.multivitamins", "s1", "percent", "health", "a pharmacy", "puts multivitamins on sale",
         roles={"base": Qty("regular price", "dollar", 6, 24, 1, kind="price.grocery"),
                "pct": Qty("discount", "percent", 10, 30, 5, kind="percent.discount")},
         text={"setup": "A bottle of multivitamin tablets costs {base} at a pharmacy. This month, the pharmacy "
                        "is selling the bottle for {pct} off.",
               "base_def": "the regular price of the bottle", "new_def": "the sale price of the bottle"},
         sign=-1, model=_DISCOUNT, note="a bottle of multivitamins costs about $6 to $24; pharmacy sales take "
                                        "10% to 30% off"),
    Case("pc.hospital_lab.blood_samples", "s1", "percent", "health", "a hospital lab",
         "tests more samples after adding an analyzer",
         roles={"base": Qty("samples per day", "count", 400, 1500, 20, kind="rate.production.day"),
                "pct": Qty("increase", "percent", 5, 30, 5, kind="percent.change.moderate")},
         text={"setup": "A hospital lab tests {base} blood samples on an average day. After the lab adds a "
                        "second analyzer, the number of samples it tests each day goes up by {pct}.",
               "base_def": "the number of samples the lab tests each day with one analyzer",
               "new_def": "the number of samples the lab tests each day with two analyzers"},
         model=_COUNT_UP, note="a community hospital lab runs about 400 to 1,500 blood samples a day; a second "
                               "analyzer adds 5% to 30%"),
    Case("pc.dental_office.cleaning", "s1", "percent", "health", "a dental office",
         "splits the cost of a cleaning with a dental plan",
         roles={"base": Qty("cleaning charge", "dollar", 80, 200, 10, kind="price.service.job"),
                "pct": Qty("plan's share", "percent", 50, 80, 10, kind="percent.share")},
         text={"setup": "A dental office charges {base} for a routine cleaning. A patient's dental plan pays "
                        "{pct} of that charge, and the patient pays the rest.",
               "base_def": "the charge for a routine cleaning",
               "new_def": "the amount the patient pays for the cleaning"},
         sign=-1, model=_SHARE, note="a routine cleaning is about $80 to $200; dental plans pay 50% to 80% "
                                     "(often 100%, left out so the patient pays something)"),
    Case("pc.blood_drive.donors", "s1", "percent", "health", "a blood drive", "signs up more donors in the fall",
         roles={"base": Qty("spring donors", "count", 120, 480, 20, kind="count.people.event"),
                "pct": Qty("increase", "percent", 5, 25, 5, kind="percent.change.moderate")},
         text={"setup": "A spring blood drive at a community center collected donations from {base} donors. "
                        "The fall drive had {pct} more donors than the spring drive.",
               "base_def": "the number of donors at the spring drive",
               "new_def": "the number of donors at the fall drive"},
         model=_COUNT_UP, note="a one-day community blood drive sees about 100 to 500 donors"),
    Case("pc.hospital.nurse_wage", "s1", "percent", "health", "a registered nurse", "gets a raise",
         roles={"base": Qty("hourly pay", "dollar", 32, 60, 1, kind="wage.hour", per="hour"),
                "pct": Qty("raise", "percent", 2, 8, 1, kind="percent.change.moderate")},
         text={"setup": "A registered nurse at a hospital earns {base} per hour. Under a new contract, the "
                        "nurse's hourly pay rises by {pct}.",
               "base_def": "the nurse's hourly pay before the new contract",
               "new_def": "the nurse's hourly pay under the new contract"},
         model=("bluebook/t6.m1.22", "percentages/2.10"), note="registered nurses earn about $32 to $60 an hour; "
                                                               "contract raises are 2% to 8%"),
    # ------------------------------------------------------------------ school
    Case("pc.community_college.welding", "s1", "percent", "school", "a community college",
         "grows its welding program",
         roles={"base": Qty("enrollment", "count", 60, 300, 20, kind="count.people.school"),
                "pct": Qty("increase", "percent", 5, 50, 5, kind="percent.change.moderate")},
         text={"setup": "Last year, {base} people enrolled in the welding certificate program at a community "
                        "college. This year, enrollment in the program is {pct} higher than last year.",
               "base_def": "last year's enrollment in the welding program",
               "new_def": "this year's enrollment in the welding program"},
         model=("percentages/1.3",), note="a community college trade program enrolls about 60 to 300 people; "
                                          "demand can grow 5% to 50% in a year"),
    Case("pc.campus_bookstore.used_textbook", "s1", "percent", "school", "a campus bookstore",
         "sells used textbooks for less",
         roles={"base": Qty("new copy price", "dollar", 40, 80, 2, kind="price.book"),
                "pct": Qty("used discount", "percent", 25, 50, 5, kind="percent.discount")},
         text={"setup": "A new copy of a paperback history textbook costs {base} at a campus bookstore. A used copy of "
                        "the same book costs {pct} less than a new copy.",
               "base_def": "the price of a new copy of the textbook",
               "new_def": "the price of a used copy of the textbook"},
         sign=-1, model=_DISCOUNT, note="a new paperback textbook for an introductory course is about $40 to $80 "
                                        "(hardcover science texts cost more); used copies are 25% to 50% cheaper"),
    Case("pc.tutoring_center.sessions", "s1", "percent", "school", "a tutoring center",
         "books more sessions before final exams",
         roles={"base": Qty("October sessions", "count", 200, 800, 20, kind="count.events.period"),
                "pct": Qty("increase", "percent", 5, 45, 5, kind="percent.change.moderate")},
         text={"setup": "A tutoring center booked {base} one-hour sessions in October. In November, as final "
                        "exams got closer, it booked {pct} more sessions than in October.",
               "base_def": "the number of sessions booked in October",
               "new_def": "the number of sessions booked in November"},
         model=_COUNT_UP, note="a tutoring center with 10 to 30 tutors books about 200 to 800 sessions a "
                               "month"),
    # -------------------------------------------------------------------- home
    Case("pc.household.electric_bill", "s1", "percent", "home", "a household",
         "uses more electricity in summer",
         roles={"base": Qty("May bill", "dollar", 60, 240, 2, kind="money.budget.household"),
                "pct": Qty("increase", "percent", 10, 50, 5, kind="percent.change.moderate")},
         text={"setup": "A household's electric bill was {base} in May. Running the air conditioner made the "
                        "July bill {pct} higher than the May bill.",
               "base_def": "the household's electric bill for May",
               "new_def": "the household's electric bill for July"},
         model=("percentages/2.8",), note="a home electric bill is about $60 to $240 a month; air conditioning "
                                          "adds 10% to 50%"),
    Case("pc.apartment.rent_renewal", "s1", "percent", "home", "an apartment tenant",
         "renews a lease at a higher rent",
         roles={"base": Qty("monthly rent", "dollar", 900, 2400, 50, kind="money.budget.household"),
                "pct": Qty("increase", "percent", 2, 8, 1, kind="percent.change.moderate")},
         text={"setup": "A tenant pays {base} a month in rent for a one-bedroom apartment. When the lease is "
                        "renewed, the monthly rent goes up by {pct}.",
               "base_def": "the monthly rent before the lease is renewed",
               "new_def": "the monthly rent after the lease is renewed"},
         model=_RISE, note="one-bedroom rents run about $900 to $2,400 a month; renewals add 2% to 8%"),
    Case("pc.homeowner.water_use", "s1", "percent", "home", "a homeowner",
         "saves water with low-flow fixtures",
         roles={"base": Qty("July water use", "gallon", 3000, 9000, 100, kind="volume.liquid.period"),
                "pct": Qty("decrease", "percent", 5, 30, 1, kind="percent.change.moderate")},
         text={"setup": "A home used {base} of water in July. After low-flow showerheads and faucets were put "
                        "in, the home used {pct} less water the next July.",
               "base_def": "the amount of water the home used in the first July",
               "new_def": "the amount of water the home used the next July"},
         sign=-1, model=_DROP, note="a household uses about 3,000 to 9,000 gallons a month; low-flow fixtures "
                                    "save 5% to 30%"),
    Case("pc.home_insurance.premium", "s1", "percent", "home", "a family", "renews a home insurance policy",
         roles={"base": Qty("yearly premium", "dollar", 800, 2400, 50, kind="money.budget.household"),
                "pct": Qty("increase", "percent", 3, 15, 1, kind="percent.change.moderate")},
         text={"setup": "A family paid {base} for one year of home insurance. When the policy was renewed, the "
                        "insurer raised the yearly premium by {pct}.",
               "base_def": "the yearly premium before the renewal",
               "new_def": "the yearly premium after the renewal"},
         model=_RISE, note="home insurance is about $800 to $2,400 a year; renewals rise 3% to 15%"),
    Case("pc.moving_company.weekday_move", "s1", "percent", "home", "a moving company",
         "charges less for a weekday move",
         roles={"base": Qty("Saturday quote", "dollar", 600, 2400, 50, kind="price.service.job"),
                "pct": Qty("weekday discount", "percent", 5, 20, 1, kind="percent.discount")},
         text={"setup": "A moving company quotes {base} to move the contents of a two-bedroom apartment on a "
                        "Saturday. The same move costs {pct} less on a weekday.",
               "base_def": "the price of the move on a Saturday",
               "new_def": "the price of the move on a weekday"},
         sign=-1, model=_DISCOUNT, note="a local two-bedroom move is about $600 to $2,400; weekday moves save "
                                        "5% to 20%"),
    # ------------------------------------------------------------------- build
    Case("pc.deck_builder.lumber", "s1", "percent", "build", "a deck builder", "pays more for lumber",
         roles={"base": Qty("lumber cost", "dollar", 1200, 4800, 100, kind="money.business_total"),
                "pct": Qty("increase", "percent", 5, 30, 1, kind="percent.change.moderate")},
         text={"setup": "The lumber for a backyard deck cost a builder {base} last spring. This spring, the "
                        "same lumber costs {pct} more.",
               "base_def": "the cost of the lumber last spring",
               "new_def": "the cost of the lumber this spring"},
         model=_RISE, note="lumber for a backyard deck is about $1,200 to $4,800; lumber prices swing 5% to 30% "
                           "in a year"),
    Case("pc.concrete_crew.extra_order", "s1", "percent", "build", "a concrete crew",
         "orders extra concrete for a foundation",
         roles={"base": Qty("concrete needed", "cubic yard", 10, 60, 2, kind="volume.material.job"),
                "pct": Qty("extra", "percent", 5, 15, 5, kind="percent.change.moderate")},
         text={"setup": "A concrete crew is pouring a house foundation that needs {base} of concrete. The crew "
                        "orders {pct} more concrete than the foundation needs, in case of spills and uneven "
                        "ground.",
               "base_def": "the amount of concrete the foundation needs",
               "new_def": "the amount of concrete the crew orders"},
         model=("percentages/1.15", "percentages/2.10"), note="a house foundation takes about 10 to 60 cubic "
                                                              "yards; crews order 5% to 15% extra"),
    Case("pc.tile_installer.extra_tiles", "s1", "percent", "build", "a tile installer",
         "buys extra tiles to allow for cuts",
         roles={"base": Qty("tiles needed", "count", 200, 800, 20, kind="count.materials.job"),
                "pct": Qty("extra", "percent", 5, 20, 5, kind="percent.change.moderate")},
         text={"setup": "Covering a kitchen floor takes {base} square tiles. A tile installer buys {pct} more "
                        "tiles than that to allow for cutting and breakage.",
               "base_def": "the number of tiles the floor takes",
               "new_def": "the number of tiles the installer buys"},
         model=("percentages/1.15",), note="a kitchen floor takes about 200 to 800 tiles of 6 to 12 inches; "
                                           "installers buy 5% to 20% extra"),
    Case("pc.architecture_firm.design_fee", "s1", "percent", "build", "an architecture firm",
         "charges a fee based on construction cost",
         roles={"base": Qty("construction cost", "dollar", 400000, 1600000, 20000, kind="money.business_total"),
                "pct": Qty("design fee", "percent", 5, 15, 1, kind="percent.share")},
         text={"setup": "The construction cost of a small clinic building is estimated at {base}. An "
                        "architecture firm charges a design fee equal to {pct} of the construction cost.",
               "base_def": "the estimated construction cost",
               "new_def": "the estimated construction cost plus the design fee"},
         model=("percentages/1.11",), note="a small clinic of 2,000 to 5,000 square feet costs about $400,000 to "
                                           "$1,600,000 to build; design fees are 5% to 15% of that"),
    Case("pc.fencing_company.winter_quote", "s1", "percent", "build", "a fencing company",
         "lowers its prices in winter",
         roles={"base": Qty("quote", "dollar", 1200, 3000, 100, kind="price.service.job"),
                "pct": Qty("winter discount", "percent", 5, 15, 1, kind="percent.discount")},
         text={"setup": "A fencing company quotes {base} to put up a wooden fence around a backyard. If the "
                        "work is done in winter, the company lowers the quote by {pct}.",
               "base_def": "the regular quote for the fence", "new_def": "the winter quote for the fence"},
         sign=-1, model=_DISCOUNT, note="a backyard wood fence is about $1,200 to $3,000 installed; winter work "
                                        "saves 5% to 15%"),
    Case("pc.plumber.hourly_rate", "s1", "percent", "build", "a plumber", "raises the hourly labor charge",
         roles={"base": Qty("hourly charge", "dollar", 70, 140, 5, kind="rate.hourly.labor", per="hour"),
                "pct": Qty("increase", "percent", 5, 15, 1, kind="percent.change.moderate")},
         text={"setup": "A plumber charges {base} per hour for labor. Starting next year, the plumber will "
                        "charge {pct} more for each hour.",
               "base_def": "the plumber's hourly charge this year",
               "new_def": "the plumber's hourly charge next year"},
         model=_RISE, note="plumbers bill about $70 to $140 an hour; yearly increases are 5% to 15%"),
    # ------------------------------------------------------------------ nature
    Case("pc.wildlife_refuge.snow_geese", "s1", "percent", "nature", "a wildlife refuge",
         "counts migrating geese",
         roles={"base": Qty("November count", "count", 1200, 6000, 100, kind="count.animals.group"),
                "pct": Qty("decrease", "percent", 5, 40, 1, kind="percent.change.moderate")},
         text={"setup": "Volunteers at a wildlife refuge counted {base} snow geese on a marsh in November. In "
                        "December, the count on the same marsh was {pct} lower.",
               "base_def": "the number of geese counted in November",
               "new_def": "the number of geese counted in December"},
         sign=-1, model=_DROP, note="a marsh holds a few thousand snow geese in a stopover; counts drop 5% to "
                                    "40% as flocks move on"),
    Case("pc.forest_preserve.autumn_visitors", "s1", "percent", "nature", "a forest preserve",
         "draws more visitors when the leaves change",
         roles={"base": Qty("August visitors", "count", 4000, 20000, 500, kind="count.people.event"),
                "pct": Qty("increase", "percent", 6, 30, 2, kind="percent.change.moderate")},
         text={"setup": "A forest preserve had {base} visitors in August. When the leaves changed color in "
                        "October, the preserve had {pct} more visitors than in August.",
               "base_def": "the number of visitors in August", "new_def": "the number of visitors in October"},
         model=_COUNT_UP, note="a regional forest preserve gets about 4,000 to 20,000 visitors a month; fall "
                               "color adds 6% to 30%"),
    Case("pc.reservoir.dry_summer", "s1", "percent", "nature", "a reservoir", "loses water in a dry summer",
         roles={"base": Qty("water held", "gallon", 200000000, 900000000, 10000000, kind="volume.reservoir"),
                "pct": Qty("decrease", "percent", 5, 30, 1, kind="percent.change.moderate")},
         text={"setup": "At the start of a dry summer, a reservoir held {base} of water. By the end of the "
                        "summer, the amount of water in the reservoir had fallen by {pct}.",
               "base_def": "the amount of water at the start of the summer",
               "new_def": "the amount of water at the end of the summer"},
         sign=-1, model=_DROP, note="a small water-supply reservoir holds a few hundred million gallons; a dry "
                                    "summer draws it down 5% to 30%"),
    Case("pc.nature_preserve.oak_trees", "s1", "percent", "nature", "a nature preserve",
         "loses trees in a windstorm",
         roles={"base": Qty("oak trees", "count", 400, 2000, 100, kind="count.plants"),
                "pct": Qty("trees lost", "percent", 2, 15, 1, kind="percent.change.moderate")},
         text={"setup": "A survey found {base} mature oak trees in a nature preserve. A strong windstorm later "
                        "brought down {pct} of those trees.",
               "base_def": "the number of mature oak trees before the windstorm",
               "new_def": "the number of mature oak trees still standing after the windstorm"},
         sign=-1, model=_SHARE, note="a preserve of a few hundred acres holds several hundred to a few "
                                     "thousand mature oaks; a severe storm downs 2% to 15%"),
    Case("pc.coastal_beach.winter_erosion", "s1", "percent", "nature", "a coastal beach",
         "narrows after winter storms",
         roles={"base": Qty("beach width", "foot", 80, 300, 10, kind="length.outdoor.distance"),
                "pct": Qty("decrease", "percent", 5, 25, 1, kind="percent.change.moderate")},
         text={"setup": "In the fall, a beach measured {base} from the dunes to the water at low tide. Winter "
                        "storms reduced that width by {pct}.",
               "base_def": "the width of the beach in the fall",
               "new_def": "the width of the beach after the winter storms"},
         sign=-1, model=_DROP, note="ocean beaches are about 80 to 300 feet wide at low tide; winter erosion "
                                    "takes 5% to 25%"),
    # ----------------------------------------------------------------- science
    Case("pc.biology_lab.cell_culture", "s1", "percent", "science", "a biology lab", "grows a cell culture",
         roles={"base": Qty("starting cells", "count", 20000, 200000, 1000, kind="count.bacteria"),
                "pct": Qty("one-day increase", "percent", 20, 90, 10, kind="percent.growth.fast")},
         text={"setup": "A biology lab started a cell culture with {base} cells. After one day, the number of "
                        "cells in the culture had increased by {pct}.",
               "base_def": "the number of cells at the start",
               "new_def": "the number of cells after one day"},
         model=("percentages/1.10", "bluebook/t6.m1.25"), note="cultures are seeded with tens to hundreds of "
                                                               "thousands of cells; many lines grow 20% to 90% "
                                                               "in a day"),
    Case("pc.chemistry_lab.evaporation", "s1", "percent", "science", "a chemist",
         "boils water off a salt solution",
         roles={"base": Qty("starting mass", "gram", 200, 800, 10, kind="mass.item.small"),
                "pct": Qty("mass lost", "percent", 5, 40, 1, kind="percent.change.moderate")},
         text={"setup": "A chemist heats a beaker that holds {base} of a salt solution. Water boils off until "
                        "the mass of the solution is {pct} less than at the start.",
               "base_def": "the mass of the solution before heating",
               "new_def": "the mass of the solution after heating"},
         sign=-1, model=_DROP, note="a lab beaker holds about 200 to 800 grams of solution; boiling off 5% to "
                                    "40% leaves a stronger solution"),
    Case("pc.weather_station.rainfall", "s1", "percent", "science", "a weather station",
         "records a wetter year",
         roles={"base": Qty("last year's rain", "inch", 20, 60, 1, kind="length.rain.total"),
                "pct": Qty("increase", "percent", 5, 30, 5, kind="percent.change.moderate")},
         text={"setup": "A weather station recorded {base} of rain last year. This year, the station recorded "
                        "{pct} more rain than last year.",
               "base_def": "the amount of rain recorded last year",
               "new_def": "the amount of rain recorded this year"},
         model=("percentages/3.4", "percentages/1.15"), note="yearly rainfall is about 20 to 60 inches in much "
                                                             "of the country; a wet year is 5% to 30% above"),
    Case("pc.seed_lab.germination", "s1", "percent", "science", "a seed testing lab",
         "checks how many seeds sprout",
         roles={"base": Qty("seeds planted", "count", 200, 1000, 20, kind="count.sample"),
                "pct": Qty("sprouted", "percent", 60, 95, 5, kind="percent.share")},
         text={"setup": "A seed testing lab plants {base} pepper seeds in trays. Within two weeks, {pct} of "
                        "the seeds sprout.",
               "base_def": "the number of pepper seeds planted",
               "new_def": "the number of seeds that do not sprout within two weeks"},
         sign=-1, model=("bluebook/t8.m1.7", "percentages/1.8"), note="germination tests use a few hundred "
                                                                      "seeds; pepper seed sprouts 60% to 95%"),
    Case("pc.food_science_lab.dried_apples", "s1", "percent", "science", "a food science lab",
         "dries apple slices",
         roles={"base": Qty("fresh mass", "gram", 500, 2000, 20, kind="mass.item.small"),
                "pct": Qty("mass lost", "percent", 60, 80, 5, kind="percent.change.moderate")},
         text={"setup": "A food science lab weighs out {base} of fresh apple slices. Drying the slices removes "
                        "water and lowers their mass by {pct}.",
               "base_def": "the mass of the fresh apple slices",
               "new_def": "the mass of the dried apple slices"},
         sign=-1, model=_DROP, note="fresh apples are about 85% water; drying removes 60% to 80% of their mass"),
    # ------------------------------------------------------------------- civic
    Case("pc.food_bank.december", "s1", "percent", "civic", "a food bank",
         "receives more donated food in December",
         roles={"base": Qty("November donations", "pound", 4000, 15000, 100, kind="mass.goods.period"),
                "pct": Qty("increase", "percent", 10, 60, 5, kind="percent.change.moderate")},
         text={"setup": "A food bank took in {base} of donated food in November. In December, it took in {pct} "
                        "more food, by weight, than in November.",
               "base_def": "the weight of food donated in November",
               "new_def": "the weight of food donated in December"},
         model=_COUNT_UP, note="a small food bank takes in about 2 to 8 tons a month; holiday giving adds "
                               "10% to 60%"),
    Case("pc.recycling_center.cardboard", "s1", "percent", "civic", "a recycling center",
         "collects less cardboard after the holidays",
         roles={"base": Qty("December cardboard", "ton", 8, 30, 1, kind="mass.goods.period"),
                "pct": Qty("decrease", "percent", 5, 25, 5, kind="percent.change.moderate")},
         text={"setup": "A recycling center collected {base} of cardboard in December. In January, the amount "
                        "of cardboard it collected was {pct} less than in December.",
               "base_def": "the amount of cardboard collected in December",
               "new_def": "the amount of cardboard collected in January"},
         sign=-1, model=_DROP, note="a county recycling center bales about 8 to 30 tons of cardboard a month; "
                                    "January is 5% to 25% lighter"),
    Case("pc.fire_department.calls", "s1", "percent", "civic", "a fire department",
         "answers more calls each year",
         roles={"base": Qty("calls in a year", "count", 1200, 4800, 100, kind="count.events.period"),
                "pct": Qty("increase", "percent", 3, 20, 1, kind="percent.change.moderate")},
         text={"setup": "A county fire department answered {base} emergency calls in the first year after it "
                        "opened a new station. The next year, the number of calls was {pct} higher.",
               "base_def": "the number of calls in the first year",
               "new_def": "the number of calls in the second year"},
         model=_COUNT_UP, note="a county department with a few stations answers about 1,200 to 4,800 calls a "
                               "year; growth is 3% to 20%"),
    Case("pc.animal_shelter.adoptions", "s1", "percent", "civic", "an animal shelter",
         "places more pets in homes",
         roles={"base": Qty("first-half adoptions", "count", 80, 300, 20, kind="count.animals.group"),
                "pct": Qty("increase", "percent", 5, 40, 5, kind="percent.change.moderate")},
         text={"setup": "An animal shelter found homes for {base} dogs and cats during the first half of the "
                        "year. During the second half of the year, adoptions rose by {pct}.",
               "base_def": "the number of adoptions in the first half of the year",
               "new_def": "the number of adoptions in the second half of the year"},
         model=_COUNT_UP, note="a county shelter places about 80 to 300 animals in six months; adoption events "
                               "add 5% to 40%"),
    Case("pc.parks_department.trail_budget", "s1", "percent", "civic", "a parks department",
         "has its trail budget cut",
         roles={"base": Qty("yearly budget", "dollar", 120000, 480000, 10000, kind="money.budget.organization"),
                "pct": Qty("cut", "percent", 2, 12, 1, kind="percent.change.moderate")},
         text={"setup": "A county parks department had a yearly budget of {base} for trail upkeep. For the "
                        "next year, that budget was cut by {pct}.",
               "base_def": "this year's trail budget", "new_def": "next year's trail budget"},
         sign=-1, model=_DROP, note="trail upkeep for a county system is about $120,000 to $480,000 a year; "
                                    "budget cuts are 2% to 12%"),
    # ------------------------------------------------------------------- money
    Case("pc.savings_account.interest", "s1", "percent", "money", "a saver",
         "earns interest in a savings account",
         roles={"base": Qty("deposit", "dollar", 500, 8000, 100, kind="money.savings"),
                "pct": Qty("yearly interest", "percent", 1, 5, "0.5", kind="percent.interest.year")},
         text={"setup": "A person deposits {base} in a savings account that pays {pct} interest per year. No "
                        "other money is put in or taken out.",
               "base_def": "the amount deposited", "new_def": "the balance of the account after one year"},
         model=("bluebook/t9.m2.16", "percentages/1.15"), note="a first savings account holds about $500 to "
                                                               "$8,000; savings rates are about 1% to 5%"),
    Case("pc.car_owner.depreciation", "s1", "percent", "money", "a car owner", "watches a car lose value",
         roles={"base": Qty("value at start of year", "dollar", 8000, 30000, 1000, kind="money.value.item"),
                "pct": Qty("yearly loss", "percent", 10, 25, 1, kind="percent.decay.year")},
         text={"setup": "A car was worth {base} at the start of the year. Over the year, its value dropped by "
                        "{pct}.",
               "base_def": "the car's value at the start of the year",
               "new_def": "the car's value at the end of the year"},
         sign=-1, model=("percentages/2.11",), note="a used car is worth about $8,000 to $30,000; cars lose "
                                                    "about 10% to 25% of their value a year"),
    Case("pc.credit_union.loan", "s1", "percent", "money", "a credit union", "lends money for one year",
         roles={"base": Qty("amount borrowed", "dollar", 2000, 20000, 500, kind="money.loan"),
                "pct": Qty("interest", "percent", 4, 12, 1, kind="percent.interest.year")},
         text={"setup": "A credit union lends {base} to a member for one year. At the end of the year, the "
                        "member repays the loan plus interest equal to {pct} of the amount borrowed.",
               "base_def": "the amount borrowed", "new_def": "the total amount the member repays"},
         model=("percentages/1.11", "percentages/1.15"), note="personal loans run about $2,000 to $20,000 at "
                                                              "about 4% to 12% a year"),
    Case("pc.retirement_account.market_drop", "s1", "percent", "money", "a retirement account",
         "loses value in a market downturn",
         roles={"base": Qty("starting balance", "dollar", 20000, 90000, 1000, kind="money.savings"),
                "pct": Qty("decrease", "percent", 2, 15, 1, kind="percent.change.moderate")},
         text={"setup": "A retirement account had a balance of {base} at the start of a month. A drop in the "
                        "stock market lowered the balance by {pct} during the month.",
               "base_def": "the balance at the start of the month",
               "new_def": "the balance at the end of the month"},
         sign=-1, model=_DROP, note="a mid-career retirement account holds about $20,000 to $90,000; a bad "
                                    "month takes 2% to 15%"),
    Case("pc.paycheck.withholding", "s1", "percent", "money", "a part-time cashier",
         "has taxes withheld from a paycheck",
         roles={"base": Qty("weekly pay before taxes", "dollar", 300, 900, 10, kind="wage.week"),
                "pct": Qty("withheld", "percent", 8, 20, 1, kind="percent.share")},
         text={"setup": "A part-time cashier earns {base} in one week before taxes. Of that amount, {pct} is "
                        "withheld for taxes.",
               "base_def": "the cashier's weekly pay before taxes",
               "new_def": "the cashier's take-home pay for the week"},
         sign=-1, model=_SHARE, note="part-time cashiers earn about $300 to $900 a week; withholding is about "
                                     "8% to 20%"),
    # -------------------------------------------------------------------- work
    Case("pc.warehouse.packer_raise", "s1", "percent", "work", "a warehouse worker", "gets a yearly raise",
         roles={"base": Qty("hourly wage", "dollar", 16, 28, "0.5", kind="wage.hour", per="hour"),
                "pct": Qty("raise", "percent", 2, 10, 2, kind="percent.change.moderate")},
         text={"setup": "A warehouse worker who packs orders earns {base} per hour. After one year on the job, "
                        "the worker's hourly wage increases by {pct}.",
               "base_def": "the worker's starting hourly wage",
               "new_def": "the worker's hourly wage after one year"},
         model=("bluebook/t6.m1.22", "percentages/2.10"), note="warehouse packers earn about $16 to $28 an hour; "
                                                               "yearly raises are 2% to 10%"),
    Case("pc.call_center.first_call", "s1", "percent", "work", "a call center",
         "solves most problems on the first call",
         roles={"base": Qty("calls on Monday", "count", 800, 3000, 100, kind="count.events.period"),
                "pct": Qty("resolved", "percent", 55, 90, 1, kind="percent.share")},
         text={"setup": "A call center answered {base} calls from customers on Monday. The problem was solved "
                        "during the first call for {pct} of those calls.",
               "base_def": "the number of calls answered on Monday",
               "new_def": "the number of Monday's calls that needed a second call"},
         sign=-1, model=_SHARE, note="a mid-size call center takes about 800 to 3,000 calls a day; first-call "
                                     "resolution is about 55% to 90%"),
    Case("pc.software_firm.salary", "s1", "percent", "work", "a software engineer", "gets a raise at a review",
         roles={"base": Qty("yearly salary", "dollar", 60000, 140000, 1000, kind="salary.year"),
                "pct": Qty("raise", "percent", 2, 8, "0.5", kind="percent.change.moderate")},
         text={"setup": "A software engineer's salary is {base} per year. At the yearly review, the engineer "
                        "receives a raise of {pct}.",
               "base_def": "the engineer's salary before the review",
               "new_def": "the engineer's salary after the raise"},
         model=("bluebook/t6.m1.22", "percentages/2.10"), note="software salaries run about $60,000 to $140,000; "
                                                               "review raises are 2% to 8%"),
    Case("pc.hinge_factory.new_machine", "s1", "percent", "work", "a hardware factory",
         "makes more parts with a faster machine",
         roles={"base": Qty("hinges per day", "count", 2000, 8000, 100, kind="rate.production.day"),
                "pct": Qty("increase", "percent", 5, 30, 1, kind="percent.change.moderate")},
         text={"setup": "A small factory makes {base} steel door hinges on a typical day. A faster stamping "
                        "machine raises its daily output by {pct}.",
               "base_def": "the number of hinges made each day before the new machine",
               "new_def": "the number of hinges made each day with the new machine"},
         model=_COUNT_UP, note="one stamping line makes a few thousand hinges a day; a faster press adds 5% to "
                               "30%"),
    Case("pc.staffing_agency.bill_rate", "s1", "percent", "work", "a staffing agency",
         "bills clients more than it pays workers",
         roles={"base": Qty("worker's hourly pay", "dollar", 15, 35, 1, kind="wage.hour", per="hour"),
                "pct": Qty("markup", "percent", 20, 50, 5, kind="percent.markup")},
         text={"setup": "A staffing agency pays a temporary office worker {base} per hour. The agency bills its "
                        "client {pct} more for each hour than it pays the worker.",
               "base_def": "the worker's hourly pay",
               "new_def": "the amount the agency bills the client for each hour"},
         model=("percentages/3.17",), note="temporary office work pays about $15 to $35 an hour; agency "
                                           "markups are 20% to 50%"),
    # --------------------------------------------------------------------- art
    Case("pc.art_gallery.painting_sale", "s1", "percent", "art", "an art gallery",
         "keeps part of each painting sale",
         roles={"base": Qty("sale price", "dollar", 400, 3000, 100, kind="money.value.item"),
                "pct": Qty("gallery's share", "percent", 30, 50, 5, kind="percent.share")},
         text={"setup": "A painter sells a painting through an art gallery for {base}. The gallery keeps {pct} "
                        "of the sale price, and the painter receives the rest.",
               "base_def": "the sale price of the painting",
               "new_def": "the amount the painter receives"},
         sign=-1, model=_SHARE, note="paintings by local artists sell for about $400 to $3,000; galleries keep "
                                     "30% to 50%"),
    Case("pc.potter.craft_fair_mugs", "s1", "percent", "art", "a potter", "raises the price of mugs",
         roles={"base": Qty("price of a mug", "dollar", 18, 40, 1, kind="price.craft_item"),
                "pct": Qty("increase", "percent", 5, 25, 5, kind="percent.change.moderate")},
         text={"setup": "A potter sells hand-thrown mugs at a craft fair for {base} each. At the next fair, the "
                        "potter raises the price of each mug by {pct}.",
               "base_def": "the old price of one mug", "new_def": "the new price of one mug"},
         model=_RISE, note="hand-thrown mugs sell for about $18 to $40 at craft fairs; potters raise prices 5% "
                           "to 25%"),
    Case("pc.community_theater.senior_tickets", "s1", "percent", "art", "a community theater",
         "sells tickets to seniors at a discount",
         roles={"base": Qty("adult ticket price", "dollar", 15, 45, 1, kind="price.ticket"),
                "pct": Qty("senior discount", "percent", 10, 30, 5, kind="percent.discount")},
         text={"setup": "An adult ticket to a play at a community theater costs {base}. Tickets for seniors "
                        "cost {pct} less than adult tickets.",
               "base_def": "the price of an adult ticket", "new_def": "the price of a senior ticket"},
         sign=-1, model=_DISCOUNT, note="community theater tickets are about $15 to $45; senior tickets are 10% "
                                        "to 30% less"),
    Case("pc.piano_teacher.lesson_rate", "s1", "percent", "art", "a piano teacher",
         "raises the hourly lesson rate",
         roles={"base": Qty("hourly rate", "dollar", 40, 90, 5, kind="rate.hourly.labor", per="hour"),
                "pct": Qty("increase", "percent", 5, 20, 5, kind="percent.change.moderate")},
         text={"setup": "A piano teacher charges {base} per hour for private lessons. In September, the teacher "
                        "raises the hourly rate by {pct}.",
               "base_def": "the hourly rate before September",
               "new_def": "the hourly rate starting in September"},
         model=_RISE, note="private piano lessons are about $40 to $90 an hour; teachers raise rates 5% to 20%"),
    Case("pc.photographer.returning_clients", "s1", "percent", "art", "a portrait photographer",
         "gives returning clients a discount",
         roles={"base": Qty("session price", "dollar", 150, 600, 25, kind="price.service.job"),
                "pct": Qty("returning client discount", "percent", 10, 25, 5, kind="percent.discount")},
         text={"setup": "A portrait photographer charges {base} for a one-hour family photo session. Returning "
                        "clients get {pct} off the price of a session.",
               "base_def": "the regular price of a session",
               "new_def": "the price of a session for a returning client"},
         sign=-1, model=_DISCOUNT, note="a one-hour family portrait session is about $150 to $600; loyalty "
                                        "discounts are 10% to 25%"),
    # ----------------------------------------------------------------- leisure
    Case("pc.bowling_alley.weekday_game", "s1", "percent", "leisure", "a bowling alley",
         "charges less per game on weekday afternoons",
         roles={"base": Qty("weekend price per game", "dollar", 4, 9, "0.25", kind="fee.per_use"),
                "pct": Qty("weekday discount", "percent", 20, 40, 4, kind="percent.discount")},
         text={"setup": "On weekends, a bowling alley charges {base} for each game. On weekday afternoons, the "
                        "price of a game is {pct} lower.",
               "base_def": "the weekend price of one game",
               "new_def": "the weekday afternoon price of one game"},
         sign=-1, model=_DISCOUNT, note="a game of bowling is about $4 to $9; weekday afternoons are 20% to 40% "
                                        "cheaper"),
    Case("pc.ski_area.holiday_lift_ticket", "s1", "percent", "leisure", "a ski area",
         "charges more for lift tickets on holidays",
         roles={"base": Qty("one-day ticket", "dollar", 60, 200, 5, kind="price.ticket"),
                "pct": Qty("holiday increase", "percent", 5, 20, 5, kind="percent.change.moderate")},
         text={"setup": "A one-day lift ticket at a ski area costs {base} on most days. On holidays, the ski "
                        "area charges {pct} more for a one-day ticket.",
               "base_def": "the usual price of a one-day lift ticket",
               "new_def": "the holiday price of a one-day lift ticket"},
         model=_RISE, note="one-day lift tickets are about $60 to $200; holiday prices are 5% to 20% higher"),
    Case("pc.movie_theater.matinee", "s1", "percent", "leisure", "a movie theater",
         "sells cheaper tickets for afternoon shows",
         roles={"base": Qty("evening ticket price", "dollar", 10, 18, "0.5", kind="price.ticket"),
                "pct": Qty("matinee discount", "percent", 20, 40, 2, kind="percent.discount")},
         text={"setup": "An evening ticket at a movie theater costs {base}. A ticket for an afternoon showing "
                        "of the same movie costs {pct} less.",
               "base_def": "the price of an evening ticket",
               "new_def": "the price of an afternoon ticket"},
         sign=-1, model=_DISCOUNT, note="evening movie tickets are about $10 to $18; matinees are 20% to 40% "
                                        "cheaper"),
    Case("pc.streaming_service.basic_plan", "s1", "percent", "leisure", "a video streaming service",
         "raises the price of its basic plan",
         roles={"base": Qty("monthly price", "dollar", 8, 22, 1, kind="fee.monthly"),
                "pct": Qty("increase", "percent", 5, 25, 5, kind="percent.change.moderate")},
         text={"setup": "A video streaming service charges {base} a month for its basic plan. The service "
                        "announces that the monthly price of the basic plan will rise by {pct}.",
               "base_def": "the current monthly price of the basic plan",
               "new_def": "the monthly price of the basic plan after the increase"},
         model=_RISE, note="basic streaming plans are about $8 to $22 a month; price rises are 5% to 25%"),
    # -------------------------------------------------------------------- tech
    Case("pc.phone_carrier.autopay", "s1", "percent", "tech", "a phone carrier",
         "discounts bills paid automatically",
         roles={"base": Qty("monthly charge", "dollar", 30, 90, 5, kind="fee.monthly"),
                "pct": Qty("autopay discount", "percent", 5, 15, 1, kind="percent.discount")},
         text={"setup": "A phone carrier charges {base} a month for one line with unlimited data. Customers "
                        "who sign up for automatic payments get {pct} off each monthly bill.",
               "base_def": "the regular monthly charge", "new_def": "the monthly charge with automatic payments"},
         sign=-1, model=_DISCOUNT, note="one unlimited line is about $30 to $90 a month; autopay saves 5% to "
                                        "15%"),
    Case("pc.computer_store.older_laptop", "s1", "percent", "tech", "a computer store",
         "lowers the price of an older laptop",
         roles={"base": Qty("launch price", "dollar", 500, 1800, 50, kind="price.electronics"),
                "pct": Qty("price cut", "percent", 10, 30, 1, kind="percent.discount")},
         text={"setup": "A computer store sold a laptop for {base} when the model first came out. When a newer "
                        "model arrived, the store lowered the older laptop's price by {pct}.",
               "base_def": "the price of the laptop when it came out",
               "new_def": "the price of the laptop after the newer model arrived"},
         sign=-1, model=_DISCOUNT, note="laptops launch at about $500 to $1,800; last year's model drops 10% to "
                                        "30%"),
    Case("pc.app_developer.downloads", "s1", "percent", "tech", "an app developer",
         "sees downloads grow after an update",
         roles={"base": Qty("first-month downloads", "count", 20000, 200000, 1000, kind="count.followers"),
                "pct": Qty("increase", "percent", 10, 80, 5, kind="percent.change.moderate")},
         text={"setup": "A fitness app was downloaded {base} times in its first month. In its second month, "
                        "after an update, downloads rose by {pct}.",
               "base_def": "the number of downloads in the first month",
               "new_def": "the number of downloads in the second month"},
         model=_COUNT_UP, note="a modest new app sees tens of thousands to a few hundred thousand downloads a "
                               "month"),
    Case("pc.news_website.january_visits", "s1", "percent", "tech", "a local news website",
         "gets fewer visits after the holidays",
         roles={"base": Qty("December visits", "count", 50000, 400000, 1000, kind="count.followers"),
                "pct": Qty("decrease", "percent", 5, 30, 1, kind="percent.change.moderate")},
         text={"setup": "A local news website had {base} visits in December. In January, the number of visits "
                        "to the website fell by {pct}.",
               "base_def": "the number of visits in December",
               "new_def": "the number of visits in January"},
         sign=-1, model=_DROP, note="a local news site gets about 50,000 to 400,000 visits a month; traffic "
                                    "swings 5% to 30%"),
    Case("pc.game_store.console_sale", "s1", "percent", "tech", "a video game store",
         "takes a holiday discount off consoles",
         roles={"base": Qty("regular price", "dollar", 250, 500, 10, kind="price.electronics"),
                "pct": Qty("holiday discount", "percent", 10, 25, 5, kind="percent.discount")},
         text={"setup": "A game console sells for {base} at a video game store. During a holiday sale, the "
                        "store takes {pct} off the price of the console.",
               "base_def": "the regular price of the console",
               "new_def": "the holiday sale price of the console"},
         sign=-1, model=_DISCOUNT, note="game consoles cost about $250 to $500; holiday sales take 10% to 25% "
                                        "off"),
    # ---------------------------------------------------------------- shipping
    Case("pc.parcel_carrier.ground_rate", "s1", "percent", "shipping", "a parcel carrier",
         "raises the price of ground shipping",
         roles={"base": Qty("shipping price", "dollar", 12, 40, 1, kind="fee.delivery"),
                "pct": Qty("increase", "percent", 3, 12, 1, kind="percent.change.moderate")},
         text={"setup": "A parcel carrier charges {base} to ship a 20-pound box by ground. In January, the "
                        "carrier raises that price by {pct}.",
               "base_def": "the price of shipping the box before January",
               "new_def": "the price of shipping the box starting in January"},
         model=_RISE, note="ground shipping for a 20-pound box is about $12 to $40; carriers raise rates 3% to "
                           "12% a year"),
    Case("pc.container_port.april_volume", "s1", "percent", "shipping", "a container port",
         "handles more shipping containers in spring",
         roles={"base": Qty("March containers", "count", 20000, 80000, 1000, kind="count.events.period"),
                "pct": Qty("increase", "percent", 2, 20, 1, kind="percent.change.moderate")},
         text={"setup": "A container port handled {base} shipping containers in March. In April, the number of "
                        "containers it handled was {pct} higher than in March.",
               "base_def": "the number of containers handled in March",
               "new_def": "the number of containers handled in April"},
         model=_COUNT_UP, note="a mid-size port handles about 20,000 to 80,000 containers a month; monthly "
                               "swings are 2% to 20%"),
    Case("pc.fulfillment_center.holiday_orders", "s1", "percent", "shipping", "a fulfillment center",
         "ships more orders in December",
         roles={"base": Qty("orders per day", "count", 1500, 6000, 100, kind="rate.production.day"),
                "pct": Qty("increase", "percent", 20, 80, 5, kind="percent.change.moderate")},
         text={"setup": "A fulfillment center ships {base} orders on a typical day in October. On a typical "
                        "day in December, it ships {pct} more orders than that.",
               "base_def": "the number of orders shipped on a typical October day",
               "new_def": "the number of orders shipped on a typical December day"},
         model=_COUNT_UP, note="a regional fulfillment center ships a few thousand orders a day; December adds "
                               "20% to 80%"),
    Case("pc.freight_hauler.weight_limit", "s1", "percent", "shipping", "a freight hauler",
         "lightens a load for a road with a weight limit",
         roles={"base": Qty("cargo weight", "pound", 20000, 40000, 500, kind="mass.load"),
                "pct": Qty("cargo removed", "percent", 5, 25, 1, kind="percent.change.moderate")},
         text={"setup": "A freight hauler's trailer is loaded with {base} of cargo. To use a road with a weight "
                        "limit, the hauler removes {pct} of the cargo.",
               "base_def": "the weight of the cargo before any is removed",
               "new_def": "the weight of the cargo left on the trailer"},
         sign=-1, model=("percentages/3.14",), note="a loaded semitrailer carries about 20,000 to 40,000 pounds "
                                                    "of cargo; a posted limit may force 5% to 25% off"),
    Case("pc.courier.late_packages", "s1", "percent", "shipping", "a courier company", "tracks late deliveries",
         roles={"base": Qty("packages delivered", "count", 400, 1600, 100, kind="count.events.period"),
                "pct": Qty("late", "percent", 1, 12, 1, kind="percent.share")},
         text={"setup": "A courier company delivered {base} packages on Friday. Of those packages, {pct} "
                        "arrived later than promised.",
               "base_def": "the number of packages delivered on Friday",
               "new_def": "the number of Friday's packages that arrived on time"},
         sign=-1, model=_SHARE, note="a local courier delivers about 400 to 1,600 packages a day; 1% to 12% "
                                     "arrive late"),
    # ------------------------------------------------------------- agriculture
    Case("pc.apple_orchard.yield_per_acre", "s1", "percent", "agriculture", "an apple orchard",
         "harvests more apples per acre",
         roles={"base": Qty("bushels per acre", "count", 120, 240, 20, kind="rate.harvest.acre", per="acre"),
                "pct": Qty("increase", "percent", 5, 30, 5, kind="percent.change.moderate")},
         text={"setup": "An apple orchard harvested {base} bushels of apples per acre last fall. This fall, a "
                        "new pruning method raised the harvest per acre by {pct}.",
               "base_def": "last fall's harvest, in bushels per acre",
               "new_def": "this fall's harvest, in bushels per acre"},
         model=_COUNT_UP, note="apple orchards yield about 120 to 240 bushels an acre (higher on dense "
                               "plantings); better pruning adds 5% to 30%"),
    Case("pc.dairy.milk_output", "s1", "percent", "agriculture", "a dairy", "produces more milk with new feed",
         roles={"base": Qty("milk per day", "gallon", 800, 3000, 100, kind="volume.liquid.period"),
                "pct": Qty("increase", "percent", 2, 15, 1, kind="percent.change.moderate")},
         text={"setup": "The cows at a dairy produce {base} of milk each day. After a change in their feed, the "
                        "daily amount of milk rises by {pct}.",
               "base_def": "the daily amount of milk before the change in feed",
               "new_def": "the daily amount of milk after the change in feed"},
         model=_COUNT_UP, note="a dairy of 100 to 400 cows gives about 800 to 3,000 gallons a day; a better "
                               "ration adds 2% to 15%"),
    Case("pc.cattle_ranch.herd", "s1", "percent", "agriculture", "a cattle ranch", "grows its herd",
         roles={"base": Qty("starting herd", "count", 200, 900, 20, kind="count.animals.group"),
                "pct": Qty("increase", "percent", 5, 25, 5, kind="percent.change.moderate")},
         text={"setup": "A cattle ranch had a herd of {base} cattle at the start of the year. By the end of the "
                        "year, the size of the herd had grown by {pct}.",
               "base_def": "the size of the herd at the start of the year",
               "new_def": "the size of the herd at the end of the year"},
         model=_COUNT_UP, note="a family cattle ranch runs about 200 to 900 head; a good calving year grows the "
                               "herd 5% to 25%"),
    Case("pc.beekeeper.honey_jar", "s1", "percent", "agriculture", "a beekeeper", "raises the price of honey",
         roles={"base": Qty("price of a jar", "dollar", 8, 16, "0.5", kind="price.grocery"),
                "pct": Qty("increase", "percent", 4, 20, 2, kind="percent.change.moderate")},
         text={"setup": "A beekeeper sells a jar of wildflower honey at a roadside stand for {base}. After a dry "
                        "summer cut the honey harvest, the beekeeper raised the price of a jar by {pct}.",
               "base_def": "the price of a jar of honey before the dry summer",
               "new_def": "the price of a jar of honey after the dry summer"},
         model=_RISE, note="a one-pound jar of local honey sells for about $8 to $16; a short harvest raises "
                           "it 4% to 20%"),
    Case("pc.greenhouse.tomato_seedlings", "s1", "percent", "agriculture", "a greenhouse grower",
         "loses some seedlings before they are sold",
         roles={"base": Qty("seedlings started", "count", 2000, 8000, 100, kind="count.plants"),
                "pct": Qty("seedlings lost", "percent", 3, 15, 1, kind="percent.change.moderate")},
         text={"setup": "A greenhouse grower started {base} tomato seedlings in trays. Before the seedlings "
                        "could be sold, a fungus spread through the trays and {pct} of them were lost.",
               "base_def": "the number of seedlings started",
               "new_def": "the number of seedlings left to sell"},
         sign=-1, model=_DROP, note="a small greenhouse starts a few thousand tomato seedlings for spring sales; "
                                    "damping-off loses 3% to 15%"),
]
