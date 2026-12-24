## Chapter 14. Act Two: The Monday List

### The story

The competition is over. A clinic manager has seen the ranking and calls.

> “This is useful. Can we have it every Monday at eight, for all four of our clinics, before the doctors plan the week?”

It sounds like the same task. It is not. A notebook that ran once, on your laptop, while you watched, must now run every week, on somebody else’s machine, while everybody sleeps. When it goes wrong, a nurse will be the first to know.

Everything in this part grows out of that one phone call. The clinic is **invented**, and so is every patient in the code. There are two reasons for that:

- Competition data may be used only for the competition. Building a service on it is not allowed unless the rules say so.
- A ranking model that has not been clinically validated must not guide real care. This is a teaching case.

### From a question to a system

{{fig:system}}

Follow the arrows. Each box answers one practical question, and each has a chapter.

| Question the clinic asks | What we build | Chapter |
|---|---|---|
| Can someone else read and run your code? | A package with settings kept outside it | 15 |
| Can it turn visits into features quickly? | pandas and NumPy | 16 |
| Where is last week’s list? | A database, and SQL | 17 |
| How do visits arrive, and who may see the list? | APIs | 18 |
| What if a file is late or wrong? | A resilient pipeline | 19 |
| How do you know it works? | Tests | 20 |
| Will it run on our machines? | Containers and Kubernetes | 21 |
| How do changes go live safely? | CI/CD | 22 |
| Can I ask why, in plain words? | A language model that cites the book | 23, 24 |
| Our IT team uses Azure. Does it fit? | Azure, Fabric and Databricks | 25 |
| Who agreed to this, and who fixes it? | People and paperwork | 26 |

### ETL and ELT

Every data system moves data in three steps. **Extract** means fetch it. **Transform** means clean and reshape it. **Load** means put it where people use it.

The order is a design choice.

| | ETL: transform, then load | ELT: load, then transform |
|---|---|---|
| **What lands in the store** | Only cleaned data | The raw data too |
| **Good when** | Rules are fixed, or raw data must not be stored for privacy reasons | Rules will change, and you will want to redo old work |
| **Where the work happens** | In your code, before storage | In the database or lake, after storage |
| **In our case** | The Monday run checks and summarises, then writes risks | Chapter 25 keeps raw visits in a “bronze” layer and refines them later |

### How to read the code in this part

The code lives in a small package called `mondaylist`, supplied with this book. Listings are copied from it by a script, so what you read is what was tested.

- **Run here:** all 36 automated tests, on Python 3.11, 3.13 and 3.14. The pipeline and the SQL also ran against a real PostgreSQL database. The PySpark example ran on a real local Spark.
- **Checked but not run:** the Kubernetes files (validated against the official schema) and the GitHub Actions files (validated by a syntax checker).
- **Not run at all:** the Docker image build, a real cluster, any Azure, Fabric or Databricks service, and any real language model. Where a chapter covers these, it says so.

### Practise the whiteboard

An interviewer or client may say, “Design this for me.” Use the same five steps every time, out loud:

1. **Ask first.** Who uses it, how often, how many rows, how late is too late, how private is it?
2. **Draw the flow** from source to user in five boxes or fewer.
3. **Name what breaks** at each arrow, and what happens then.
4. **State one trade-off** you chose, and what you gave up.
5. **Say how you would know** it is working.

### What to remember

> A model answers a question once. A system answers it every week, tells you when it cannot, and lets someone else fix it.

::: check
1. Why does this part use invented patients rather than the competition data?
2. The clinic’s cleaning rules change every month, and it wants old weeks recalculated each time. ETL or ELT?
3. In the whiteboard routine, why ask questions before drawing?

::: answers
**1.** Competition data may be used only for the competition, and patient-level data should not travel into demos. **2.** ELT. The raw data is kept, so old weeks can be redone under new rules. **3.** The right design for 200 rows a week is wrong for 200 million rows a day. You cannot know which you are drawing until you ask.
:::
:::

## Chapter 15. Code That Others Can Run

### The story

Meera’s doctor asks why she moved from tenth to third. The analyst who wrote the notebook is on leave. A colleague opens it and finds forty cells, a variable called `df_final2`, and a password in cell 3.

The model may be fine. Nobody can tell.

### Words used here

| Term | Plain-language meaning |
|---|---|
| **Module** | One `.py` file with related functions. |
| **Package** | A folder of modules that can be installed and imported by name. |
| **PEP 8** | Python’s agreed style guide, so that all code looks familiar. |
| **Type hint** | A note saying what kind of value goes in and comes out: `n: int`. |
| **Docstring** | A sentence at the top of a function saying what it does. |
| **Linter** | A tool that reads code and points out likely mistakes. |
| **Environment variable** | A named value the computer hands to a program when it starts. |
| **Virtual environment** | A private folder of libraries for one project, so projects do not disturb each other. |

### From notebook to package

```text
mondaylist/
  pyproject.toml          what this is and what it needs
  config.yaml             settings that may change
  sql/                    queries, kept as .sql files
  src/mondaylist/
    cindex.py             the score
    features.py           diary in, one row per patient out
    model.py              fit and predict
    store.py              the database
    client.py  service.py talking to other systems
    pipeline.py           puts the steps in order
  tests/                  one test file per topic
```

Each file has one job. That is what **modular** means. When the score is wrong you open `cindex.py`, not cell 27.

### Settings live outside the code

{{code:src/mondaylist/config.py:@dataclass(frozen=True):}}

**What it does:** Reads `config.yaml`, then lets an environment variable replace the database address.
**Why it exists:** The same code runs on a laptop with a small file database and in production with a real one. Only the settings differ. This is called **config-driven** design.
**Trap it avoids:** A password in the code. Anything committed to Git stays in its history, even after you delete it. Keep secrets in a `.env` file that Git ignores, or in a secret store.
**How to read it:** `frozen=True` means nobody can change a setting half-way through a run.

### Modern Python, in one page

{{code:examples/modern_python.py:P = ParamSpec:}}

It prints:

{{out:modern_python}}

| Feature | What it is for |
|---|---|
| `int \| float` | “Either type is fine.” Replaces the older `Union[int, float]`. |
| `TypeAlias` | A readable name for a type. Since Python 3.12 you can also write `type Risk = int \| float`. |
| `TypedDict` | A dictionary whose keys and value types are promised. |
| `ParamSpec` | Lets a decorator keep the hints of the function it wraps. |
| `match` | Chooses by shape or value. Clearer than a long `if` ladder. |
| `:=` (walrus) | Gives a name to a value while testing it. |
| `f"{n = }"` | Prints the name and the value. Handy when debugging. |

::: fix
**A date to know.** Your presentation lists Python 3.9 to 3.12. Python 3.9 stopped receiving security fixes on 31 October 2025 and 3.10 on 1 October 2026 ([Python’s own schedule](https://devguide.python.org/versions/)). This book uses 3.11 and later. If someone asks which versions you target, “3.11 or newer, because older ones no longer get security fixes” is a strong answer.
:::

### Tools: one job each

| Job | Tool | Command |
|---|---|---|
| Make a private environment | `venv`, or conda when you also need non-Python software | `python -m venv .venv` |
| Install packages | `pip`, or `uv`, which does the same much faster | `pip install -e ".[dev]"` |
| Pin exact versions | `pip-tools` or `uv` (or Poetry’s lock file) | `uv pip compile pyproject.toml -o requirements.txt` |
| Format | `ruff format`, or `black` | `ruff format .` |
| Find mistakes | `ruff` | `ruff check .` |
| Check type hints | `mypy` | `mypy src` |

**Why pin?** `pyproject.toml` says “any pandas below version 3”. `requirements.txt` says “exactly this pandas”. The first describes what you support. The second makes Monday’s run use the same libraries as Friday’s test.

A real example from this book’s own code: `ruff` flagged a `zip()` that would silently drop rows if two lists had different lengths. `mypy` flagged a dictionary whose keys might not be text. Neither had caused a failure yet. That is the point of these tools.

### Share it: packages, templates, versions

- **Internal package.** If a second project needs `cindex`, do not copy the file. Publish the package to your organisation’s private index and install it from there. One fix then reaches everyone.
- **Project template.** Tools such as cookiecutter ask a few questions and create the folder layout above, with tests and CI already in place. New projects start tidy.
- **Semantic versioning.** `MAJOR.MINOR.PATCH`. For version 1.4.2: a bug fix makes 1.4.3, a new option makes 1.5.0, and a change that breaks existing callers makes 2.0.0.
- **README and CHANGELOG.** The README says what it is and how to run it in five minutes. The CHANGELOG says what changed, for a person who is deciding whether to upgrade. Both are in the package.

::: live
**Show it live (3 minutes).** Open `config.yaml` and change `min_rows` from 50 to 500. Run `python -m mondaylist.pipeline`. The run stops and says why. Change it back. Say: “I changed behaviour without touching code, and the program refused an unsafe run by itself.”
:::

### What to remember

> Code is read far more often than it is written. Give each file one job, keep settings and secrets outside, and let tools do the arguing about style.

::: check
1. Why is deleting a password from the latest version of a file not enough?
2. You rename a function that other teams call. The version is 2.3.1. What is next?
3. What does `requirements.txt` promise that `pyproject.toml` does not?

::: answers
**1.** It remains in Git’s history. Treat it as leaked and replace it. **2.** 3.0.0, because existing callers will break. **3.** The exact version of every library, including the ones your libraries need.
:::
:::

## Chapter 16. From Diary to Table: pandas and NumPy

### The story

Leela’s file is a diary: day 0, ECOG 1. Day 56, ECOG 2. Asha’s has four entries. Meera’s has one. The model wants one row per woman. Someone must turn diaries into rows without losing anybody.

**pandas** handles tables with names. **NumPy** handles blocks of numbers very fast. pandas is built on top of NumPy.

### The central recipe

{{code:src/mondaylist/features.py:def summarise_ecog:def summarise_weight}}

Read it as a sentence, one line at a time: keep days up to the cut-off, drop repeats, sort, group by patient, summarise, add the change, tidy up. Writing it this way is called **method chaining**.

**Why it exists:** Every step is visible and nothing is stored under a vague name.
**Trap it avoids:** Forgetting to sort. “First” and “last” mean nothing in an unsorted diary.

### The join that loses or doubles patients

{{code:src/mondaylist/features.py:def build_features:}}

`how="left"` keeps every patient in the main table, even one with no visits. `validate="one_to_one"` stops the run if a patient appears twice. Without it, a repeated row silently doubles a patient, and that patient counts twice in the score.

### Six things you will be asked to do

{{code:examples/pandas_tour.py:print("1. groupby:}}

This is what it printed, on 300 invented patients:

{{out:pandas_tour}}

| Task | Remember |
|---|---|
| **groupby and agg** | Split into groups, summarise each, put the answers back together. |
| **pivot** | Long to wide. The gaps become `NaN`, which shows you who missed a visit. Use `pivot_table` when there can be repeats. |
| **Multi-index** | Two labels per row, here patient and day. `xs` takes a slice of the second one. |
| **resample** | Changes the time step, for example uneven visits to weekly. |
| **rolling** | A moving window. It smooths, and it is empty until the window fills. |
| **interpolate** | Fills gaps along a line. **Careful:** it uses the *next* visit too. Never let it reach past day 99. |

### Broadcasting: thinking in whole blocks

Chapter 4 counted pairs with two loops. NumPy can compare everyone with everyone in one step:

{{code:src/mondaylist/cindex.py:def cindex(:def case_score}}

`t[:, None] < t` stretches one column of days against one row of days and makes a full grid of yes and no. That stretching is **broadcasting**. On our machine it was tens of times faster than the loops, and gave the same answer.

**The price is memory.** 1,146 patients make a grid of 1.3 million cells, which is fine. 100,000 patients would make 10 billion, which is not. Then you use a sorted algorithm, such as the one in the `lifelines` library.

### Missing values: decide, do not default

| Situation | Reasonable choice |
|---|---|
| A visit was missed | Leave it missing. Use first, last and worst from what exists. |
| No visits at all | Keep the patient. Fill with the **training** median, and add a “was missing” flag. |
| A blank means “none”, as in earlier surgery | Fill with 0, after checking that this is what it means. |

The model code learns its fill values from the training patients only:

{{code:src/mondaylist/model.py:def fit_predict:def out_of_fold}}

### Similarity between two rows of numbers

NumPy also measures how alike two lists of numbers are, by the angle between them. This is **cosine similarity**: 1 means the same direction, 0 means unrelated. For lists scaled to length 1, it is just `a @ b`. Hold on to that idea. In Chapter 24 it finds the right page of this book.

### Choosing a file format

| Format | Use it when |
|---|---|
| **CSV** | A person or an old system must open it. It forgets types: dates and codes such as `007` come back wrong. |
| **Parquet** | Between your own steps. It keeps types, is small, and reads single columns quickly. |
| **Excel** | A colleague asked for it. Read it with care: merged cells and hidden sheets are common. |
| **JSON** | An API gave it to you. `pd.json_normalize` flattens nested parts. |
| **SQL table** | Several people or programs need the current version. |

::: live
**Show it live (5 minutes).** Repeat one patient’s row in the main table. Ask your audience how many rows the result will have, then run `build_features` and watch the check stop it. Now remove both `validate` arguments and run it again: no error, and one patient counted twice. Put the checks back.
:::

### What to remember

> Sort before “first” and “last”. Validate every join. Learn fill values from training patients only. Think in columns, not in loops.

::: check
1. After a join you have 1,152 rows, and you started with 1,146 patients. What happened, and which argument would have caught it?
2. Why can `interpolate` leak?
3. A colleague fills gaps with the median of all patients before making folds. What is wrong?

::: answers
**1.** Some patients matched more than one row on the right side. `validate="one_to_one"` would have raised an error. **2.** It draws a line towards the next known value, which may lie in the future. **3.** The held-out patients helped to choose the fill value, so the test is no longer fully unseen.
:::
:::

## Chapter 17. The Clinic’s Memory: SQL and Databases

### The story

On the second Monday the manager asks, “Who moved up since last week?” The list from last week was a file. It has been overwritten.

A **database** remembers. **SQL** is the language you use to ask it questions.

### Three tables

{{code:src/mondaylist/store.py:SCHEMA = :ADD_PATIENT}}

- A **primary key** names each row uniquely. Here a patient has one risk per run date, so the key is the pair.
- A **foreign key** (`REFERENCES`) says a visit must belong to a known patient. This is **referential integrity**.
- A **CHECK** refuses impossible values. ECOG 9 cannot get in.

This matters in practice. While this book was being written, the first version of the pipeline tried to save risks for patients who were not yet in the patient table. The foreign key refused, and a test caught it. Without that rule the database would have quietly held risks for nobody.

### One question, all the main tools

“For each patient, what is the latest ECOG by day 99, and how did it change since the visit before?”

{{code:sql/latest_ecog.sql::}}

| Piece | What it does |
|---|---|
| `WITH ranked AS (...)` | A **CTE**: a named step, so that the query reads from top to bottom. |
| `PARTITION BY patient_id` | Work inside each patient separately. |
| `ORDER BY day DESC` with `ROW_NUMBER()` | Number the visits, newest first. Number 1 is the latest. |
| `LAG(ecog)` | Look one row back: the visit before. |
| `LEFT JOIN` | Keep patients who have no visits. |

`ROW_NUMBER` and `LAG` are **window functions**. Unlike `GROUP BY`, they add a column without squashing the rows.

For Leela, with ECOG 1 on day 0 and 2 on day 56, the answer is one row: last day 56, ECOG 2, change +1.

**A test compares this query with the pandas version from Chapter 16 and expects the same answers.** Two independent routes to one number is a cheap and strong check.

### Values are never glued into SQL

```python
# WRONG: a "name" such as  x'; DROP TABLE patient; --  becomes a command
db.execute(f"SELECT * FROM patient WHERE patient_id = '{name}'")

# RIGHT: the value travels separately and is only ever a value
db.execute(text("SELECT * FROM patient WHERE patient_id = :id"), {"id": name})
```

The attack is called **SQL injection**. The cure is a **parameterised query**. We passed that nasty name to a real PostgreSQL database through `psycopg2`, and it came back as harmless text.

### Running twice must be safe

{{code:src/mondaylist/store.py:UPSERT_RISK = :def connect}}

This is an **upsert**: insert if new, update if known. If Monday’s run crashes and starts again, the table ends up the same as after one clean run. That property is **idempotency**, and Chapter 19 depends on it.

`engine.begin()` opens a **transaction**: either every row is saved or none is. Nobody ever sees half a list.

### Three ways to talk to a database from Python

| Way | What you write | Use it when |
|---|---|---|
| **psycopg2** | SQL text with `%s` placeholders | You want full control of PostgreSQL. |
| **SQLAlchemy Core** | SQL text with `:name`, any database | Analysis queries that you want to review as SQL. Our choice. |
| **SQLAlchemy ORM** | Python classes that stand for tables | An application that creates and edits single records. |

{{code:examples/orm_tour.py:class Patient(Base):if url :=}}

**ORM trap:** looping over patients and touching `p.visits` can send one query per patient. 1,000 patients means 1,001 queries. `selectinload` fetches all visits in one more query. This is known as the **N+1 problem**.

### Keep SQL under version control

- Queries live in `.sql` files, so a reviewer sees exactly what changed.
- Changes to tables are written as **migrations**: numbered scripts that every environment applies in the same order. Alembic does this for SQLAlchemy.
- When a query is slow, put `EXPLAIN ANALYZE` in front of it. If PostgreSQL reads the whole table to find a few rows, an **index** on the filtered column usually helps.

::: live
**Show it live (5 minutes).** Load two weeks of risks. Then write, from an empty screen, a query that joins the table to itself, or uses `LAG(risk) OVER (PARTITION BY patient_id ORDER BY run_date)`, and lists the patients who moved up. Say each clause aloud before typing it.
:::

### What to remember

> Let the database refuse bad data. Never build SQL by joining text. Make every write safe to repeat.

::: check
1. When do you need a window function rather than `GROUP BY`?
2. Why does the risk table use two columns as its key?
3. Which join would silently lose patients who have no visits?

::: answers
**1.** When you want a calculation across related rows but still need each row, such as “latest visit” or “change since last time”. **2.** One patient has many risks, one per Monday. Patient plus date is what is unique. **3.** An `INNER JOIN`.
:::
:::

## Chapter 18. Talking to Other Systems: APIs

### The story

Three hospitals hold the visits. None of them will e-mail you a file every week. Each offers a web address that answers questions from programs. That is an **API**. Later, the clinic’s own calendar wants to read *your* list, so you need to offer one too.

This chapter plays both sides: first the polite guest, then the careful host.

### Words used here

| Term | Plain-language meaning |
|---|---|
| **REST** | A common style in which each thing has an address, and `GET`, `POST`, `PUT` and `DELETE` act on it. |
| **Status code** | A three-digit summary. 200 worked, 401 who are you, 403 not allowed, 404 no such thing, 429 slow down, 503 busy. |
| **API key** | One long secret per caller. Simple. It works until someone replaces it. |
| **OAuth2** | A standard way to swap your credentials for a short-lived token. |
| **JWT** | A token that carries facts (“nurse”, “expires 08:15”) and a signature that proves nobody changed them. It is signed, **not hidden**. |
| **Pagination** | Sending a long answer in pages. |

### The guest: a client that behaves well

{{code:src/mondaylist/client.py:    async def _get:    async def visits}}

**Four manners in one function:**

1. **It shows its token** on every request, over HTTPS.
2. **It retries only what can recover.** 429, 502, 503 and 504 may pass. 401 or 404 will not fix itself, so it stops at once.
3. **It waits longer each time, with a random part.** This is **exponential backoff with jitter**. If the server says how long to wait in `Retry-After`, it obeys.
4. **It gives up politely.** After repeated failures a **circuit breaker** opens and later calls fail at once, which gives the hospital’s server room to recover.

{{fig:backoff}}

Why the random part? Imagine twenty clinics that all failed at 08:00:00. Without jitter they all come back at 08:00:01 and knock the server over again.

*An honest limit:* `Retry-After` may also be a date rather than a number of seconds. This teaching version does not read dates. Adding that is a good exercise.

### Pages: offset or cursor?

| | Offset: “skip 200, give me 100” | Cursor: “give me 100 after patient SYN00200” |
|---|---|---|
| **Simple?** | Yes. You can jump to page 7. | You can only go forward. |
| **New rows arrive while reading** | Rows can be repeated or missed | Safe |
| **Late pages** | Get slower: the database counts past everything skipped | As fast as the first |

{{code:src/mondaylist/client.py:    async def visits:    async def all_clinics}}

### Asking several clinics at once

{{code:src/mondaylist/client.py:    async def all_clinics:}}

Most of the time in a web call is waiting. `async` lets Python start the next call while the first one waits. The **semaphore** is a doorman: three calls at a time, no more.

`requests` is the best-known client library, and it is fine for one call at a time. `httpx` looks almost the same and can also work asynchronously.

### Getting a token with OAuth2

For one system talking to another, the usual form is the **client credentials** flow:

1. Your program sends its ID and secret to the token address.
2. It receives a token and a lifetime, often one hour.
3. It uses the token until shortly before it expires, then asks for a new one.

**Rotating a secret without a break** takes an overlap: create the new secret, make the server accept both, move every caller to the new one, then remove the old one. Swapping it in one step locks somebody out.

### The host: a small service with FastAPI

{{code:src/mondaylist/service.py:def reader:}}

**What it does:** Checks the token, then returns one page of risks for one date.
**Why `pydantic` models:** `Risk` and `Page` are a promise. FastAPI checks every reply against them and writes the documentation page from them, at `/docs`.
**Trap it avoids:** Accepting any signed token. It also checks who the token was meant for (`audience`) and when it ends (`exp`).
**Two health checks:** `live` means “the program is running”. `ready` means “I can reach my database, so send me traffic”. Chapter 21 uses both.

**FastAPI or Flask?** Flask is small, older and very widely used. You add checking and documentation yourself. FastAPI includes both and handles async calls. For a new data service, FastAPI saves work. For an existing Flask application, stay with Flask.

::: live
**Show it live (5 minutes).** Start the service and open `/docs`. Call the risks address without a token, and get refused. Add a token, and get page 1. Set `limit=1000` and get a clear 422 error that names the field. You wrote none of that checking by hand.
:::

### What to remember

> A good client retries only what can recover, waits longer each time, and stops. A good server promises a shape, checks who is asking, and sends pages.

::: check
1. Your call returns 401. Your colleague adds a retry loop. What will happen?
2. New patients are added while you page through a list. Which kind of pagination do you want?
3. Is it safe to put a patient’s diagnosis inside a JWT?

::: answers
**1.** It will fail several times instead of once. A wrong token stays wrong. **2.** Cursor pagination, ordered by a stable key. **3.** No. Anyone who holds the token can read it. The signature stops changes, not reading.
:::
:::
