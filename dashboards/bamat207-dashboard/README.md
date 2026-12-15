# BAMAT207 Probability and Statistics - illustrated study dashboard (Modules 1 and 2)

Flask app, paper-coloured light theme, KaTeX bundled offline in `static/katex/`.

## Run
    pip install -r requirements.txt
    python app.py            # http://127.0.0.1:5007
`app.py` exposes `app` (hub-mountable) and uses only `url_for` / relative links.

## Routes
`/` dashboard (full syllabus tree, topics expand into subtopics, Expand/Collapse all) - `/module/<n>` notes
(1 and 2 are built; 3-6 show a "not built yet" page with the official syllabus text) - `/recap` (placeholder)
- `/quiz`, `POST /quiz/start` (hidden until a bank exists).

## What is in Module 1 (9 h in the syllabus)
5 topics, 19 subtopics: Basic Probability; Random Variables and Distributions; Joint Distributions;
Expectation and Variance; Functions of One-Dimensional Random Variables. 20 inline SVG figures, 30 worked examples,
each with an independent check, Definition / Why / Worked example / Misconception / Try-it boxes, per-section summary tables, self-test checklist.

## What is in Module 2 (8 h in the syllabus)
4 topics, 16 subtopics: Discrete distributions (Bernoulli, binomial, geometric, negative binomial, Poisson); Continuous
distributions (uniform, normal, exponential, gamma, Weibull); Central Limit Theorem (sample mean, the theorem, normal
approximation with continuity correction); Sampling distributions, concept only (chi-square, t, F). 20 figures, 19 worked-example
boxes (several with more than one part), each with an independent check; every number is re-computed in `scripts/check_numbers_m2.py`.
Figures: `scripts/make_figures_m2.py` (pdfs/PMFs computed with scipy). Conventions stated in the notes: geometric and negative
binomial count *trials*; gamma uses shape and *rate*; Weibull uses shape k and scale s.

## What is in Module 3 (9 h in the syllabus)
Full module, 4 topics / 11 subtopics: hypotheses (null/alternative, simple/composite), Type I/II errors, significance and power,
the test procedure with critical region and p-value; Z, t (one-sample, pooled, paired) and F tests; chi-square goodness of fit
and independence; confidence intervals (construction, interpretation, link to tests, sample size). 19 figures and 18 worked-example
boxes, each with an independent check (scipy, exact binomial, simulation, reciprocal/duality identities); every number is re-computed
in `scripts/check_numbers_m3.py`. Figures: `scripts/make_figures_m3.py`. Notes quote real simulation runs only. Honest limits: the
proportion example sits at the edge of the normal-approximation rule and the notes say so; non-parametric tests and the lab are not covered.

## What is in Module 4 (9 h in the syllabus)
Full module, 4 topics / 14 subtopics: Pearson and Spearman correlation (with ties), multiple and partial correlation; simple linear
regression (model and assumptions, least squares derivation, inference, ANOVA identity, CI versus prediction interval); multiple
regression (matrix form, partial effects, overall F, t-tests, adjusted R-squared); diagnostics and validation (residual plots, Q-Q,
Durbin-Watson, leverage and Cook's distance, VIF, hold-out, k-fold and leave-one-out). 23 figures and 16 worked-example boxes with
independent checks (scipy, hat-matrix shortcut versus brute-force refits, residual-on-residual identities, simulations). Every number is
re-computed in `scripts/check_numbers_m4.py`; figures from `scripts/make_figures_m4.py`. All data sets are small teaching data made up for
the notes (plus Anscombe's published quartet). Not covered: logistic/non-linear regression, ridge/lasso, Durbin-Watson tables, dummy variables, lab.

## What is in Module 5 (9 h in the syllabus)
Full module, 3 topics / 11 subtopics: principles of experimental design; one-way ANOVA and the completely randomised design (SS partition,
F-test, assumptions with Levene, Bartlett and Kruskal-Wallis, post-hoc comparisons: Fisher's least significant difference, Bonferroni, Tukey HSD,
planned contrasts); randomised block design, its ANOVA and efficiency against CRD; two-way ANOVA with replication and interaction; Latin square
design (note: "LSD" in this syllabus means Latin Square Design) and a CRD/RBD/Latin square comparison. 17 figures and 8 worked-example boxes with
independent checks (scipy, dummy-variable regression, permutation test, simulations for size and power, brute-force count of 4x4 Latin squares).
Every number is re-computed in `scripts/check_numbers_m5.py`; figures from `scripts/make_figures_m5.py`. All data sets are made up for teaching.
The RBD efficiency formula (8.29) is an approximation; the notes also quote the direct ratio from analysing the same data as a CRD (9.66).
Not covered: Welch ANOVA in detail, random-effects/nested models, ANCOVA, factorials beyond two factors, missing-plot techniques, lab.

## Practice problems (all modules built so far)
`/practice` has 21 original problems (Modules 1 to 5) with hints and worked solutions. They are the author's own, not past papers, and imply no exam
format. `scripts/build_practice.py` computes every answer (scipy, exact fractions, numerical integration) with a second cross-check each, and writes
`data/practice.json`. Re-run it after editing a problem. Module 6 is skipped at the user's request.

## Quiz bank (Sets 1 and 2)
`data/source/set1_m*.json` and `set2_m*.json` hold 447 + 410 = 857 MCQs (4 options, one key, Bloom level, explanation, `source` = the fact used), at least
10 per subtopic for Modules 1 to 5. `python3 -I scripts/build_quiz_bank.py` merges them into `data/quiz_bank.json`; the Quiz link appears automatically.
They are generated from the notes in this project, not from past papers. Set 2 deliberately avoids the facts recorded in Set 1's `source` fields; a Set 3
should do the same against both. Maths in the questions is plain text.

## How data is built
- `scripts/syllabus_spec.py` -> `python scripts/build_syllabus.py` -> `data/syllabus.json` (ids = HTML anchor ids).
- `scripts/make_figures.py` / `make_figures_m2.py` / `make_figures_m3.py` / `make_figures_m4.py` / `make_figures_m5.py` write the SVGs in `templates/m1/fig/` to `m5/fig/` (curves/bars computed from the same formulas as the text).
- `scripts/check_numbers.py` (Module 1) `scripts/check_numbers_m2.py`, `check_numbers_m3.py`, `check_numbers_m4.py` and `check_numbers_m5.py` re-compute every worked-example number (exact fractions, scipy, numerical integration, simulation).
- `scripts/build_practice.py` -> `data/practice.json`.
- `scripts/verify.py` Flask test-client checks (routes, anchors, duplicate ids, quiz sampling/shuffle remap).

## Assumptions / honesty notes
- No lesson notes, question bank or exam recap were supplied. All teaching content is original, written from the syllabus
  (Academic Council v1.0) topic list. Subtopics marked "extra" (CDF, counting rules, sampling distribution of the mean) are not named in the syllabus but needed.
- Quiz: **no bank, so no questions are invented**; the quiz link is hidden. To add one, drop a json file in `data/source/`
  (`{"questions":[{module,topic,subtopic,bloom,question,options[4],answer(index),explanation,source}]}`, subtopic = an id from
  syllabus.json) and run `python scripts/build_quiz_bank.py`. Setup, shuffling, flagging, analytics are already implemented.
- Recap page is a labelled placeholder (exam format unknown). Lab (R) experiments are not covered.
- Hub integration (subjects.py / banks.py) not done.
