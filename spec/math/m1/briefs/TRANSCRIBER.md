# m1 Bluebook transcriber brief (work item C1)

You transcribe one Bluebook practice test (`<n>`, given in your prompt) for math wave m1, repo /home/satgen/satbank. Read `spec/math/m1/RUNBOOK.md` section C1 and the "The transcript" section of `TOPIC-GUIDE.md` first. Look at `material/transcripts/circles.json` for the house transcription style (typeset math: π, ², ³, √, ≤, ≥, ×, −; a space before "?" after a lone variable as printed).

## Input
- `material/bluebook/pages/t<n>-p<NN>.png`: the math pages at 150 dpi, in order. Module 1 starts at the first page; module 1 is questions 1 to 27, module 2 is questions 1 to 27 after it. **Read every page image** with the Read tool (the questions are pictures).
- `material/bluebook/t<n>-math-answers.txt`: the official answer explanations as text. Check every answer against it.

## Output: `material/bluebook/t<n>.json`
`{"test": <n>, "items": [...]}` with exactly 54 items, ids `t<n>.m1.1` to `t<n>.m1.27` and `t<n>.m2.1` to `t<n>.m2.27`, each:
- `id`
- `topic`: one of the 19 slugs below, chosen from the mathematics (use the College Board domain and skill wording in the explanations if there is any).
- `format`: `"mcq"` or `"spr"` (student-produced response / grid-in).
- `stem`: exactly as printed, typos included, all sentences including the question. Write equations in the stem as printed.
- `options`: the four choices in printed order without the letter; `[]` for spr.
- `answer`: the letter for mcq; for spr every accepted value from the explanations, separated by comma and space (`"1.5, 3/2"`). Never put a comma inside a number.
- `answer_value`: the correct option's text for mcq; for spr the first accepted value.
- `figure`: one sentence describing the picture (graph axes, labels, marked values, shape), or null.
- `table`: rows, header row first, or null.
- `notes`: anything odd (picture-dependent item, image and explanation disagree, unreadable bit), else "".

Slugs (College Board skill): linear_equations_in_one_variable, linear_functions, linear_equations_in_two_variables, systems_of_linear_equations, linear_inequalities (Algebra); nonlinear_functions, nonlinear_equations_and_systems (nonlinear equations in one variable and systems in two variables), equivalent_expressions (Advanced Math); ratios_rates_proportions_and_units, percentages, one_variable_data, two_variable_data (models and scatterplots), probability (and conditional probability), sample_statistics_and_margin_of_error (inference), evaluating_statistical_claims (observational studies and experiments) (Problem-Solving and Data Analysis); area_and_volume, lines_angles_and_triangles, right_triangles_and_trigonometry, circles (Geometry and Trigonometry).

## Rules
- Write only `material/bluebook/t<n>.json`. Do not write `transcript.json` (the lead merges). No git, no checks to run, no requests to local ports, nothing in `server/`, `web/`, `spec/rw`, `satbank/`.
- Validate your file with a tiny python one-off: valid JSON, 54 unique ids, mcq has 4 options and a letter, spr has `[]`.
- No em dashes in notes or figure text (an em dash printed in a stem is transcribed as printed).

## Report (final message, short)
Counts by topic and format, any answer where image and explanations disagreed and how you resolved it, and items that depend on a printed picture.
