# Task 3 blind solver brief (one fresh agent per topic group; never a writer or reviewer of it)

You solve rendered SAT math items the way a strong student would, from the page alone, to find items that have
no answer, two answers, an answer the page does not support, or numbers a student would find odd. You are given
one file, `items.md` (40 items per new template), by your reviewer. Repo `/home/satgen/satbank`.

## Rules
- Read only `items.md`. **Do not open `key.json`**, the templates, the scenario library or any other file of the
  repo about these items. Do not run the generator. A calculator (python arithmetic) is fine.
- No git, no network, no em dash in your answer file. Nothing to edit in the repo.

## Do, for every item
1. Solve it. Multiple choice: give the letter. Grid-in: give the value as a student would enter it.
2. Flag it if any of these holds (one or more, with one line why):
   - `none`: no option is correct (or the grid-in has no answer the page supports);
   - `two`: more than one option is correct;
   - `page`: the question cannot be answered from the text and the figure or table alone;
   - `odd`: a number, unit or situation a student would find unrealistic or strange (a $900 hourly rate, "1 feet",
     a 300-pound pumpkin pie, a ramp steeper than stairs);
   - `voice`: wording a student would stumble on (an article or plural wrong, a sentence that does not follow, a
     unit in the question that does not match the stem);
   - `giveaway`: the answer can be found by elimination without the mathematics.
3. Note your confidence (sure / likely / guess).

## Output
Write `answers.md` next to `items.md` (one line per item: `Q001  C  sure` or `Q007  12.5  likely  odd: ...`), then
report: items solved, how many flagged by kind, and the 5 most serious flags in full. Your reviewer compares your
answers with the key.
