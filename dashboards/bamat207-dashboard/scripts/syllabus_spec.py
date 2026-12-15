"""Syllabus spec for BAMAT207 Probability and Statistics.

Source: Proceedings of the 78th Academic Council (12.06.2025), course BAMAT207, syllabus v1.0.
Only Module 1 is built out (topics/subtopics). Modules 2-6 are listed from the syllabus with
`built: False` so the dashboard can show them as "coming later".

Edit this file, then run  python scripts/build_syllabus.py  to regenerate data/syllabus.json.
"""

COURSE = {
    "code": "BAMAT207",
    "title": "Probability and Statistics",
    "ltpc": "3-0-2-4",
    "prereq": "BAMAT101",
    "syllabus_version": "1.0",
}

# One accent colour per module (paper-coloured light theme only)
COLORS = {1: "#1f6f8b", 2: "#7a3e9d", 3: "#b5651d", 4: "#2e7d4f", 5: "#a23b5a", 6: "#5b6770"}

MODULES = [
    {
        "n": 1,
        "title": "Probability and Random Variables",
        "short": "Probability & RVs",
        "hours": 9,
        "built": True,
        "scope": "Full module (all syllabus topics)",
        "syllabus": (
            "Basic Probability - Axioms, probability spaces, conditional probability, Bayes' theorem. "
            "Random Variables and Distributions - Discrete and Continuous random variables, probability "
            "mass functions, probability density functions. Joint Distributions - Joint, marginal, and "
            "conditional distributions. Expectation and Variance - Moments, variance, covariance, "
            "correlation and independence. Functions of one-dimensional random variables."
        ),
        "topics": [
            {
                "key": "prob",
                "title": "Basic Probability",
                "summary": "Probability as a measure on a sample space, and how information changes it.",
                "subtopics": [
                    ("axioms", "Axioms and probability spaces",
                     "Sample space, events, the three axioms, and the rules that follow (complement, union, inclusion-exclusion).", False),
                    ("cond", "Conditional probability, independence and total probability",
                     "Shrinking the sample space, the multiplication rule, independent events, and splitting a problem over a partition.", False),
                    ("bayes", "Bayes' theorem",
                     "Reversing a conditional: from P(evidence | cause) to P(cause | evidence), with a diagnostic-test example.", False),
                ],
            },
            {
                "key": "rv",
                "title": "Random Variables and Distributions",
                "summary": "Turning outcomes into numbers and describing how likely each number is.",
                "subtopics": [
                    ("def", "What a random variable is",
                     "A function from outcomes to real numbers; discrete vs continuous.", False),
                    ("pmf", "Discrete random variables and the PMF",
                     "Probability mass function, its two conditions, finding an unknown constant.", False),
                    ("pdf", "Continuous random variables and the PDF",
                     "Probability as area under a density; why P(X = x) = 0.", False),
                    ("cdf", "Cumulative distribution function (extra: needed for Section 5)",
                     "F(x) = P(X <= x) for both types, its properties and how to get probabilities from it.", False),
                ],
            },
            {
                "key": "joint",
                "title": "Joint Distributions",
                "summary": "Two random variables at once: the joint, then what you can read out of it.",
                "subtopics": [
                    ("joint", "Joint PMF and joint PDF",
                     "A table (discrete) or a surface (continuous) giving probabilities of pairs.", False),
                    ("marg", "Marginal distributions",
                     "Summing or integrating out the other variable.", False),
                    ("cond", "Conditional distributions and independence of random variables",
                     "Slicing the joint and renormalising; the factorisation test for independence.", False),
                ],
            },
            {
                "key": "ev",
                "title": "Expectation and Variance",
                "summary": "Single-number summaries of a distribution and of the link between two variables.",
                "subtopics": [
                    ("exp", "Expectation",
                     "The probability-weighted average; linearity; the balance-point picture.", False),
                    ("mom", "Moments",
                     "Raw and central moments, E[X^k]; how they describe centre, spread and shape.", False),
                    ("var", "Variance and standard deviation",
                     "Mean squared deviation, the shortcut formula, effect of scaling and shifting.", False),
                    ("cov", "Covariance",
                     "How two variables move together; Var(X+Y); computing from a joint table.", False),
                    ("corr", "Correlation and independence",
                     "The unit-free coefficient between -1 and 1, and why zero correlation does not mean independence.", False),
                ],
            },
            {
                "key": "fn",
                "title": "Functions of One-Dimensional Random Variables",
                "summary": "Finding the distribution of Y = g(X) when you know that of X.",
                "subtopics": [
                    ("disc", "Discrete case",
                     "Add up the masses of every x that lands on the same y.", False),
                    ("cdfm", "CDF (distribution function) method",
                     "Work with P(Y <= y), then differentiate; handles non-monotone g.", False),
                    ("chg", "Change-of-variables formula for monotone g",
                     "f_Y(y) = f_X(g^-1(y)) |dx/dy| and what the Jacobian factor means.", False),
                    ("lotus", "Expectation of g(X)",
                     "E[g(X)] without finding the distribution of Y; linear transformations.", False),
                ],
            },
        ],
    },
    {
        "n": 2,
        "title": "Probability Distributions",
        "short": "Distributions",
        "hours": 8,
        "built": True,
        "scope": "Full module (sampling distributions: concept only, as the syllabus says)",
        "syllabus": ("Bernoulli, Binomial, Poisson, Geometric, Negative Binomial Distribution, Uniform, Normal, "
                     "Exponential, Gamma, Weibull distributions. Central limit theorem, Sampling Distributions - "
                     "t, F, Chi-square (Concept Only)."),
        "topics": [
            {"key": "disc", "title": "Discrete Distributions",
             "summary": "Named models for counts: one trial, many trials, waiting for success, and rare events.",
             "subtopics": [
                ("bern", "Bernoulli distribution", "A single yes/no trial with success probability p; the building block of the next three.", False),
                ("binom", "Binomial distribution", "Number of successes in n independent trials; PMF, mean np, variance np(1-p).", False),
                ("geom", "Geometric distribution", "Number of trials until the first success; the memoryless property.", False),
                ("nbin", "Negative binomial distribution", "Number of trials until the r-th success; a sum of r geometrics.", False),
                ("pois", "Poisson distribution", "Counts of rare events in a fixed interval; mean = variance = lambda; approximating the binomial.", False),
             ]},
            {"key": "cont", "title": "Continuous Distributions",
             "summary": "Named models for measurements and waiting times.",
             "subtopics": [
                ("unif", "Uniform distribution", "Every value in [a, b] equally likely; constant density.", False),
                ("norm", "Normal distribution", "The bell curve; standardising to Z; the 68-95-99.7 rule; reading tables.", False),
                ("exp", "Exponential distribution", "Waiting time between Poisson events; the memoryless property in continuous time.", False),
                ("gamma", "Gamma distribution", "Waiting time for the alpha-th event; the gamma function; Erlang and chi-square as special cases.", False),
                ("weib", "Weibull distribution", "Lifetime model with a hazard rate that can fall, stay flat or rise; reliability.", False),
             ]},
            {"key": "clt", "title": "Central Limit Theorem",
             "summary": "Why sums and averages of almost anything look normal.",
             "subtopics": [
                ("mean", "Sampling distribution of the sample mean (extra: needed to state the CLT)", "Mean mu and standard deviation sigma/sqrt(n) of the average of n observations.", False),
                ("clt", "The theorem and its use", "Statement, when n is large enough, probabilities for sums and means.", False),
                ("approx", "Normal approximation to the binomial and Poisson (with continuity correction)", "Using the CLT to replace a long binomial sum by a normal area.", False),
             ]},
            {"key": "samp", "title": "Sampling Distributions (concept only)",
             "summary": "The three distributions every test in Module 3 is built from.",
             "subtopics": [
                ("chi", "Chi-square distribution", "Sum of squared standard normals; sample variance (n-1)S^2/sigma^2.", False),
                ("t", "Student's t distribution", "Standardised mean when sigma is estimated; heavier tails than normal.", False),
                ("f", "F distribution", "Ratio of two scaled chi-squares; comparing variances.", False),
             ]},
        ],
    },
    {
        "n": 3,
        "title": "Testing of Hypothesis",
        "short": "Hypothesis testing",
        "hours": 9,
        "built": True,
        "scope": "Full module (all syllabus topics)",
        "syllabus": ("Formulating and testing hypotheses, Simple and composite hypotheses, Type I and Type II errors. "
                     "Parametric Tests - Z, t and F-test of hypothesis. Chi-square test for Goodness of fit and "
                     "independence of attributes. Confidence Intervals - Constructing and interpreting confidence intervals."),
        "topics": [
            {"key": "hyp", "title": "Formulating and Testing Hypotheses",
             "summary": "The logic of a test: a claim, a statistic, a decision rule, and the two ways to be wrong.",
             "subtopics": [
                ("null", "Hypotheses: null and alternative, simple and composite", "Turning a claim into H0 and H1; one-sided and two-sided; simple versus composite.", False),
                ("err", "Type I and Type II errors, significance level and power", "The four outcomes of a decision; alpha, beta and power; how sample size and effect size change them.", False),
                ("proc", "Test procedure: test statistic, critical region and p-value (extra: needed to run any test)", "The five-step recipe; rejecting by critical value or by p-value; what a p-value is and is not.", False),
             ]},
            {"key": "par", "title": "Parametric Tests: Z, t and F",
             "summary": "Tests about means, proportions and variances when the population shape is (roughly) normal.",
             "subtopics": [
                ("z", "Z-test (means and proportions)", "One- and two-sample tests when sigma is known or n is large; the test for a proportion.", False),
                ("t", "t-test (one-sample, two-sample, paired)", "Tests for means when sigma is estimated; pooled and paired versions; assumptions.", False),
                ("f", "F-test for equality of variances", "Ratio of two sample variances against the F distribution; checking the pooled-t assumption.", False),
             ]},
            {"key": "chi", "title": "Chi-square Tests",
             "summary": "Tests on counts: does the data fit a model, and are two attributes related?",
             "subtopics": [
                ("gof", "Chi-square test for goodness of fit", "Observed versus expected counts; degrees of freedom; fitting a distribution with estimated parameters.", False),
                ("ind", "Chi-square test for independence of attributes", "Contingency tables, expected counts from the margins, df = (r-1)(c-1).", False),
             ]},
            {"key": "ci", "title": "Confidence Intervals",
             "summary": "Reporting an estimate together with how far off it could plausibly be.",
             "subtopics": [
                ("build", "Constructing confidence intervals", "Estimate plus or minus critical value times standard error, for a mean (z or t) and a proportion.", False),
                ("interp", "Interpreting confidence intervals", "What '95% confident' really means; the long-run coverage picture; common wrong readings.", False),
                ("link", "Intervals and tests, width and sample size (extra: ties the topic together)", "A two-sided test is a check of whether H0 lies inside the interval; choosing n for a target margin.", False),
             ]},
        ],
    },
    {
        "n": 4,
        "title": "Correlation and Regression",
        "short": "Regression",
        "hours": 9,
        "built": True,
        "scope": "Full module (all syllabus topics)",
        "syllabus": ("Pearson's correlation and Spearman's rank correlation coefficient. Multiple and partial correlation. "
                     "Simple and Multiple linear regression: model, assumptions, estimation and interpretation of "
                     "regression coefficients. Model diagnostics and validation."),
        "topics": [
            {"key": "corr", "title": "Correlation",
             "summary": "Measuring how strongly two (or more) variables move together, and what that does not tell you.",
             "subtopics": [
                ("pear", "Pearson's correlation coefficient", "The unit-free measure of linear association, its properties, a test of zero correlation, and its blind spots.", False),
                ("spear", "Spearman's rank correlation coefficient", "Pearson's r computed on ranks: monotone (not just linear) association, robust to outliers; handling ties.", False),
                ("mp", "Multiple and partial correlation", "Correlation of y with a set of predictors (R), and the link between two variables after removing a third.", False),
             ]},
            {"key": "slr", "title": "Simple Linear Regression",
             "summary": "Fitting a straight line to predict y from one x, and judging how far to trust it.",
             "subtopics": [
                ("model", "The model and its assumptions", "y = b0 + b1 x + error; the four assumptions (linearity, independence, constant variance, normality) and where each is used.", False),
                ("ols", "Least-squares estimation and interpreting the coefficients", "Minimising squared residuals; closed-form slope and intercept; what each number means and what it does not.", False),
                ("inf", "Inference and goodness of fit (extra: needed to interpret coefficients)", "Standard error of the slope, t-test and interval, the ANOVA identity SST = SSR + SSE, and R-squared.", False),
                ("pred", "Prediction: mean response versus a new observation (extra)", "Confidence interval for the average y at x0 versus the wider prediction interval for one new y; the danger of extrapolation.", False),
             ]},
            {"key": "mlr", "title": "Multiple Linear Regression",
             "summary": "Several predictors at once: matrix form, 'holding the others fixed', and overall and individual tests.",
             "subtopics": [
                ("mmodel", "Model and estimation", "y = Xb + e; the normal equations and b = (X'X)^-1 X'y; the same least-squares idea in matrix language.", False),
                ("mint", "Interpreting the coefficients", "Each slope is a partial effect; why it differs from the simple-regression slope.", False),
                ("minf", "Overall F-test, t-tests and adjusted R-squared", "Does the model explain anything at all, which predictors earn their place, and the penalty for adding useless ones.", False),
             ]},
            {"key": "diag", "title": "Model Diagnostics and Validation",
             "summary": "Checking the assumptions with residuals, spotting influential points, and testing the model on data it has not seen.",
             "subtopics": [
                ("resid", "Residual analysis", "Residual plots for linearity and constant variance, normal Q-Q plot, and the Durbin-Watson check for independence.", False),
                ("infl", "Outliers, leverage and influence", "Why one point can tilt the whole line; leverage, standardised residuals and Cook's distance.", False),
                ("collin", "Multicollinearity", "Predictors that carry the same information: unstable coefficients, and the variance inflation factor.", False),
                ("valid", "Model validation", "Training versus test error, hold-out and cross-validation, and picking a model that generalises.", False),
             ]},
        ],
    },
    {
        "n": 5,
        "title": "ANOVA and Design of Experiments",
        "short": "ANOVA & DoE",
        "hours": 8,
        "built": True,
        "scope": "Full module (CRD, RBD and Latin square designs; one-way and two-way ANOVA). In this syllabus 'LSD' means Latin Square Design, not Fisher's least significant difference.",
        "syllabus": "One-way and Two-way Analysis of Variance - CRD, RBD and LSD of experiments.",
        "topics": [
            {"key": "one", "title": "One-way ANOVA and the Completely Randomised Design",
             "summary": "Comparing several group means at once by splitting total variation into between-group and within-group parts.",
             "subtopics": [
                ("princ", "Principles of experimental design (extra: the reason designs exist)", "Randomisation, replication and local control (blocking): what each protects against.", False),
                ("crd", "Completely randomised design and the one-way model", "Random assignment of treatments to units; y = mu + tau_i + error; why not many t-tests.", False),
                ("ss", "Sum-of-squares partition, ANOVA table and the F-test", "SST = SSB + SSW, mean squares, F = MSB/MSW on (k-1, N-k) df, and effect size.", False),
                ("assump", "Assumptions and how to check them (extra)", "Independence, normality, equal variances; residual checks, Levene and Bartlett; what to do when they fail.", False),
                ("post", "After a significant F: comparing individual means (extra)", "Fisher's least significant difference, Bonferroni and Tukey's HSD; the multiple-comparisons problem.", False),
             ]},
            {"key": "two", "title": "Two-way ANOVA and the Randomised Block Design",
             "summary": "Removing a known source of nuisance variation, or studying two factors and their interaction.",
             "subtopics": [
                ("rbd", "Randomised block design: layout and model", "Group similar units into blocks; randomise treatments within each block; y = mu + tau_i + beta_j + error.", False),
                ("rbdan", "ANOVA for the randomised block design", "SST = SSTr + SSBl + SSE, df (t-1, b-1, (t-1)(b-1)), testing treatments (and blocks).", False),
                ("eff", "Efficiency of blocking: RBD versus CRD (extra)", "What the same data would have said without blocking; relative efficiency.", False),
                ("fact", "Two-way ANOVA with replication and interaction", "Two factors crossed, replicated cells, main effects, interaction and its plot.", False),
             ]},
            {"key": "lsd", "title": "Latin Square Design",
             "summary": "Blocking in two directions at once with the fewest runs.",
             "subtopics": [
                ("layout", "Layout and model of the Latin square", "t x t square, each treatment once in every row and column; y = mu + row + column + treatment + error.", False),
                ("lan", "ANOVA for the Latin square and choosing among designs", "df (t-1, t-1, t-1, (t-1)(t-2)); gain over RBD; limits; summary of CRD, RBD and LSD.", False),
             ]},
        ],
    },
    {
        "n": 6, "title": "Contemporary Issues", "short": "Contemporary", "hours": 2, "built": False,
        "syllabus": "Contemporary issues (no topics listed in the syllabus).",
    },
]
