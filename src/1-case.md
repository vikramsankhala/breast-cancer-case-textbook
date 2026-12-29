## Chapter 1. The Case That Starts Everything

### The story

Imagine a clinic waiting room. Three women are waiting for results.

- **Asha** feels well today. Her scans look stable.
- **Meera** feels tired, but her last scan was also stable.
- **Leela** has new pain and her doctor is worried.

The doctor has one practical question, not a philosophical one:

> **Who is most likely to get worse first?**

If the clinic can rank patients by risk, it can decide who needs closer follow-up, earlier scans, earlier conversations about changing treatment, and who can safely wait.

That ranking question is the whole book.

### The task in one sentence

Given a patient’s history and everything recorded in the first 99 days of treatment, rank patients by how soon their cancer is likely to progress after day 99.

We are **not** asked to say:

- “This patient will progress on Day 137.”
- “This patient will definitely progress.”
- “This patient is cured.”

We are asked to rank. Ranking is humbler, but it is also more honest, because real medical data are incomplete.

::: fix
**Corrected in this edition.** The first edition said “at the start of treatment”. The competition gives you everything up to and including day 99, and nobody in the data progresses before day 100. So the prediction is made **on day 99**, not on day 0. This one change runs through Chapters 5, 7, 8 and 13.
:::

{{fig:wall}}


### Key terms introduced here

| Term | Plain-language meaning |
|---|---|
| **Progression** | The cancer gets worse in a measurable way: tumour grows, spreads, or new lesions appear. |
| **Progression-free survival (PFS)** | Time from starting treatment until progression or death, whichever comes first. |
| **Ranking** | Putting patients in order from highest risk to lowest risk. |
| **Landmark** | The day on which you stand and look forward. Here it is day 99. |
| **Prediction** | A calculated guess, with uncertainty, not a promise. |

### What to remember

> The job is ordering, not fortune-telling. A good model puts the patients who worsen sooner nearer the top of the risk list.


## Chapter 2. Breast Cancer in Plain Language

### What breast cancer is

Breast cancer starts when cells in breast tissue grow in an uncontrolled way and form a tumour. A tumour is a lump or mass of abnormal cells.

Some breast cancers stay local. Some spread. Spread is called **metastasis**.

### Words doctors use

| Term | Plain-language meaning |
|---|---|
| **Tumour** | An abnormal mass of cells. |
| **Lesion** | An area of abnormal tissue. A tumour is a kind of lesion. |
| **Metastasis / metastatic** | Cancer that has spread to another part of the body. |
| **Target lesion** | A lesion chosen at the start to track over time. |
| **Non-target lesion** | Other lesions that are tracked, but not used as the main measurement. |
| **RECIST** | A standard rulebook for deciding whether tumours shrank, stayed stable, or grew. |
| **ECOG performance status** | A simple 0–5 score for how well a person can carry out daily activities. 0 means fully active. Higher means more limited. |
| **Vital signs** | Basic body measurements. In this case the VS file holds measures such as weight and blood pressure. |
| **QT interval** | A measurement from an ECG (heart tracing). It measures part of the heart’s electrical cycle. A long QT can signal heart-rhythm risk. |
| **QS questionnaire** | “QS” here means questionnaire / quality-of-life survey data: how the patient reports symptoms, pain, fatigue, and daily functioning. |
| **Prior treatment** | Treatments the patient already received before this study. |
| **Adverse event** | An unwanted medical problem during treatment, such as nausea, rash, or low blood counts. |

### Why “progression” needs a rulebook

“Getting worse” sounds obvious, but in a trial it must be measured the same way for everyone. Otherwise one doctor might call a small change progression and another might not. That is why trials use standard criteria such as RECIST. In our data the resulting day is a column called **PROGRESSDAY**.

### What to remember

> Medical words are mostly precise labels for ordinary ideas: how big, how many, how active, how the patient feels, and whether things are getting worse.


### The treatment in this case

Everyone in the data takes **ribociclib**, a tablet that blocks two proteins, CDK4 and CDK6, which tell a cell to divide. It is given with hormone therapy to people whose cancer cells carry hormone receptors (**HR-positive**) and have little or no HER2 protein (**HER2-negative**). Ribociclib can lengthen the QT interval, which is why heart tracings are in the files.

A person can do well for years or progress within months on the same tablets. That spread is what the model tries to rank.

## Chapter 3. What Are We Really Predicting?

### The outcome: PFS time and PFS event

For each patient we have two linked facts:

1. **A time**: how long we watched them, in days.
2. **An event flag**: did progression or death happen during that watching period?

In the competition files they are called:

```python
# PROGRESSDAY = number of days observed
# PROGRESS    = 1 if progression was seen, 0 if follow-up stopped first
```

### Censoring: the most important idea in survival analysis

**Censoring** means: “We stopped watching before the event happened, so we do not know when or whether it would have happened later.”

Example:

- Asha’s cancer progressed on day 320. We know the event time.
- Meera moved to another city on day 290, still stable. We do **not** know what happened on day 291 or later. Meera is **censored** at day 290.

Censored does **not** mean cured. It does **not** mean “no progression ever.” It means “unknown after this point.”

::: fix
**Corrected in this edition.** The first edition used the names PFSDAY and PFSEVENT. The real columns are `PROGRESSDAY` and `PROGRESS`. Among the 1,146 training patients, 606 progressed (52.9%) and 540 are censored.
:::


A common beginner mistake is to treat censored patients as if they never progressed. That would make treatment look better than it is, and it would teach the model the wrong lesson.

### Survival analysis in one paragraph

**Survival analysis** is statistics for “time until an event,” where some times are censored. It is used for cancer progression, machine failure, customer churn, and many other “how long until X” problems.

### Hazard in plain language

**Hazard** is the immediate risk of the event happening right now, given that it has not happened yet.

Think of it like this:

- A high hazard means “if you have survived this far, the next stretch looks risky.”
- A low hazard means “the next stretch looks calmer.”

Our models mostly output a **risk score**. Higher risk score means higher hazard, which means predicted to progress sooner.

### What to remember

> Never delete censored patients. Never pretend they are cured. Use methods that understand “unknown after this date.”


## Chapter 4. The Score That Judges Us: The C-Index

### The game of pairs

The **C-index**, short for **concordance index**, asks a simple question:

> For pairs of patients where we actually know who progressed first, how often did the model rank them in the correct order?

### Worked example with 4 patients

Suppose:

| Patient | True progression day | Model risk score |
|---|---|---|
| A | 60 | 0.90 |
| B | 120 | 0.70 |
| C | 200 | 0.40 |
| D | Censored at 90 | 0.80 |

We can only judge pairs where we know the order. For example, A (60) vs B (120): A truly progressed first. The model gave A a higher risk score (0.90 > 0.70). That pair is **concordant** — the model agrees with reality.

A vs D is trickier: D was censored at 90. We know A progressed at 60, before D’s last check at 90, so we know A came first. That pair counts.

B vs D: B progressed at 120, after D’s last check at 90. We do **not** know whether D would have progressed before or after 120. That pair is **not usable**. A good C-index calculation skips it, rather than guessing. C vs D is unusable for the same reason.

So four pairs count: A–B, A–C, A–D and B–C. The model orders all four correctly, and the C-index is 4 ÷ 4 = **1.00**.

{{fig:pairs}}

*The days in this toy example are small to keep the arithmetic easy. In the real files every progression day is after day 99.*

### How to read the number

| C-index | Plain-language meaning |
|---|---|
| 0.50 | Random guessing. Like flipping a coin. |
| 0.60 | Some signal, but weak. |
| 0.67 | Useful ranking. Better than chance by a clear margin, but far from perfect. |
| 0.80+ | Strong ranking. Rare in messy clinical data. |
| 1.00 | Perfect ordering. Almost never happens in real medicine. |

### The part that changes the whole project: two groups, half each

The competition does not compute one C-index. It computes one for **registry** patients (people seen in everyday care) and one for **clinical trial** patients, then averages them:

> **Final score = ½ × C-index(registry) + ½ × C-index(trial)**

Pairs are only formed inside a group. A registry patient is never compared with a trial patient.

| Registry | Trial | Score |
|---|---|---|
| 0.66 | 0.66 | 0.66 |
| 0.64 | 0.70 | 0.67 |
| 0.70 | 0.50 | 0.60 |

The third row is the danger. A model that is better on the registry and useless on the trial gets a **worse** score.

**All the training patients are registry patients.** Your own tests can only measure the first half of the formula. Chapter 13 returns to this.

::: fix
**Corrected in this edition.** The first edition left this out. It is the single largest omission, because it explains the gap between your 0.6246 and your 0.67.
:::

### Out-of-fold (OOF) — the honest test

**Out-of-fold (OOF)** means: split patients into folds, train on some folds, test on the fold the model has never seen, repeat, then combine all the unseen predictions.

Why? If you test a model on the same patients it trained on, it can memorise them and look brilliant. OOF is like an exam with unseen questions.

**Stratified** means the folds are balanced, so each fold has a similar share of progressions and censored cases.

### Confidence interval (CI)

A **confidence interval** is a range that says: “If we repeated this study, the true score would plausibly fall in this range.” It reminds us that 0.6246 is an estimate, not an exact law of nature.

Two kinds of wobble are easy to mix up:

- **Fold wobble.** Same patients, different fold seeds. One participant’s public results show a standard deviation of about 0.004 to 0.006.
- **Patient wobble.** Different patients. This is larger. In our simulation of 1,146 patients it is about 0.013, and for 230 patients about 0.028 (Chapter 13).

### Code walkthrough: C-index idea

{{code:src/mondaylist/cindex.py:def cindex_loop:def cindex(}}

This is the slow, readable version. Chapter 16 rewrites it to run far faster.

**What it does:** Counts correct orderings. A tie in risk earns half a point.
**Why it exists:** It matches the real task — ranking.
**Trap it avoids:** It does not force us to predict an exact day.
**How to read output:** 0.6246 means about 62.5% of usable pairs were ordered correctly.

### What to remember

> The C-index rewards correct ordering. It does not reward predicting exact dates.


## Chapter 5. The Data: What We Were Given

### The shape of the problem

This is tabular data about patients. One main table has one row per patient. Eight more tables have many rows per patient or per treatment, and all of them share the patient code `USUBJID`.

The modelling table is built by summarising the eight side tables and joining them to the main one, so that each patient ends up as one row with one target: `PROGRESSDAY` and `PROGRESS`.

### The files

| File | Rows | What it tells us |
|---|---|---|
| **train.csv** | 1,146 | One row per patient, 295 columns: age group, stage, spread sites, receptors, illnesses, side effects, therapy, and the answer. |
| **ECOG** | 4,311 | Daily activity score at visits up to day 99. |
| **VS** | 4,632 | Vital signs such as weight and blood pressure. |
| **ECG** | 2,324 | Heart tracing measurements, including the QT interval. |
| **QS1, QS2** | 1,336 and 1,335 | Two questionnaires in which patients report symptoms and daily life. |
| **PriorMED** | 1,180 | Earlier cancer drugs. |
| **PriorRAD** | 738 | Earlier radiotherapy. |
| **PriorSUR** | 909 | Earlier surgery. |

::: fix
**Corrected in this edition.** The first edition called this clinical-trial data and listed laboratory values, target-lesion sizes, sex, temperature and breathing. Those are not in the files. The training patients come from an **observational registry**, not a trial. The closest thing to tumour burden is the number of places the cancer has spread to, which the `METALOC` columns let you count.
:::

### Leakage: the silent killer

**Leakage** means information from the future sneaks into a feature that is supposed to be known only at the start.

Example of leakage:

- Using a scan from day 150, or the fact that a patient’s treatment was changed on day 200, to predict progression. Standing on day 99, you could not have known either.
- Using “total days of follow-up” as a feature. It is the answer in another costume.

The organisers have already removed rows after day 99, so the obvious leak is closed. The leaks you can still create yourself are **fitting on test folds**: filling gaps, scaling, or choosing features with the held-out patients included.

Leakage makes a model look amazing in training and useless in real life. A large part of this project is not clever modelling — it is refusing to cheat.

### Train / test in this project

- **Training data:** Patients with known PFS outcomes, used to fit models.
- **Test data:** Hidden patients, about 574 from the registry and 346 from trials. The test file you can see has only 6 placeholder rows. Kaggle runs your notebook again on the real one.
- **Public score:** Calculated on 35% of the hidden patients. In this project, the submitted version scored **0.67**.
- **Private score:** Calculated on the other 65%. This decides the final result.

### What to remember

> If a feature could not have been known at prediction time, it is leakage, no matter how much it improves the score.


## Chapter 6. First Look at the Data

### The analyst’s first job

Before any model, a good analyst asks:

1. How many patients are there?
2. How many progressed? How many are censored?
3. Are there missing values? Where? Why?
4. Are any dates impossible? Any negative times? Any duplicates?
5. Do any tables contain future information?

### Missing values in plain language

**Missing** does not always mean “forgot to record.” In medicine it can mean:

- Test not ordered.
- Patient too ill for test.
- Test done at another centre.
- Question skipped.

So missingness itself can carry information, but we must handle it carefully and not invent fake precision.

### Code walkthrough: first look

```python
train = pd.read_csv("train.csv")

train.shape                                 # expect (1146, 295)
train["USUBJID"].is_unique                  # expect True
train["PROGRESS"].value_counts()            # expect 606 ones, 540 zeros
train["PROGRESSDAY"].min()                  # expect more than 99
train.isna().mean().sort_values().tail(20)  # the emptiest columns
```

*This listing needs the competition files, so it was not run for this book. The expected answers are the counts in Chapter 5.*

**What it does:** Builds a factual map of the data.
**Why it exists:** Models built on unchecked data inherit every data error.
**Trap it avoids:** Discovering a duplicate or date bug after you already trusted the score.
**How to read output:** Look for surprises — a column that is 98% missing, a time that is negative, a patient counted twice.

### What to remember

> Exploratory analysis is not busywork. It is where leakage, duplicates, and impossible dates are caught.


## Chapter 7. Building Honest Features: Section 4.1

### What is a feature?

A **feature** is a column the model is allowed to use. Good features are:

- Known at prediction time.
- Measured the same way for train and test.
- Not a copy of the answer.
- Not a future measurement in disguise.

### Section 4.1 in one sentence

**Section 4.1 builds features using only baseline / start-of-treatment information.**

That is the submitted model’s foundation.

### Examples of honest feature families

- Baseline disease burden: how many places the cancer has spread to.
- Baseline ECOG: how active the patient was at the start.
- Baseline vital signs: the body’s state at the start.
- Prior treatment history: what had already happened before this study.
- Baseline questionnaire scores: symptoms at the start.

### Why baseline-only is powerful

A baseline-only model can be used on the first day of treatment. It is also simpler, and it works for a patient who has missed later visits.
::: fix
**Corrected in this edition.** The first edition said anything after baseline is peeking. That is the rule for a prediction made on day 0. Here the prediction is made on day 99, so data from days 1 to 99 is **allowed and honest**. Using baseline only is a *design choice*, and a reasonable one. It is not a leakage rule.
:::


### Code walkthrough: Section 4.1 feature building

```python
# For each patient:
#   keep only records on/before the baseline date
#   summarise baseline vitals, ECOG, spread sites
#   encode categories (e.g. prior treatment type) as numbers
#   keep missing-value indicators where missingness is meaningful
# Result: one row per patient, X = features, y = (PROGRESSDAY, PROGRESS)
```

**What it does:** Turns many raw tables into one clean modelling table.
**Why it exists:** Models need one row per patient and no future peeking.
**Trap it avoids:** Two rows for one patient after a join, and any row after the chosen cut-off.
**How to read output:** Check row count = patient count. Check that no feature uses a row after your cut-off day.

A tested version of this step is in Chapter 16.

### The Section 4.1 result

With Section 4.1 features only, the final ensemble reached:

- **OOF C-index: 0.6246**
- **Public submission score: 0.67** (Revised submission)

The two numbers do not measure the same thing. OOF is a registry-only score. The public score is the average of a registry half and a trial half.

If the registry half of the public score matches your OOF, the trial half must be about

> 2 × 0.67 − 0.6246 ≈ **0.715**

So the likely story is not that the public set is “easier”. It is that **your model ranks trial patients better than registry patients**. This is an estimate: 0.67 is rounded, and the public board uses only about a third of the hidden patients.

### What to remember

> Section 4.1 is the honest, submittable foundation. Everything else in this book is judged against it.


## Chapter 8. The Tempting Trap: Section 4.2 Trajectory Features

### What is a trajectory feature?

A **trajectory** is how a measurement changes over time. For example:

- ECOG at day 0, day 28 and day 56.
- Weight over time.
- Questionnaire score over time.

Trajectory features try to capture “getting better or worse quickly” rather than just “where you started.”

### Why Section 4.2 was tempting

Intuition says: if a patient’s daily ability is slipping and weight is falling, that patient should do worse. If both hold steady, better. So early change might predict later progression.

That intuition is reasonable, and because we predict from day 99, the timing is allowed too. The question is whether it adds anything.

### The v1 audit failure

The first version (v1) of the Section 4.2 audit claimed the features were clean. Later checking found the audit was **vacuous** — it looked impressive but actually checked almost nothing.

In plain language: the audit skipped every table it was supposed to check, so “0 problems found” meant “0 tables checked,” not “0 leaks found.”

This is a classic textbook lesson:

> A test that cannot fail is not a test.

### The v2 correction

Version 2 fixed the audit:

- It actually inspected the trajectory tables.
- It checked whether any in-window row fell on or after PROGRESSDAY.
- It enforced that trajectory windows ended before the event they were supposed to predict.

Result of v2 audit:

- **0 of 13,938 in-window rows on/after PROGRESSDAY**
- Tables are organiser-truncated to day ≤ 99, which limits how far trajectories can look.
- Audit: **CLEAN**

The number 13,938 tells us something useful. It is exactly the row count of the five visit tables added together:

> 4,632 (VS) + 4,311 (ECOG) + 2,324 (ECG) + 1,336 (QS1) + 1,335 (QS2) = **13,938**

So v2 really did look at every row of every visit table. The v1 failure is fixed.

::: fix
**Corrected in this edition.** Half of v2 is still vacuous by this book’s own rule. Every row is on day 99 or earlier, and every progression is after day 99. So “no row on or after PROGRESSDAY” **can never fail**, whatever the features do. The check that carries the weight is the other one: `row_day <= 99`.

There is a second way to test an audit: break something on purpose. Add one fake row on day 120 and confirm the audit goes red. Chapter 20 turns this into a real test.
:::

So Section 4.2 is clean — but still not good enough.

### The Section 4.2 result

- **71 trajectory features added**
- Ensemble OOF: **0.6246 → 0.6257** (gain **+0.001**)
- Best 3-way with AFT: **0.6274**

### Why it was rejected despite being clean

The project used a clear decision rule:

> Adopt a new feature set or model only if it improves OOF by at least **+0.01**.

Section 4.2 gave +0.001. That is real, but tiny — smaller than the noise you would expect from reshuffling folds. (One participant’s public results show a spread of about 0.004 to 0.006 between seeds.) Adopting it would add 71 features, more complexity, more ways to break, and more risk of a future leakage bug, for almost no gain.

So the decision was: **tested, clean, rejected.**

### Code walkthrough: Section 4.2 audit (v2 idea)

```python
# For each trajectory table:
#   for each row used in a feature:
#       check row_day <= 99            <- this check can fail
#       check row_day < PROGRESSDAY    <- cannot fail in this dataset
# Count violations, AND count rows inspected per table.
# Plant one bad row and confirm the audit reports it.
# If violations == 0: audit CLEAN
```

**What it does:** Shows that no trajectory row comes from after the landmark.
**Why it exists:** Without this, a trajectory “win” could be leakage in disguise.
**Trap it avoids:** The v1 trap — an audit that skips tables and reports success.
**How to read output:** “0 of 13,938” is only good news once you know 13,938 is all the rows there are.

### What to remember

> Clean is not the same as useful. A feature can be honest and still not worth adopting.


## Chapter 9. The Models: Cox, CoxBoost, XGBoost, and AFT

### Model 1 — Cox proportional hazards (CoxPH)

**Idea:** Each patient has a baseline risk over time. Features multiply that risk up or down by a fixed ratio.

If a feature doubles your hazard, it doubles it at Day 30 and at Day 300. That “fixed ratio” assumption is called **proportional hazards**.

**Strength:** Simple, interpretable, well-understood in medicine.
**Weakness:** Real life is not always proportional. Effects can change over time.

### Model 2 — CoxBoost

**Idea:** Cox + boosting. Boosting builds many small corrections, one after another, each fixing the mistakes left by the previous ones.

Think of it as: first model makes a rough ranking, second model fixes its biggest errors, third model fixes what is left, and so on — but each step is kept small so it does not overfit.

**Strength:** Can capture more complex patterns than plain Cox.
**Weakness:** More tuning, easier to overfit if not validated with OOF.

### Model 3 — XGBoost survival: Cox

**XGBoost** is a fast, powerful gradient-boosted tree library. In `survival:cox` mode, it learns tree splits that improve a Cox-style survival objective.

**Result in this project:**

- Untuned XGBoost `survival:cox`: 0.6015. **Not valid.**
- Tuned XGBoost `survival:cox`: 0.6024 or lower. **Not valid.**
- **Verdict: awaiting a rerun.** The model has been neither adopted nor fairly rejected.

::: fix
**Corrected in this edition.** Earlier text said this model was rejected, and drew the lesson that tuning can hurt. Neither claim holds, because the training labels were wrong. Every censored patient was labelled as if they had progressed.
:::

**What went wrong.** In `survival:cox` mode, XGBoost takes one number per patient, and the *sign* of that number carries the censoring:

- **Positive** time: the patient progressed on that day.
- **Negative** time: the patient was censored on that day.

The notebook gave every patient a positive time. It did pass the censoring separately, as a lower and an upper bound, but only the AFT mode reads those bounds. The Cox mode ignores them and gives no warning.

Take Meera from Chapter 3, who moved away on day 290, still stable:

| Patient | What we know | Correct label | Label the notebook gave |
|---|---|---|---|
| Progressed on day 290 | Got worse on day 290 | `290` | `290` |
| Meera, censored on day 290 | Still stable on day 290, unknown after | `-290` | `290` |

With the notebook’s label, the model was taught that Meera got worse on day 290. The same happened to all 540 censored patients, almost half of the 1,146.

**What the scores can tell us.** The scoring used the correct outcomes, but the model had learned from wrong ones. So 0.6015 and 0.6024 describe a wrongly taught model. They do not show how good XGBoost Cox is, or whether tuning helps it. The corrected score could be higher or lower, and we will not guess.

**The repair** is one line, used as the label when training:

> `label = np.where(event == 1, time, -time)`

The notebook then has to be rerun on Kaggle, where the competition data is. Until then, there is no valid score to report.

**Were the other models affected?** No. Cox and CoxBoost2 receive the progressed-or-censored flag directly, and AFT reads the bounds. The submitted ensemble does not use XGBoost.

Lesson: **check how each library expects censoring to be written.** A wrong label may raise no error. The model still trains and still prints a believable score.

### Model 4 — XGBoost survival: AFT

**AFT** means **Accelerated Failure Time**. Instead of modelling hazard, it models time directly: features speed up or slow down the clock to progression.

If a feature has an “acceleration factor” of 0.5, time runs twice as fast toward progression. If it is 2.0, time runs half as fast.

**Result in this project:**

- Best AFT config: logistic distribution, depth 2, eta 0.05
- With Section 4.2 features: **0.6237**
- Without Section 4.2: **0.6201**
- AFT alone ties CoxBoost2 alone, but does not beat the ensemble by enough.

**Decision:** **Rejected** as an addition, because the best 3-way ensemble cleared the 2-way ensemble by only **+0.003**, below the +0.01 bar.

### Why so many experiments did not make it

This is normal, good science. The textbook does not hide failures. Each one teaches a rule:

| Experiment | Result | Lesson |
|---|---|---|
| XGBoost Cox, untuned and tuned | Not valid, awaiting a rerun | Check how the library expects censoring to be written. |
| XGBoost AFT | 0.6237 with §4.2 | Good alone, not enough as an addition. |
| §4.2 trajectories | +0.001 | Clean ≠ useful. |
| §4.2 v1 audit | Vacuous | A test that cannot fail is not a test. |

### Code walkthrough: fitting a survival model

```python
# X = baseline features (Section 4.1 only for submitted model)
# y_time = PROGRESSDAY, y_event = PROGRESS
# model.fit(X, y_time, y_event)
# risk = model.predict_risk(X_new)
# Higher risk = predicted to progress sooner
# AFT predicts TIME, so flip its sign before using it as risk
```

**What it does:** Learns how features relate to progression order.
**Why it exists:** To turn patient data into a ranking.
**Trap it avoids:** Fitting on test data, fitting on leaked features, or submitting a time where a risk is expected. A sign error turns 0.67 into 0.33.
**How to read output:** Risk scores have no units. Only their order matters.

### What to remember

> A model is a ranking machine. Its job is order, not exact dates.


## Chapter 10. The Ensemble: Why Three Heads Are Better Than One

### What is an ensemble?

An **ensemble** combines predictions from several models, usually by averaging their ranks or risk scores.

Why? Different models make different mistakes. Averaging cancels some of those mistakes, like asking three doctors instead of one.

### The final ensemble (submitted)

The submitted ensemble uses Section 4.1 features only and combines complementary survival models. The exact combination was chosen by OOF, not by gut feeling.

Its OOF was **0.6246**. Its public submission score was **0.67**.

### Why the 3-way ensemble was not adopted

Adding AFT as a third member gave:

- Best 3-way: **0.6274**
- Gain over best 2-way: **+0.003**
- Bar for adoption: **+0.01**

So the 3-way was better, but not better enough to justify extra complexity. The project kept the simpler, submitted ensemble.

### Calibration and Brier score — a side note

**Calibration** asks: “When the model says 30% risk, do about 30% of such patients actually progress?” Good ranking + good calibration = trustworthy.

**Brier score** measures how close predicted probabilities are to actual outcomes (0 = perfect, higher = worse). It is useful when you need probabilities, not just ranks. In this project, ranking (C-index) was the primary judge.

### Code walkthrough: ensembling by rank

```python
# For each model:
#   rank patients by risk (1 = highest risk)
#   convert rank to a 0-1 score
# Ensemble score = average of model rank-scores
# Sort patients by ensemble score, highest first
```

**What it does:** Puts models on the same scale before averaging.
**Why it exists:** Raw risk scores from Cox and XGBoost are not directly comparable.
**Trap it avoids:** Letting one model with huge numbers dominate the average.
**How to read output:** The final order is the submission order. Because registry and trial patients are scored separately, only the order *within* each group matters.

### What to remember

> Ensembling helps when models disagree in useful ways. It does not rescue a bad feature set.


## Chapter 11. The Final Submission: The 0.67 Predictions

### What is in `submission.csv`?

One row per test patient, with:

- `USUBJID`, the patient code
- `prediction`, a number where higher means higher risk

The file must be in the exact format the competition expects. A perfect model in the wrong format gets no score.

This is a **code competition**. You submit a notebook, and Kaggle runs it again on the hidden patients with no internet and a limit of 9 hours. So the file you see in your own run, with 6 placeholder patients, is not the file that gets scored.

### The submitted version rule — read this twice

> **The submitted version uses Section 4.1 features ONLY.**

Section 8 of the notebook refits on whatever `X` contains. That means:

- Run with Section 4.1 only → you get the submitted predictions.
- Run with Section 4.2 enabled → you get a **different** `submission.csv`.
- That different file **must not be submitted** unless Section 4.2 is formally adopted.

This is the **Section 4.2-file trap**. It is documented here, in the notebook header, and in the final evaluation section, precisely because it is easy to forget.

### Standing caution

The `submission.csv` synced in some workspaces still shows old **0.64** predictions. The live submission is the **Revised 0.67** version. Go by the textbook and the submitted file, not by a stale workspace copy.

### Code walkthrough: writing the submission

```python
# 1. Refit final ensemble on ALL training patients (Section 4.1 only)
# 2. Predict risk for test patients
# 3. Build DataFrame with columns USUBJID, prediction
# 4. Save as submission.csv
# 5. VERIFY against the test file that was loaded, never against a fixed number:
#    same IDs, one row each, no NaN or infinite values, correct columns
```

**What it does:** Turns model output into a submittable file.
**Why it exists:** The leaderboard only sees this file.
**Second trap:** Code that assumes 6 test rows, or a category seen in training, crashes on the hidden data.
**Trap it avoids:** The Section 4.2 trap — refitting on the wrong X.
**How to read output:** `VERIFIED` means format checks passed. It does **not** mean the score is guaranteed.

### What to remember

> The submission is a record. If you re-run with different features, you have made a different submission, even if the filename is the same.


## Chapter 12. What We Learned, What We Rejected, and What Comes Next

### The honest scorecard

| Decision | OOF | Verdict |
|---|---|---|
| Section 4.1 ensemble (submitted) | 0.6246 OOF / 0.67 public | **Adopted** |
| + Section 4.2 trajectories (71 features) | 0.6257 (+0.001) | Tested, clean, rejected |
| + AFT as 3rd ensemble member | 0.6274 (+0.003 over 2-way) | Rejected, below +0.01 bar |
| XGBoost Cox, untuned and tuned | No valid score (0.6015 and ≤ 0.6024 used wrong censoring labels) | Undecided, awaiting a rerun |
| Section 4.2 v1 audit | Vacuous | Rejected, fixed in v2 |

### Five lessons that transfer to any project

1. **Rank first, predict dates later.** Many real problems are ranking problems in disguise.
2. **Censoring is information, not dirt.** Handle it with survival methods.
3. **Leakage beats modelling.** No clever model fixes a future-peeking feature.
4. **An audit must be able to fail.** Check that your checks actually check.
5. **Use an adoption bar.** “Better” is not enough. Require a meaningful gain, here +0.01, before adding complexity.

### What could push beyond 0.67? (Full plan: see Chapter 13 — The Road to 0.72)

These are open directions, not promises:

- Better handling of missing data, especially where missingness is informative.
- Better ranking of **trial** patients, who are half the score and absent from training.
- Careful use of change during the first 99 days.
- Models that allow effects to change over time (non-proportional hazards).
- Calibration work, so risk scores become usable probabilities for clinicians.
- A stand-in for trial patients, built from the registry (Chapter 13).

### Final exam questions for the reader

1. Why is a censored patient not the same as a cured patient?
2. The v2 audit had two checks. Which one could never fail, and why?
3. Why was Section 4.2 rejected even though its audit was CLEAN?
4. Why is OOF more honest than training score?
5. What would happen if you re-ran Section 8 with Section 4.2 enabled and submitted that file?

**Answers in one line each:** (1) Censored means unknown after last check. (2) “Row before PROGRESSDAY”, because every row is on or before day 99 and every progression is after it. (3) Gain +0.001 was below the +0.01 bar. (4) OOF tests on unseen folds. (5) You would submit a different, unadopted model.


## Chapter 13. The Road to 0.72

### The case, restated with a target

The clinic question has not changed:

> Who is most likely to get worse first?

What has changed is the bar. We are no longer asking “is this model useful?” We are asking:

> Can we rank patients well enough to reach **0.72 on the public score**?

That is a demanding target. Treat it as a research programme, not a single tweak.

### The maths of the gap — read this before chasing it

Current state, as recorded in this book:

| Measure | Score |
|---|---|
| Submitted ensemble, OOF | 0.6246 |
| Submitted ensemble, public | 0.67 |
| Target, public | **0.72** |
| Public gap to close | **+0.05** |

Two honest warnings:

1. **OOF and public scores are not interchangeable.** OOF covers registry patients only. Public averages a registry half and a trial half. You cannot assume “+0.05 public = +0.05 OOF.”
2. **The trial half has to do most of the work.** The table shows what each registry score would demand.

| If registry reaches | Trial must reach | For a public score of |
|---|---|---|
| 0.6246 (today) | 0.815 | 0.72 |
| 0.66 | 0.78 | 0.72 |
| 0.68 | 0.76 | 0.72 |
| 0.70 | 0.74 | 0.72 |

{{fig:road}}

3. **0.72 was above every score visible on the leaderboard page saved on 21 December 2026**, where the best were about 0.71. It is a goal for winning, not for passing.
4. **The public score itself wobbles.** In our simulation, a fixed model scored on a public board of this size moves by about ±0.023 from patient luck alone. Part of the distance between 0.67 and 0.72 is inside that wobble.


In plain language: **do not chase 0.72 on the leaderboard. Improve the registry OOF *and* a stand-in for trial patients, with a model you trust, then check the leaderboard.**
::: fix
**Corrected in this edition.** The first edition treated OOF ≈ 0.66 to 0.68 as the working target on its own. With OOF there, the trial half would still need 0.76 to 0.78. So a second measure, for trial-like patients, joins the plan below.
:::


### Why the old +0.01 adoption bar is now too loose

In Chapters 8–10 we used:

> Adopt only if OOF improves by at least **+0.01**.

That bar was right for deciding “is this small addition worth its complexity?” For a 0.72 programme, it is not enough. A string of +0.01 wins can be noise, and noise does not stack.

For the road to 0.72, use a **two-stage bar**:

| Stage | Rule |
|---|---|
| **Stage 1 — Promising** | OOF gain ≥ **+0.01**, reproduced across at least 2 different fold seeds. Keep it in the candidate pool. |
| **Stage 2 — Adopt** | OOF gain ≥ **+0.02** on the primary OOF, **and** the trial stand-in does not lose, **and** the “lockbox” split does not veto it, **and** no leakage is found in a fresh audit. |

If an idea passes Stage 1 but not Stage 2, keep it as a documented experiment, not as part of the submission. That is exactly what we did with §4.2 and AFT — and that discipline is why the 0.67 submission is trustworthy.

### Where the +0.05 is most likely to come from

No single idea in this chapter is guaranteed. The ranking below is by **expected value**: plausible gain × probability it is real × cost to test safely.

#### Tier 1 — Test first (highest expected value)

**0. Build a stand-in for the trial patients**

- **What:** Mark the registry patients who look as if a trial would have accepted them, for example metastatic, ECOG 0 or 1, and complete receptor records. One participant found 818 such patients among the 1,146. Report the C-index on them beside the overall one.
- **Why it helps toward 0.72:** Half the score comes from trial patients, and this is the nearest thing you can measure.
- **Plain-language idea:** You are practising on village roads for a test that is half city driving. Find the busiest village road.
- **Which features travel:** Prefer facts about the *patient’s body* (spread sites, ECOG change, time since earlier therapy) over facts about *record keeping* (number of visits, which fields are blank).
- **Trap:** It is a stand-in, not a trial. An idea that gains on the registry and loses on the stand-in is a warning, not a win.
- **Success test:** Gain on both measures, across seeds.

**1. Better censoring-aware validation + repeated OOF**
- **What:** Repeat stratified OOF with 3–5 different seeds. Report mean C-index + spread, not one lucky seed.
- **Why it helps toward 0.72:** It stops you adopting noise. It also tells you which ideas are stable.
- **Plain-language idea:** One exam can be lucky. Five exams tell you what you really know.
- **Success test:** An idea wins on mean OOF across seeds, not just one seed.
- **Leakage risk:** Low, if folds are split by patient, not by row.

**2. Missing-data modelling, done honestly**
- **What:** Right now, missing values are handled simply. Test: (a) missingness indicators per clinically meaningful group, (b) median/mode imputation fitted **inside each fold**, (c) a small “missingness count” feature per table family.
- **Why it helps:** In medicine, “test not ordered” can itself be a signal — e.g. a patient too ill for a test, or a centre with different practice.
- **Second trap:** A blank in a registry may mean “not written down”. In a trial it more often means “did not happen”. Missingness features can help the registry half and hurt the trial half, so check them on the stand-in.
- **Trap:** Never compute imputation statistics on the full data and then split. That leaks test-fold information into training. Fit imputers inside each training fold only.
- **Code walkthrough:**
```python
# INSIDE each training fold only:
#   imputer.fit(X_train)
#   X_train = imputer.transform(X_train)
#   X_valid = imputer.transform(X_valid)  # never fit on valid
# Add: ecg_missing, n_missing_vitals, n_missing_QS
```
- **Success test:** Stage 1: +0.01 mean OOF across seeds. Stage 2: +0.02, and the stand-in does not lose.

**3. Revisit §4.2 trajectories — with fewer, better summaries**

- **What:** §4.2 added 71 features for +0.001. Test a handful instead, chosen in advance: change in ECOG from first to last visit, worst ECOG, percentage weight change, change in QT, change in reported pain or fatigue.
- **Why it helps:** This is how a clinician uses early change: “It is day 99. Given all I have seen, who is now highest risk?”
- **Compare windows inside days 0 to 99:** the first 28 days, the last 28 days, and the whole window. Recent values may matter more than old ones.
- **Trap:** Visit counts. Sicker registry patients may be seen more often, but a trial has fixed visits, so the pattern may not travel.
- **Success test:** Gain on OOF and on the stand-in, by the Stage 2 bar.

{{fig:landmark}}

::: fix
**Corrected in this edition.** The first edition proposed landmarks at day 30 and day 60, dropping patients who progressed earlier. In this dataset **nobody** progresses before day 100, so nobody would be dropped. Subtracting 30 days from every time leaves the order unchanged too. The only real effect would be to throw away 39 to 69 days of allowed information. The natural landmark is day 99, and the organisers have already set it.
:::

#### Tier 2 — Test second (real upside, higher cost / risk)

**4. Non-proportional hazards / time-varying effects**
- **What:** Cox assumes a feature’s effect is constant over time. Test models that let effects change: e.g. stratified Cox, time-split models, or a survival tree / forest that does not assume proportionality.
- **Why it helps:** A treatment or symptom may matter a lot early and little late, or vice versa. A fixed-ratio model cannot express that.
- **Plain-language idea:** “Smoking doubles risk forever” vs “Smoking doubles risk in year 1, then matters less.” Real biology is often the second kind.
- **Trap:** Flexible models overfit faster. They need stronger OOF discipline.
- **Success test:** Stage 2 bar + a clear story: which feature’s effect changes, and in which direction?

**5. Competing-risk thinking and cause-specific checks**
- **Not possible here.** The files have one label, `PROGRESS`, and no separate label for death. By this item’s own trap below, skip it. It stays in the book because you will meet it in other projects.
- **What:** PFS mixes progression and death. Check whether models rank progression-driven cases and death-driven cases differently. If they do, test a model that treats them as related but distinct.
- **Why it helps:** If death and progression have different predictors, one blended model will be a compromise.
- **Plain-language idea:** “Worsening cancer” and “dying from another cause” may not share the same early warning signs.
- **Trap:** Do not invent cause labels you do not have. Only do this if the data distinguishes progression vs death.
- **Success test:** Separate checks improve ranking for the dominant cause without hurting the other.

**6. Better ensembling: rank averaging + stacking, validated**
- **What:** Current ensemble averages ranks. Test a **stacked** ensemble: a second-level survival model that learns how to weight Cox, CoxBoost, AFT, and a tree model, fitted on OOF predictions only.
- **Why it helps:** Some models may be better for early progressors, others for late progressors. Stacking can learn that.
- **Trap:** Stacking is the easiest place to leak. The stacker must be trained on **out-of-fold** predictions, never on in-sample predictions.
- **Code walkthrough:**
```python
# 1. Get OOF risk predictions from each base model
# 2. Train stacker ONLY on those OOF predictions
# 3. For test: base models predict test, stacker combines them
# Never: train stacker on predictions the base models saw in training
```
- **Success test:** Stacker beats simple rank-average by Stage 2 bar across seeds.

**7. Calibration + risk stratification for clinical use**
- **What:** Even if ranking improves only a little, well-calibrated risk groups (low / medium / high) make the model usable.
- **Why it helps toward 0.72:** It does not directly raise C-index, but it forces you to check where the model is wrong — e.g. “we rank early progressors well, late progressors badly.” That diagnosis points to the next feature.
- **Success test:** Calibration curves by risk group + a written error analysis, not just a single number.

#### Tier 3 — Test only after Tier 1–2 (high effort, uncertain payoff)

**8. Interaction features with a clinical story**
- **What:** Test a small, pre-registered set of interactions, e.g. ECOG × number of spread sites, time since earlier therapy × type of earlier therapy.
- **Why it is Tier 3:** Random interaction search overfits. Pre-register 5–10 plausible interactions, test them as a group, keep only those that pass Stage 2.
- **Trap:** “We tried 500 interactions and one worked” is not evidence.

**9. External / temporal validation**
- **What:** If another trial, centre, or later time period is available, test the model there without retuning.
- **Why it is Tier 3:** You have no second dataset. The hidden trial patients *are* the external validation, and the leaderboard is your only view of them.
- **Success test:** OOF gain holds on external data, not just on reshuffled folds.

### A concrete 4-week experiment plan

| Week | Work | Decision gate |
|---|---|---|
| **Week 1** | Repeated OOF harness (3–5 seeds) + trial stand-in + lockbox split. Re-baseline §4.1 ensemble on all of them. Write error analysis by early vs late progression. | If the spread between seeds is above 0.01, use more seeds before adding features. |
| **Week 2** | Tier 1: missing-data modelling + a handful of day 0–99 change features. Fresh leakage audit for every new feature. | Keep only Stage 1 passers. Document all failures. |
| **Week 3** | Tier 2: non-proportional models + stacked ensemble (OOF-only stacking). | Keep only Stage 2 passers. |
| **Week 4** | Lockbox test of the best candidate. Calibration + risk-group check. Without a veto, build the new submission; with one, keep the 0.67 submission. | **A lockbox veto = no new submission.** |

### The lockbox rule — the most important rule in this chapter

Split off a **lockbox** at the start: e.g. 15–20% of patients, stratified by event/censoring. Do **not** use it for tuning, feature selection, or model choice. Use it once, at the end, to confirm the chosen model.

> If a model looks great on OOF but collapses on the lockbox, trust the lockbox. It is telling you the OOF gain was optimisation luck.

**Know what a lockbox this small can tell you.** We simulated it, with about half the patients censored:

{{out:noise_sim}}

Read the 20% row. The score wobbles by about ±0.028. When one model is truly 0.015 better than another *on the same patients*, the measured gain still wobbles by about ±0.014. So a lockbox of 170 to 230 patients can catch a collapse. It cannot confirm a gain of 0.02. It also costs you 15 to 20% of the training patients until the final refit.

A practical compromise is to make it a **veto**: reject the candidate if it scores clearly below the old model on the lockbox, and otherwise let the repeated OOF decide.
::: fix
**Corrected in this edition.** The first edition asked the lockbox to prove a +0.02 gain. It is too small for that, so its role is now a veto. Remember also that it contains registry patients only.
:::


### What would *not* count as reaching 0.72

Be explicit about cheating, even accidental cheating:

- Tuning directly on the public leaderboard until the score creeps up. That is leaderboard overfitting, not a better model.
- Adding a feature that uses post-progression data and calling it “trajectory.”
- Reporting the best seed out of 20 and hiding the other 19.
- Submitting the §4.2 experimental file by accident (see Chapter 11). Label every file: `submission_4.1_only`, `submission_candidate_0.72`, `submission_4.2_experimental`.

### Updated run-it-yourself checklist for the 0.72 programme

- [ ] Repeated OOF harness built (≥3 seeds, patient-level splits).
- [ ] Trial stand-in defined before any model is tried.
- [ ] Lockbox split created and left untouched until the end.
- [ ] Every new feature has a “known at prediction time?” check.
- [ ] Every trajectory feature passes the audit (0 rows after day 99), and the audit catches a planted bad row.
- [ ] Imputers / scalers fitted inside training folds only.
- [ ] Stacker (if used) trained on OOF predictions only.
- [ ] Candidate passes Stage 1 (≥ +0.01 mean OOF) **and** Stage 2 (≥ +0.02, stand-in not worse, no lockbox veto).
- [ ] Calibration + error analysis written, not just a C-index.
- [ ] Submission file labelled clearly; §4.2 experimental file never submitted by mistake.
- [ ] If lockbox fails, keep the 0.67 submission. A trustworthy 0.67 beats a lucky 0.72.

### What to remember

> 0.72 is not one trick. It is: better validation + a measured stand-in for trial patients + honest missing-data handling + a few well-chosen changes over days 0–99 + a validated ensemble, each earning its place by beating a harder bar. If none of them earns it, the honest answer is to stay at 0.67 and say why — that is still good science.



