## Chapter 19. When Monday Goes Wrong: Pipelines and Data Quality

### The story

It is five o’clock on Monday morning. The South clinic has sent an empty file. The North clinic has renamed a column. The East clinic sent everything twice. At eight, forty people will open the list.

A **pipeline** is a fixed series of steps that runs without you. The question is not whether an input will be wrong. It is what your pipeline does on that day.

### The run, step by step

{{code:src/mondaylist/pipeline.py:def run(:if __name__}}

{{fig:pipeline}}

### Seven habits, and where to see each one

| Habit | Meaning | In the code |
|---|---|---|
| **Idempotent** | Running twice gives the same result as running once | Fixed folder per date, and an upsert |
| **Checkpoint** | Save finished steps, so that a restart does not begin again | `features.parquet`, written under a temporary name and then renamed |
| **Dead letter** | Put bad rows aside with the reason. Do not drop them, and do not stop for one | `dead_letter.json` |
| **Fail loudly** | Stop when the whole input looks wrong | `min_rows`, and `check_output` |
| **Observable** | Leave a trail that a machine can search | One JSON line per stage |
| **Modular** | Each step can be tested alone | Small functions |
| **Config-driven** | Limits live in settings | `settings.min_rows` |

Two of these seem to disagree: “do not stop for one bad row” and “stop when it looks wrong”. Both are right. One odd row is normal. An empty file is a different kind of event. `min_rows` marks the line between them.

A log line looks like this:

```json
{"stage": "check", "rows_in": 183, "rows_ok": 183, "dead_letter": 0}
```

**A trap in this very design.** The checkpoint is per date. If the East clinic sends a corrected file on the same Monday, a rerun would reuse the old features. Delete the checkpoint after a correction, or put a fingerprint of the input into its file name. Every cache needs an answer to “when is this out of date?”

### A contract for data

A **data contract** says what good data looks like, so that a change becomes an error with a name rather than a strange number three steps later.

{{code:src/mondaylist/contracts.py:class EcogRow:def profile}}

Two bad rows and what came back:

| Row | Reason given |
|---|---|
| ECOG is 9 | Input should be less than or equal to 5 |
| A new column `MOOD` appears | Extra inputs are not permitted |

The second one is **schema drift**: the shape of the data changed and nobody told you. `extra="forbid"` turns it into a message.

### The daily health check

| Check | Question | What a failure usually means |
|---|---|---|
| **Row count** | As many as a normal Monday, give or take 20%? | A file is missing or doubled |
| **Nulls** | Has any column become emptier? | A renamed field |
| **Types and ranges** | Is ECOG between 0 and 5? | A unit or coding change |
| **Uniqueness** | One row per patient and day? | A file sent twice |
| **Referential integrity** | Does every visit belong to a known patient? | Files loaded in the wrong order |
| **Freshness** | Is the newest visit from last week? | A feed that stopped, quietly |

**Profiling** is the quick first look that tells you what normal is. From the package, on invented patients:

```text
                        min      max    mean  null_pct  unique_pct
N_SITES                1.00     4.00    2.59       0.0        1.33
YEARS_SINCE_THERAPY    0.03    20.19    3.78       0.0       82.00
PROGRESSDAY          104.00  1899.00  591.24       0.0       89.33
```

`PROGRESSDAY` starting at 104 is what you want to see. A minimum of 12 would mean something is badly wrong.

### Alerts and incidents

An alert should mean “a person must act”. If half of them can be ignored, all of them will be.

When something does break, work in this order:

1. **Notice.** An alert or a phone call. Write down the time.
2. **Contain.** Show last week’s list, clearly labelled, instead of a wrong new one.
3. **Diagnose.** What changed? Read the log line for each stage and find the first number that looks odd.
4. **Fix, then rerun.** Idempotency makes the rerun safe.
5. **Learn.** Write a short review without blame.

**An invented review for this case**

> **What happened.** On 11 January, 38 of 60 patients were ranked without their ECOG visits, and the list was wrong for 90 minutes.
> **Root cause.** The North clinic renamed `ECOGDAY` to `VISITDAY`. All its rows went to the dead letter file. `min_rows` was set to 10, so the run continued.
> **Why we did not notice.** Nobody was told when the dead letter file grew.
> **Actions.** Raise `min_rows` to 150, close to a normal Monday’s 180. Alert when more than 5% of rows are refused. Agree a data contract with the clinics.

Notice that the actions change the system. “Be more careful” is not an action.

::: live
**Show it live (5 minutes).** Set one ECOG value to 9 and run. The list still appears, and the bad row waits with its reason. Then send only 5 patients and run. The pipeline refuses. Then run a good file twice and count the rows in `risk_score`: still 60.
:::

### What to remember

> Expect bad input. Keep one bad row aside, stop for a bad file, make every rerun safe, and tell a person only when a person must act.

::: check
1. Why write a file under a temporary name and rename it afterwards?
2. The run produced 60 rows, all with the same risk. Which check in the table catches that? What would you add?
3. Is “fill the missing column with zeros and carry on” good resilience?

::: answers
**1.** If the program dies while writing, the real name never points at half a file. **2.** None of them does. Add a check that the predictions are not all equal. **3.** No. It hides a broken feed and produces a confident wrong list. Refuse the rows, or stop.
:::
:::

## Chapter 20. Tests That Can Fail

### The story

Remember the v1 audit in Chapter 8. It reported zero problems because it had looked at zero tables. It looked exactly like success.

You already wrote the best sentence in this book about testing:

> A test that cannot fail is not a test.

This chapter turns that sentence into a habit.

### Your first tests

{{code:tests/test_cindex.py:@pytest.mark.parametrize:def test_shifting}}

- **`parametrize`** runs one test on several cases. Here: perfect order, upside-down order, no opinion.
- The answers 1.0, 0.0 and 0.5 were worked out **by hand** in Chapter 4. A test that copies its expected answer from the program only proves that the program has not changed.
- The second test compares our score with a trusted library, on data full of ties. Ties are where hand-written C-index code usually goes wrong.

### Test the audit itself

This is the test that the v1 audit was missing:

```python
def audit(tables, cutoff=99):
    checked = {name: len(t) for name, t in tables.items()}
    late = {name: int((t["DAY"] > cutoff).sum()) for name, t in tables.items()}
    if not checked or min(checked.values()) == 0:
        raise ValueError(f"nothing was checked: {checked}")
    return checked, late


def test_audit_sees_a_planted_leak(clean_tables):
    clean_tables["ecog"].loc[0, "DAY"] = 120      # break it on purpose
    _, late = audit(clean_tables)
    assert late["ecog"] == 1


def test_audit_refuses_to_check_nothing():
    with pytest.raises(ValueError, match="nothing was checked"):
        audit({})
```

Three ideas are at work: **report how much was checked**, **treat “checked nothing” as an error**, and **plant a fault** to prove the alarm works.

### Fixtures: a prepared table before each test

A **fixture** prepares what a test needs, and tidies up afterwards.

{{code:tests/conftest.py:@pytest.fixture(scope="session"):}}

| Kind | In the code | Use it for |
|---|---|---|
| **Session scope** | `training` | Slow to make and never changed. Built once. Other scopes are function (the default), class, module and package. |
| **Factory** | `make_today` | Each test asks for its own size and seed. |
| **Set-up and tidy-up** | `engine`, with `yield` | Code after `yield` runs when the test ends. |
| **Autouse** | `no_real_secrets` | Runs for every test without being asked. |

pytest finds `conftest.py` by its name, so its fixtures need no import.

### Mocks: a stand-in for the outside world

You cannot ask a hospital to fail on demand. So the test plays the hospital:

{{code:tests/test_api.py:def test_waits_as_told:def test_a_wrong_token}}

The fake replies “busy”, “broken”, “fine”. The waiting is faked too, so the test takes milliseconds. **Trap:** a mock only knows what you believe about the real system. Keep at least one test that touches the real thing, away from every commit.

### Four kinds of test, and a fifth for language models

{{fig:pyramid}}

| Kind | Question | Example here |
|---|---|---|
| **Unit** | Does this function work alone? | The C-index on four patients |
| **Integration** | Do the parts fit together? | Pipeline, database and API: 60 patients in, 60 seen exactly once across the pages |
| **Data quality** | Is today’s data fit to use? | The contract refuses day 120 |
| **Model** | Is it better than guessing on unseen patients? | Out-of-fold C-index above 0.55 on made-up data |
| **LLM evaluation** | Does the assistant find the right page and refuse to invent? | Chapter 24 |

### Coverage: a torch, not a trophy

Coverage is the share of lines that ran during the tests. For `mondaylist` it is 98%. It shows you where **no** light falls. It does not show that the lit parts are right: a test with no `assert` still counts as coverage. Set a floor, such as 90%, so that it cannot slide.

::: live
**Show it live (4 minutes).** In `cindex.py` change `r[:, None] > r` to `>=`. Run the tests. Two fail: the “no opinion” case and the comparison with the library. Say: “I broke it in the way that is hardest to see, and the ties caught it.” Undo it.
:::

### What to remember

> Work out the expected answer without the program. Break the code on purpose and watch a test go red. Count what was checked.

::: check
1. A test calls the pipeline and checks nothing. Coverage rises to 95%. What has it proved?
2. Why is the training fixture session-scoped, while `make_today` is a factory?
3. How would you prove that a leakage audit works?

::: answers
**1.** Only that the pipeline did not crash on that input. **2.** Training data is slow to make and nobody changes it, so it is shared. Tests edit today’s data, so each needs its own copy. **3.** Plant a leak and check that the audit reports it. Then give it nothing and check that it complains.
:::
:::

## Chapter 21. The Same Box Everywhere: Docker and Kubernetes

### The story

“It works on my laptop.” The clinic’s server has another Python, no `lifelines`, and nobody who knows why.

A **container** is a sealed lunch box: your program, its libraries and its settings file, packed together. It opens the same way everywhere. **Docker** packs the box. **Kubernetes** looks after many boxes on many machines.

*The files below were checked against the official rules, but the image was not built and no cluster was used while writing this book.*

### Packing the box

{{code:deploy/Dockerfile::}}

| Line | Reason |
|---|---|
| **Two `FROM` lines** (multi-stage) | The first stage has the build tools. The second copies only the result, so the final box is smaller and has less to attack. |
| **`requirements.txt` copied before `src`** | Docker reuses unchanged layers. You edit code daily and libraries rarely, so rebuilds stay fast. |
| **Pinned versions** | Today’s box and next month’s are the same. |
| **`USER 10001`** | Not the administrator. If someone breaks in, they can do less. |
| **`HEALTHCHECK`** | Docker can ask, “Are you alive?” |

**Trap:** `COPY . .` can pack your `.env` file with its secrets into the image. List what you copy, and keep a `.dockerignore`.

### Several boxes on one laptop: Compose

{{code:compose.yaml::}}

One command, `docker compose up`, starts a database and the service on a private network. The **volume** keeps the data when the container is replaced. `condition: service_healthy` makes the service wait until the database really answers, not merely until it has started.

### Kubernetes: you state the wish, it does the work

You do not say “start a container”. You write “there should always be two”, and Kubernetes keeps making that true.

{{fig:k8s}}

{{code:deploy/base/k8s.yaml:kind: Deployment:kind: Service}}

| Object | Plain-language meaning |
|---|---|
| **Pod** | One running copy, the smallest unit. |
| **Deployment** | “Keep this many copies, and replace them gently.” |
| **Service** | One steady address in front of copies that come and go. |
| **ConfigMap / Secret** | Settings / passwords, handed to the container. A Secret is only encoded by default, so limit who can read it. |
| **HPA** | Adds copies when they are busy and removes them when they are not. |
| **CronJob** | Runs a task on a schedule. Ours: Mondays at 5:00, India time. |
| **Namespace** | A walled area, for example one for each team or environment. |
| **ServiceAccount and Role (RBAC)** | Who may do what. Ours may update the deployment and nothing else. |

**Rolling update.** `maxUnavailable: 0, maxSurge: 1` means: start one new copy, wait until it is *ready*, then stop an old one. If the new version never becomes ready, the old one keeps serving.

**Requests and limits.** The request is a reserved seat. The limit is the wall. Above its memory limit a container is killed. Above its CPU limit it is only slowed, which is why we set a memory limit and no CPU limit here.

**Live or ready?** Failing *liveness* restarts the copy. Failing *readiness* only stops sending it visitors. If you put the database check under liveness, a short database fault restarts every copy at once and turns a small problem into a large one.

### One set of files, several environments

- **Kustomize** starts from a base and applies small changes. The package has a staging overlay that changes the namespace, the version and the number of copies in ten lines.
- **Helm** is a package manager with templates and versions. It suits software that many teams install with different settings.

### Watching it run

**Observability** has three parts. **Metrics** are numbers over time: how many patients, how long, how many errors. **Logs** are what happened, line by line. **Traces** follow one request through several services. For this case, start with one number that a nurse would understand: “Was the list ready by eight?”

### Three things that will go wrong

| You see | It usually means | First look |
|---|---|---|
| `CrashLoopBackOff` | The program starts and dies, again and again | `kubectl logs <pod> --previous` |
| `ImagePullBackOff` | The image name is wrong, or access is missing | `kubectl describe pod <pod>` |
| `OOMKilled` | It went over its memory limit | Compare actual memory with the limit |

::: live
**Show it live (3 minutes, with a cluster).** Delete one pod and watch a new one appear while the service keeps answering. Say: “I did not restart it. I said there should be two, and there are two.”
:::

### What to remember

> A container makes the machine stop mattering. Kubernetes keeps your written wish true. Tell it clearly when a copy is alive and when it is ready.

::: check
1. Why are the libraries copied and installed before the code?
2. The database is down for a minute. Which probe should fail?
3. The CronJob from last Monday is still running when the next one is due. What does `concurrencyPolicy: Forbid` do?

::: answers
**1.** So that the slow library layer is reused when only the code changed. **2.** Readiness. Restarting the service would not repair the database. **3.** It skips the new run, so two runs never write at the same time.
:::
:::

## Chapter 22. Every Change, Checked: CI/CD

### The story

On Friday at five, somebody fixes “just one line”. On Monday the list is upside down: the lowest risk is on top.

**CI** (continuous integration) means every change is tested automatically before it joins the main code. **CD** (continuous delivery) means every accepted change is packed and ready to go live, with a person’s approval at the last door.

### The road from an idea to Monday

{{fig:cicd}}

### The checks

{{code:.github/workflows/quality.yml::}}

| Part | Why it is there |
|---|---|
| **`workflow_call`** | Makes this a reusable workflow. Twenty projects can share one set of rules. |
| **`matrix`** | The same tests on four Python versions, at the same time. |
| **`cache: pip`** | Downloads are remembered, so runs are faster. |
| **`--cov-fail-under`** | The coverage floor. Below 90%, the change is refused. |
| **Artifact** | The coverage report is kept so that people can open it. |
| **bandit** | Looks for risky patterns in our own code. |
| **pip-audit** | Looks for known holes in the libraries we use. |

*Checked for syntax. It was not run on GitHub while writing this book.*

**A real example.** When we ran `pip-audit` for this book, it reported a flaw in Pillow, an image library that arrives with one of our libraries. No fixed version existed yet. The choices were:

- turn the check off, which is wrong, because it would hide the next one;
- stop all work, which is out of proportion;
- **read it, decide, write down why, and set a condition for removing the exception.** The flaw needs a specially made image, and our program opens no images. That is the comment you see in the file.

### From accepted to live

{{code:.github/workflows/ci.yml:jobs::}}

- **On a pull request** only the checks run.
- **On `main`** the image is built and stored in a **registry**, labelled with the exact commit. Never deploy a label like `latest`: you cannot tell what it is, or go back to it.
- **`environment: production`** can pause until a named person approves. You set that rule in the repository settings.
- **`schedule`** runs the checks every night, because libraries develop new holes even when your code rests.
- **Branch protection**, also a repository setting, refuses any change to `main` that has not passed the checks and been read by another person.

The last step here only prints a message. A real one would change the image label in the cluster, wait for the rolling update, and **roll back** if the health check failed.

### Gates for models and for language models

Ordinary tests ask, “Does it run?” Two further gates ask, “Is it still good?”

- **Model gate:** refuse a new model whose out-of-fold C-index falls more than the seed wobble below the current one.
- **Retrieval gate:** refuse a new way of cutting or searching the text if it finds the right page less often. In our tests the floor is 80% of the test questions.

### GitHub Actions and Azure DevOps

| | GitHub Actions | Azure DevOps |
|---|---|---|
| **File** | `.github/workflows/*.yml` | `azure-pipelines.yml` |
| **Shared rules** | Reusable workflows | Templates |
| **Approval** | Environments | Environments with approvals and checks |
| **Around it** | Issues, pull requests, packages | Boards, Repos, Artifacts, Test Plans |

The ideas are the same. Only the spelling changes.

::: live
**Show it live (5 minutes).** Open a pull request that flips a sign in the C-index. Show the red cross, open the failing test, and point at the merge button that does not work. Then push the fix.
:::

### What to remember

> No change reaches a patient list without a machine’s check and a person’s reading. Label what you ship, so that you can go back.

::: check
1. Why run the checks at night when nobody has changed the code?
2. Which test in Chapter 20 would have stopped the upside-down list?
3. Why is the `latest` label a poor choice for production?

::: answers
**1.** New security holes are published, and unpinned tools move, without any change of yours. **2.** The one with known answers: an upside-down order must score 0.0. **3.** It points to something different every week. You cannot say what is running or return to it.
:::
:::
