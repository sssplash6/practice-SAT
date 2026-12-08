"""scatter cases, writer W9 (wave s1): two measurements taken on each member of a group, with a linear trend.

Contract: satbank/scenarios/structures/scatter.py. Roles x and y (Qty: lo..hi is the believable spread of each
measurement across the members); sign +1 when y rises with x, -1 when it falls. Text: setup (a sentence that names
the scatterplot and both measurements, no numbers, no question), x_def, y_def, member_many (phrases).
The low ends of x and y belong together when sign is +1 (the high end of y when sign is -1), so the corners a
line of best fit runs between are real members. Kinds shared with data_set (count.occasions, score.test.points,
length.animal, area.home, price.rent.month, time.device.hours) are defined in data_set_w9.py; the reviewer moved
cases onto kinds other writers already define where those mean the same thing (length.training.week,
length.elevation and temp.liquid.f from initial_rate_w1.py, rate.heart.minute from rate_w2.py, size.file from
convert_w2.py).
"""
from .. import Case, Qty

NEW_KINDS = {
    "time.span.years": ("year", 0, 5000, "an age or a length of time in years: a child's age, a phone's age, "
                                         "years of work experience, a house's age, a tree's age (redwoods to "
                                         "about 2,000, bristlecone pines near 5,000)"),
    "mass.nutrient.serving": ("gram", 0, 150, "grams of protein, fat, sugar, fiber or carbohydrate in one serving "
                                              "or one menu item, as a nutrition label lists them"),
    "depth.water": ("foot", 0, 36000, "depth below the surface of a pond, a lake or the sea: ponds a few feet, "
                                      "deep lakes hundreds of feet, the deepest ocean trench about 36,000"),
    "length.lab.small": ("centimeter", "0.1", 200, "a length measured on a lab bench: how far a spring stretches, "
                                                   "a crystal, a mark on a ramp, up to about 2 meters"),
    "time.hours.day": ("hour", 0, 24, "hours in one day spent on something or given to something: hours of light, "
                                      "of sleep, of use; a day has 24"),
    "time.transit.days": ("day", "0.5", 60, "door-to-door time for a freight or parcel shipment: overnight to "
                                            "about a week by truck, up to about two months by sea"),
}

_PREDICT = ("two_variable_data/1.3", "bluebook/t7.m1.1")
_SLOPE = ("two_variable_data/3.4", "two_variable_data/3.8")
_FIT = ("two_variable_data/3.2", "two_variable_data/3.6")
_ASSOC = ("two_variable_data/1.13", "two_variable_data/1.10")

CASES = [
    # ---------------------------------------------------------------- agriculture
    Case("sc.grain_coop.rain_yield", "s1", "scatter", "agriculture", "a grain cooperative",
         "compares rainfall and wheat yields",
         roles={"x": Qty("rainfall", "inch", 8, 24, 1, kind="length.rain.total"),
                "y": Qty("yield", "count", 30, 70, 1, kind="rate.harvest.acre", per="acre")},
         text={"setup": "The scatterplot shows the growing-season rainfall and the wheat yield for each field in "
                        "a grain cooperative's study.",
               "x_def": "the growing-season rainfall, in inches, on a field",
               "y_def": "the wheat yield, in bushels per acre, of a field", "member_many": "fields"},
         model=_PREDICT, note="dryland wheat gets about 8 to 24 inches of rain and yields about 30 to 70 bushels "
                              "an acre, more with more rain"),
    Case("sc.apple_trees.age_harvest", "s1", "scatter", "agriculture", "an apple grower",
         "weighs each tree's harvest",
         roles={"x": Qty("age", "year", 3, 15, 1, kind="time.span.years"),
                "y": Qty("harvest", "pound", 40, 400, 10, kind="mass.produce")},
         text={"setup": "Each point on the scatterplot represents one apple tree in an orchard and shows the "
                        "tree's age and the weight of the apples it produced last fall.",
               "x_def": "the age, in years, of an apple tree",
               "y_def": "the weight, in pounds, of the apples a tree produced", "member_many": "trees"},
         model=("two_variable_data/1.17", "two_variable_data/3.6"),
         note="a semi-dwarf apple tree bears about 40 pounds at 3 years and up to about 400 at full bearing"),
    # ---------------------------------------------------------------- commerce
    Case("sc.electronics_store.tv_size_price", "s1", "scatter", "commerce", "an electronics store",
         "prices televisions by size",
         roles={"x": Qty("screen size", "inch", 24, 48, 1, kind="length.object.small"),
                "y": Qty("price", "dollar", 120, 650, 10, kind="price.electronics")},
         text={"setup": "The scatterplot shows the screen size and the price of each television on sale at an "
                        "electronics store.",
               "x_def": "the screen size, in inches, of a television, measured on the diagonal",
               "y_def": "the price, in dollars, of a television", "member_many": "televisions"},
         model=_FIT, note="24-inch to 48-inch televisions sell for about $100 to $650"),
    Case("sc.bicycle_shop.used_bike_prices", "s1", "scatter", "commerce", "a bicycle shop",
         "prices used bikes by age",
         roles={"x": Qty("age", "year", 1, 12, 1, kind="time.span.years"),
                "y": Qty("asking price", "dollar", 80, 600, 10, kind="money.value.item")},
         text={"setup": "A bicycle shop made a scatterplot of the age and the asking price of each used bike it "
                        "has for sale.",
               "x_def": "the age, in years, of a used bike",
               "y_def": "the asking price, in dollars, of a used bike", "member_many": "bikes"},
         sign=-1, model=("two_variable_data/2.8", "two_variable_data/3.6"),
         note="used adult bikes sell for about $600 when nearly new and under $100 after a decade"),
    # ---------------------------------------------------------------- food
    Case("sc.cereal_labels.sugar_calories", "s1", "scatter", "food", "a food scientist",
         "reads breakfast cereal labels",
         roles={"x": Qty("sugar", "gram", 1, 18, 1, kind="mass.nutrient.serving"),
                "y": Qty("calories", "calorie", 100, 220, 5, kind="count.calories.food")},
         text={"setup": "The scatterplot shows the grams of sugar and the number of calories in one serving of "
                        "each of several breakfast cereals.",
               "x_def": "the amount of sugar, in grams, in one serving of a cereal",
               "y_def": "the number of calories in one serving of a cereal", "member_many": "cereals"},
         model=("two_variable_data/3.8", "two_variable_data/1.6"),
         note="a serving of cereal has about 1 to 18 grams of sugar and 100 to 220 calories"),
    Case("sc.pizza_review.diameter_price", "s1", "scatter", "food", "a restaurant reviewer",
         "compares cheese pizzas",
         roles={"x": Qty("diameter", "inch", 8, 18, 1, kind="length.object.small"),
                "y": Qty("price", "dollar", 8, 24, "0.5", kind="price.meal")},
         text={"setup": "A restaurant reviewer recorded the diameter and the price of a plain cheese pizza at "
                        "each of several restaurants, as shown in the scatterplot.",
               "x_def": "the diameter, in inches, of a pizza",
               "y_def": "the price, in dollars, of a pizza", "member_many": "pizzas"},
         model=_FIT, note="cheese pizzas run from 8-inch personal pies near $8 to 18-inch pies near $24"),
    Case("sc.cafe.temperature_hot_drinks", "s1", "scatter", "food", "a cafe", "sells hot drinks",
         roles={"x": Qty("high temperature", "degree Fahrenheit", 30, 85, 1, kind="temp.air.f"),
                "y": Qty("hot drinks sold", "count", 60, 240, 1, kind="count.items.sold.day")},
         text={"setup": "The scatterplot shows the high temperature and the number of hot drinks a cafe sold on "
                        "each of several days.",
               "x_def": "the high temperature, in degrees Fahrenheit, on a day",
               "y_def": "the number of hot drinks the cafe sold that day", "member_many": "days"},
         sign=-1, model=_ASSOC, note="a busy cafe sells about 240 hot drinks on a freezing day and about 60 on a "
                                    "hot one"),
    # ---------------------------------------------------------------- travel
    Case("sc.flights.distance_time", "s1", "scatter", "travel", "a travel agent", "compares nonstop flights",
         roles={"x": Qty("distance", "mile", 200, 2400, 50, kind="length.trip.long"),
                "y": Qty("flight time", "hour", "0.5", "6.5", "0.25", kind="time.trip.hours")},
         text={"setup": "The scatterplot shows the distance and the scheduled flight time of each nonstop flight "
                        "leaving a regional airport on one day.",
               "x_def": "the distance, in miles, of a flight",
               "y_def": "the scheduled flight time, in hours, of a flight", "member_many": "flights"},
         model=_PREDICT, limits={"slope": ("0.0018", "0.003"), "intercept": ("0.2", "0.8")},
         note="jets cover about 450 to 500 miles an hour plus taxi time: 200 miles in about 1 hour, 2,400 miles "
              "in about 5.5; the y range is wider than one line so a fitted line keeps about 0.002 hour a mile "
              "and about half an hour of taxi time at 0 miles (fixer T6, blind solve)"),
    # ---------------------------------------------------------------- transport
    Case("sc.taxi.distance_fare", "s1", "scatter", "transport", "a taxi driver", "logs fares for one shift",
         roles={"x": Qty("distance", "mile", 1, 15, "0.5", kind="length.trip.local"),
                "y": Qty("fare", "dollar", 6, 40, "0.5", kind="fee.per_use")},
         text={"setup": "The scatterplot shows the distance and the fare for each of the rides a taxi driver gave "
                        "on one shift.",
               "x_def": "the distance, in miles, of a ride",
               "y_def": "the fare, in dollars, for a ride", "member_many": "rides"},
         model=("two_variable_data/1.15", "two_variable_data/3.2"),
         limits={"slope": ("1.5", "2.8"), "intercept": (2, 8), "spread": (0, "0.12")},
         note="taxi fares are about $3 to start plus $2 to $2.50 a mile, with time in traffic added; fares follow "
              "the meter closely, so a dot sits at most about $5 off the line (review T6 wave 2, blind solve)"),
    Case("sc.truck_rental.load_mpg", "s1", "scatter", "transport", "a moving truck rental company",
         "tracks fuel economy by load",
         roles={"x": Qty("cargo weight", "pound", 500, 4000, 100, kind="mass.load"),
                "y": Qty("fuel economy", "mile", 9, 16, "0.5", kind="rate.fuel.mpg", per="gallon")},
         text={"setup": "A moving truck rental company recorded the cargo weight and the fuel economy for each of "
                        "several one-way rentals, as shown in the scatterplot.",
               "x_def": "the weight, in pounds, of the cargo a truck carried",
               "y_def": "the fuel economy, in miles per gallon, of the truck on that trip",
               "member_many": "rentals"},
         sign=-1, model=_SLOPE, note="a 15-foot moving truck gets about 16 miles per gallon nearly empty and 9 or "
                                     "10 fully loaded"),
    # ---------------------------------------------------------------- sport
    Case("sc.swim_club.armspan_time", "s1", "scatter", "sport", "a swim club", "compares arm span and sprint times",
         roles={"x": Qty("arm span", "inch", 60, 78, 1, kind="length.person.height"),
                "y": Qty("time", "second", 52, 80, 1, kind="time.event.seconds")},
         text={"setup": "The scatterplot shows the arm span and the best 100-yard freestyle time of each swimmer on "
                        "a club team.",
               "x_def": "the arm span, in inches, of a swimmer",
               "y_def": "the best 100-yard freestyle time, in seconds, of a swimmer", "member_many": "swimmers"},
         sign=-1, model=_ASSOC, note="teen swimmers' arm spans are about 60 to 78 inches; their 100-yard freestyle "
                                     "times about 50 to 80 seconds"),
    Case("sc.running_club.mileage_finish", "s1", "scatter", "sport", "a running club",
         "compares training and race times",
         roles={"x": Qty("weekly distance", "mile", 10, 50, 1, kind="length.training.week"),
                "y": Qty("finish time", "minute", 85, 150, 1, kind="time.task.minutes")},
         text={"setup": "A running club made a scatterplot of each member's average weekly training distance and "
                        "finish time in a half marathon.",
               "x_def": "the average weekly training distance, in miles, of a runner",
               "y_def": "the half marathon finish time, in minutes, of a runner", "member_many": "runners"},
         sign=-1, model=_SLOPE, note="club runners train 10 to 50 miles a week and finish a half marathon in about "
                                     "85 to 150 minutes"),
    # ---------------------------------------------------------------- health
    Case("sc.pediatric_clinic.age_height", "s1", "scatter", "health", "a pediatric clinic",
         "measures children at checkups",
         roles={"x": Qty("age", "year", 2, 12, 1, kind="time.span.years"),
                "y": Qty("height", "inch", 34, 66, 1, kind="length.person.height")},
         text={"setup": "The scatterplot shows the age and the height of each child seen at a pediatric clinic on "
                        "one day.",
               "x_def": "the age, in years, of a child",
               "y_def": "the height, in inches, of a child", "member_many": "children"},
         model=("two_variable_data/2.7", "two_variable_data/1.3"),
         limits={"slope": (2, "3.2"), "intercept": (28, 34), "spread": (0, "0.12")},
         note="children grow from about 34 inches at age 2 to about 59 inches at age 12, about 2 to 2.5 inches a "
              "year: a fitted line keeps 2 to 2.5 inches a year (the templates draw at most 0.8 of the 3.2 the "
              "range gives) and 32 to 39 inches at age 2, and a child sits at most about 4 inches off the line "
              "(review T6 wave 2, blind solves T6 and W3)"),
    Case("sc.fitness_center.exercise_pulse", "s1", "scatter", "health", "a fitness center",
         "compares exercise and resting heart rate",
         roles={"x": Qty("exercise time", "minute", 30, 240, 10, kind="time.task.minutes"),
                "y": Qty("resting heart rate", "count", 56, 84, 1, kind="rate.heart.minute", per="minute")},
         text={"setup": "For a study, a fitness center recorded the weekly exercise time and the resting heart "
                        "rate of each of several members, as shown in the scatterplot.",
               "x_def": "the exercise time, in minutes per week, of a member",
               "y_def": "the resting heart rate, in beats per minute, of a member", "member_many": "members"},
         sign=-1, model=_SLOPE, note="adults who exercise 30 to 240 minutes a week have resting heart rates of "
                                    "about 55 to 85 beats per minute"),
    # ---------------------------------------------------------------- school
    Case("sc.test_prep.practice_scores", "s1", "scatter", "school", "a test prep course",
         "tracks practice tests and final scores",
         roles={"x": Qty("practice tests", "count", 1, 8, 1, kind="count.occasions"),
                "y": Qty("final score", "count", 60, 95, 1, kind="score.test.points")},
         text={"setup": "The scatterplot shows how many practice tests each learner in a test prep course took "
                        "and the learner's score on the final test.",
               "x_def": "the number of practice tests a learner took",
               "y_def": "the final test score, in points, of a learner", "member_many": "learners"},
         model=_FIT, note="a short course offers up to 8 practice tests; final scores out of 100 run 60 to 95"),
    # ---------------------------------------------------------------- home
    Case("sc.rental_agency.area_rent", "s1", "scatter", "home", "a rental agency",
         "lists apartments in one neighborhood",
         roles={"x": Qty("floor area", "square foot", 450, 1400, 10, kind="area.home"),
                "y": Qty("rent", "dollar", 900, 2400, 25, kind="price.rent.month")},
         text={"setup": "A rental agency made a scatterplot of the floor area and the monthly rent of each "
                        "apartment it lists in one neighborhood.",
               "x_def": "the floor area, in square feet, of an apartment",
               "y_def": "the monthly rent, in dollars, of an apartment", "member_many": "apartments"},
         model=("two_variable_data/3.6", "two_variable_data/1.15"),
         note="apartments of 450 to 1,400 square feet rent for about $900 to $2,400 a month"),
    # ---------------------------------------------------------------- build
    Case("sc.lumber_yard.length_price", "s1", "scatter", "build", "a lumber yard", "clears out hardwood boards",
         roles={"x": Qty("length", "foot", 6, 16, 1, kind="length.object.large"),
                "y": Qty("price", "dollar", 4, 22, "0.25", kind="price.material.unit")},
         text={"setup": "The scatterplot shows the length and the price of each hardwood board on a lumber yard's "
                        "clearance rack.",
               "x_def": "the length, in feet, of a board",
               "y_def": "the price, in dollars, of a board", "member_many": "boards"},
         model=_FIT, note="clearance hardwood boards 6 to 16 feet long sell for about $4 to $22"),
    Case("sc.painting_contractor.area_gallons", "s1", "scatter", "build", "a painting contractor",
         "tracks paint used per job",
         roles={"x": Qty("wall area", "square foot", 200, 1600, 50, kind="area.room"),
                "y": Qty("paint", "gallon", 1, 9, "0.5", kind="volume.container.small")},
         text={"setup": "A painting contractor recorded the wall area painted and the paint used on each of "
                        "several jobs, as shown in the scatterplot.",
               "x_def": "the wall area, in square feet, painted on a job",
               "y_def": "the amount of paint, in gallons, used on a job", "member_many": "jobs"},
         model=_SLOPE, limits={"intercept": (0, 1)},
         note="a gallon covers about 350 square feet per coat; two coats on 200 to 1,600 square feet take "
              "about 1 to 9 gallons, and a job with no wall to paint takes about none (blind solve W3f)"),
    # ---------------------------------------------------------------- nature
    Case("sc.lake_survey.depth_temperature", "s1", "scatter", "nature", "a lake research team",
         "measures water temperature by depth",
         roles={"x": Qty("depth", "foot", 2, 60, 1, kind="depth.water"),
                "y": Qty("water temperature", "degree Fahrenheit", 42, 76, 1, kind="temp.liquid.f")},
         text={"setup": "The scatterplot shows the water temperature a lake research team measured at several "
                        "depths in a deep lake on one summer afternoon.",
               "x_def": "the depth, in feet, below the surface",
               "y_def": "the water temperature, in degrees Fahrenheit, at that depth",
               "member_many": "measurements"},
         sign=-1, model=("bluebook/t7.m1.1", "two_variable_data/1.13"),
         note="a deep lake in summer is about 75 degrees at the surface and in the 40s at 60 feet"),
    Case("sc.fish_hatchery.length_weight", "s1", "scatter", "nature", "a fish hatchery", "measures rainbow trout",
         roles={"x": Qty("length", "inch", 12, 16, "0.5", kind="length.animal"),
                "y": Qty("weight", "ounce", 11, 30, 1, kind="mass.animal.small")},
         text={"setup": "A fish hatchery measured the length and the weight of each of several rainbow trout, as "
                        "shown in the scatterplot.",
               "x_def": "the length, in inches, of a trout",
               "y_def": "the weight, in ounces, of a trout", "member_many": "trout"},
         model=("two_variable_data/1.16", "two_variable_data/3.8"),
         note="a 12-inch rainbow trout weighs about 12 ounces and a 16-inch one about 28; weight grows with the cube "
              "of length, so the range is kept narrow enough to look linear"),
    Case("sc.snow_survey.elevation_depth", "s1", "scatter", "nature", "a snow survey team",
         "measures snow depth on a mountain",
         roles={"x": Qty("elevation", "foot", 5000, 10000, 100, kind="length.elevation"),
                "y": Qty("snow depth", "inch", 10, 90, 1, kind="length.snow.depth")},
         text={"setup": "The scatterplot shows the elevation and the snow depth at each site a snow survey team "
                        "visited in early March.",
               "x_def": "the elevation, in feet, of a site",
               "y_def": "the snow depth, in inches, at a site", "member_many": "sites"},
         model=_PREDICT, note="in a snowy mountain range, March snow depth runs from about 10 inches at 5,000 feet "
                              "to about 90 at 10,000"),
    # ---------------------------------------------------------------- science
    Case("sc.physics_lab.spring_stretch", "s1", "scatter", "science", "a physics lab",
         "hangs masses from a spring",
         roles={"x": Qty("mass", "gram", 50, 500, 10, kind="mass.item.small"),
                "y": Qty("stretch", "centimeter", 1, 21, "0.5", kind="length.lab.small")},
         text={"setup": "A physics lab hung different masses from a spring and measured how far the spring "
                        "stretched each time. The scatterplot shows the results.",
               "x_def": "the mass, in grams, hung from the spring",
               "y_def": "the stretch, in centimeters, of the spring", "member_many": "trials"},
         model=("two_variable_data/2.2", "two_variable_data/3.4"),
         limits={"slope": ("0.03", "0.045"), "intercept": (0, 1)},
         note="a classroom spring stretches about 4 centimeters per 100 grams, and about 0 with no mass hung "
              "(fixer T6, blind solve)"),
    Case("sc.food_lab.dissolve_temperature", "s1", "scatter", "science", "a food chemistry lab",
         "dissolves sugar cubes in water",
         roles={"x": Qty("water temperature", "degree Fahrenheit", 40, 185, 5, kind="temp.liquid.f"),
                "y": Qty("time", "second", 20, 180, 5, kind="time.event.seconds")},
         text={"setup": "A food chemistry lab timed how long a sugar cube took to dissolve in water at different "
                        "temperatures, as shown in the scatterplot.",
               "x_def": "the temperature, in degrees Fahrenheit, of the water",
               "y_def": "the time, in seconds, the sugar cube took to dissolve", "member_many": "trials"},
         sign=-1, model=("bluebook/t7.m1.20", "two_variable_data/1.14"),
         note="a stirred sugar cube dissolves in about 3 minutes in cold water and about 20 seconds near boiling; "
              "water to 185 degrees, so the chart's axis and its line stop at 200, under boiling (review T6 wave 2)"),
    Case("sc.botany_lab.light_growth", "s1", "scatter", "science", "a botany lab", "grows basil under lights",
         roles={"x": Qty("light", "hour", 8, 16, 1, kind="time.hours.day"),
                "y": Qty("growth", "centimeter", 1, 6, "0.5", kind="rate.growth.plant.week", per="week")},
         text={"setup": "A botany lab grew basil plants under lights left on for different numbers of hours each "
                        "day. The scatterplot shows each plant's daily hours of light and its growth over one week.",
               "x_def": "the number of hours of light a plant received each day",
               "y_def": "the growth, in centimeters per week, of a plant", "member_many": "plants"},
         model=_PREDICT, note="young basil grows about 1 to 6 centimeters a week under 8 to 16 hours of light"),
    # ---------------------------------------------------------------- civic
    Case("sc.library_system.hours_visits", "s1", "scatter", "civic", "a library system",
         "compares branch hours and visits",
         roles={"x": Qty("hours open", "hour", 20, 60, 1, kind="time.work.hours.week"),
                "y": Qty("visits", "count", 300, 2400, 10, kind="count.people.event")},
         text={"setup": "The scatterplot shows the number of hours each branch of a library system is open per "
                        "week and the number of visits the branch had last week.",
               "x_def": "the number of hours a branch is open each week",
               "y_def": "the number of visits to a branch in one week", "member_many": "branches"},
         model=_ASSOC, note="branch libraries open 20 to 60 hours a week and log a few hundred to a few thousand "
                            "visits"),
    Case("sc.fire_department.distance_response", "s1", "scatter", "civic", "a fire department",
         "times its responses",
         roles={"x": Qty("distance", "mile", "0.5", 8, "0.5", kind="length.trip.local"),
                "y": Qty("response time", "minute", 3, 14, 1, kind="time.task.minutes")},
         text={"setup": "The scatterplot shows the distance from the station and the response time for each call "
                        "a fire department answered last month.",
               "x_def": "the distance, in miles, from the station to a call",
               "y_def": "the response time, in minutes, for a call", "member_many": "calls"},
         model=_PREDICT, note="engines reach calls half a mile away in about 3 minutes and 8 miles away in about 14"),
    # ---------------------------------------------------------------- money
    Case("sc.engineering_firm.experience_salary", "s1", "scatter", "money", "an engineering firm",
         "pays engineers by experience",
         roles={"x": Qty("experience", "year", 1, 20, 1, kind="time.span.years"),
                "y": Qty("salary", "dollar", 52000, 118000, 500, kind="salary.year")},
         text={"setup": "The scatterplot shows the years of experience and the annual salary of each engineer at "
                        "an engineering firm.",
               "x_def": "the experience, in years, of an engineer",
               "y_def": "the annual salary, in dollars, of an engineer", "member_many": "engineers"},
         model=("two_variable_data/3.6", "two_variable_data/3.1"),
         note="engineers earn about $55,000 starting and about $115,000 after 20 years"),
    Case("sc.restaurant.hours_pay", "s1", "scatter", "money", "a restaurant manager",
         "compares servers' hours and pay",
         roles={"x": Qty("hours worked", "hour", 10, 40, 1, kind="time.work.hours.week"),
                "y": Qty("weekly pay", "dollar", 180, 900, 5, kind="wage.week")},
         text={"setup": "For each server at a restaurant, the scatterplot shows the hours worked last week and the "
                        "server's total pay, including tips, for that week.",
               "x_def": "the number of hours a server worked in the week",
               "y_def": "the total pay, in dollars, of a server for the week", "member_many": "servers"},
         model=_SLOPE, note="servers earn about $15 to $25 an hour with tips, so 10 to 40 hours pay about $180 to "
                            "$900"),
    # ---------------------------------------------------------------- work
    Case("sc.distribution_center.experience_rate", "s1", "scatter", "work", "a distribution center",
         "tracks packers' speed",
         roles={"x": Qty("experience", "year", "0.5", 10, "0.5", kind="time.span.years"),
                "y": Qty("packing rate", "count", 40, 110, 1, kind="rate.production.hour", per="hour")},
         text={"setup": "A distribution center made a scatterplot of each packer's experience and the number of "
                        "packages the packer handles per hour.",
               "x_def": "the experience, in years, of a packer",
               "y_def": "the number of packages a packer handles per hour", "member_many": "packers"},
         model=_SLOPE, note="new packers handle about 40 packages an hour; experienced ones about 100"),
    Case("sc.lawn_care.area_time", "s1", "scatter", "work", "a lawn care company", "mows yards on a route",
         roles={"x": Qty("lawn area", "square foot", 2000, 12000, 100, kind="area.garden"),
                "y": Qty("mowing time", "minute", 15, 75, 1, kind="time.task.minutes")},
         text={"setup": "The scatterplot shows the lawn area and the mowing time for each yard a lawn care crew "
                        "mowed on Thursday.",
               "x_def": "the area, in square feet, of a lawn",
               "y_def": "the time, in minutes, the crew took to mow a lawn", "member_many": "lawns"},
         model=_FIT, note="a crew with a walk-behind mower covers about 10,000 square feet an hour plus setup "
                          "time"),
    # ---------------------------------------------------------------- art
    Case("sc.art_gallery.width_price", "s1", "scatter", "art", "an art gallery", "prices paintings by size",
         roles={"x": Qty("width", "inch", 12, 48, 1, kind="length.object.small"),
                "y": Qty("price", "dollar", 150, 1200, 25, kind="money.value.item")},
         text={"setup": "The scatterplot shows the width and the price of each painting in an art gallery's show "
                        "of one artist's work.",
               "x_def": "the width, in inches, of a painting",
               "y_def": "the price, in dollars, of a painting", "member_many": "paintings"},
         model=_FIT, note="a regional painter's canvases sell for about $150 small to $1,200 at four feet wide"),
    Case("sc.ceramics_studio.clay_height", "s1", "scatter", "art", "a ceramics studio",
         "throws vases from weighed clay",
         roles={"x": Qty("clay", "pound", 1, 4, "0.25", kind="mass.item.small"),
                "y": Qty("height", "inch", 4, 12, "0.5", kind="length.object.small")},
         text={"setup": "At a ceramics studio, each vase was thrown from a weighed ball of clay. The scatterplot "
                        "shows the weight of the clay and the finished height of each vase.",
               "x_def": "the weight, in pounds, of the clay used for a vase",
               "y_def": "the height, in inches, of a finished vase", "member_many": "vases"},
         model=("two_variable_data/1.6", "two_variable_data/3.8"),
         note="1 to 4 pounds of clay throws a vase about 4 to 12 inches tall"),
    # ---------------------------------------------------------------- leisure
    Case("sc.water_park.temperature_visitors", "s1", "scatter", "leisure", "a water park",
         "counts visitors on hot days",
         roles={"x": Qty("high temperature", "degree Fahrenheit", 68, 98, 1, kind="temp.air.f"),
                "y": Qty("visitors", "count", 400, 2600, 10, kind="count.people.event")},
         text={"setup": "The scatterplot shows the high temperature and the number of visitors at a water park on "
                        "each of several summer days.",
               "x_def": "the high temperature, in degrees Fahrenheit, on a day",
               "y_def": "the number of visitors to the water park that day", "member_many": "days"},
         model=("two_variable_data/3.4", "two_variable_data/1.10"),
         note="a mid-size water park draws a few hundred visitors on a cool day and over 2,000 on a hot one"),
    Case("sc.guidebook.trail_length_time", "s1", "scatter", "leisure", "a hiking guidebook",
         "lists trails and hiking times",
         roles={"x": Qty("length", "mile", 1, 12, "0.5", kind="length.trail"),
                "y": Qty("hiking time", "hour", "0.5", 8, "0.25", kind="time.trip.hours")},
         text={"setup": "The scatterplot shows the length and the typical hiking time of each trail described in "
                        "a hiking guidebook.",
               "x_def": "the length, in miles, of a trail",
               "y_def": "the typical hiking time, in hours, for a trail", "member_many": "trails"},
         model=_PREDICT, limits={"slope": ("0.42", "0.7"), "intercept": (0, 1), "spread": (0, "0.15")},
         note="hikers cover about 2 miles an hour, slower on steep trails; a fitted line keeps 1.5 to 2.4 miles "
              "an hour and under an hour at 0 miles (fixer T6, blind solve)"),
    Case("sc.ski_resort.snowfall_tickets", "s1", "scatter", "leisure", "a ski resort",
         "sells lift tickets after snowfall",
         roles={"x": Qty("snowfall", "inch", 1, 30, 1, kind="length.snow.depth"),
                "y": Qty("lift tickets", "count", 800, 4000, 50, kind="count.people.event")},
         text={"setup": "The scatterplot shows, for each of several winter weekends, the snowfall at a ski resort in "
                        "the week before the weekend and the number of lift tickets the resort sold that Saturday.",
               "x_def": "the snowfall, in inches, in the week before a weekend",
               "y_def": "the number of lift tickets sold on the Saturday of that weekend",
               "member_many": "weekends"},
         model=_ASSOC, note="a mid-size ski area sells about 800 to 4,000 lift tickets on a Saturday, more after "
                            "fresh snow"),
    # ---------------------------------------------------------------- tech
    Case("sc.software_updates.size_time", "s1", "scatter", "tech", "a software company",
         "times update downloads",
         roles={"x": Qty("file size", "megabyte", 50, 900, 10, kind="size.file"),
                "y": Qty("download time", "second", 10, 180, 5, kind="time.event.seconds")},
         text={"setup": "A software company timed the download of each of several update files on one office "
                        "connection, as shown in the scatterplot.",
               "x_def": "the size, in megabytes, of a file",
               "y_def": "the download time, in seconds, of a file", "member_many": "files"},
         model=_FIT, note="an office line moves about 5 to 6 megabytes a second, so 50 to 900 megabytes take "
                          "about 10 to 180 seconds"),
    Case("sc.phone_repair.age_battery", "s1", "scatter", "tech", "a phone repair shop",
         "checks batteries of older phones",
         roles={"x": Qty("age", "year", "0.5", 5, "0.5", kind="time.span.years"),
                "y": Qty("battery life", "hour", 8, 20, "0.5", kind="time.device.hours")},
         text={"setup": "The scatterplot shows the age of each phone brought to a repair shop in one week and how "
                        "many hours its battery lasted on a full charge.",
               "x_def": "the age, in years, of a phone",
               "y_def": "the battery life, in hours, of a phone", "member_many": "phones"},
         sign=-1, model=_SLOPE, note="a phone battery lasts about 20 hours when new and loses capacity each year"),
    # ---------------------------------------------------------------- shipping
    Case("sc.shipping_store.weight_cost", "s1", "scatter", "shipping", "a shipping store",
         "charges by package weight",
         roles={"x": Qty("weight", "pound", 1, 30, 1, kind="mass.package"),
                "y": Qty("shipping cost", "dollar", 8, 60, "0.5", kind="fee.delivery")},
         text={"setup": "The scatterplot shows the weight and the shipping cost of each package a shipping store "
                        "sent out one afternoon.",
               "x_def": "the weight, in pounds, of a package",
               "y_def": "the shipping cost, in dollars, of a package", "member_many": "packages"},
         model=("two_variable_data/2.11", "two_variable_data/1.15"),
         note="ground shipping costs about $8 for a 1-pound box and $50 to $60 for 30 pounds"),
    Case("sc.freight_broker.distance_days", "s1", "scatter", "shipping", "a freight broker",
         "arranges truckload shipments",
         roles={"x": Qty("distance", "mile", 200, 2800, 50, kind="length.trip.long"),
                "y": Qty("delivery time", "day", 1, 6, "0.5", kind="time.transit.days")},
         text={"setup": "A freight broker made a scatterplot of the distance and the delivery time for each "
                        "truckload shipment it arranged last month.",
               "x_def": "the distance, in miles, a shipment traveled",
               "y_def": "the delivery time, in days, of a shipment", "member_many": "shipments"},
         model=_FIT, note="a truck covers about 500 miles a day, so 200 to 2,800 miles take about 1 to 6 days"),
    # ---------------------------------------------------------------- travel, home (added to reach 40)
    Case("sc.rail_line.distance_fare", "s1", "scatter", "travel", "a regional rail line",
         "sets fares by distance",
         roles={"x": Qty("distance", "mile", 20, 180, 5, kind="length.trip.long"),
                "y": Qty("fare", "dollar", 8, 60, "0.5", kind="price.ticket")},
         text={"setup": "A regional rail line made a scatterplot of the distance from its main terminal to each "
                        "station on the line and the adult fare to that station.",
               "x_def": "the distance, in miles, from the terminal to a station",
               "y_def": "the adult fare, in dollars, to a station", "member_many": "stations"},
         model=("two_variable_data/2.8", "two_variable_data/1.3"),
         limits={"intercept": (3, 12), "spread": (0, "0.1")},
         note="regional rail fares run about $8 for short trips to about $60 for 180 miles; fares are set by "
              "distance, so a station sits at most about $5 off the line (review T6 wave 2, blind solve)"),
    Case("sc.energy_audit.house_age_heating", "s1", "scatter", "home", "an energy auditor",
         "compares house age and heating cost",
         roles={"x": Qty("age", "year", 5, 80, 1, kind="time.span.years"),
                "y": Qty("heating cost", "dollar", 600, 2200, 10, kind="money.budget.household")},
         text={"setup": "The scatterplot shows the age and last winter's heating cost of each house an energy "
                        "auditor inspected this year.",
               "x_def": "the age, in years, of a house",
               "y_def": "the heating cost, in dollars, of a house last winter", "member_many": "houses"},
         model=_ASSOC, note="winter heating bills run about $600 for a newer, tight house to $2,200 for an old, "
                            "drafty one"),
]
