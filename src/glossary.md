| Term | Plain-language meaning |
|---|---|
| **Adverse event** | Unwanted medical problem during treatment. |
| **AFT (Accelerated Failure Time)** | Model where features speed up or slow down time to event. |
| **Audit** | A check that a feature or pipeline follows the rules. |
| **Baseline** | Measurements at the start, before treatment effect. |
| **Domain shift** | Training patients and test patients come from different settings. |
| **Landmark** | The day from which you predict. Here day 99. |
| **Registry** | An organised record of patients in everyday care. |
| **Brier score** | How close predicted probabilities are to reality. Lower is better. |
| **Boosting** | Building many small corrections in sequence. |
| **Calibration** | Whether predicted risks match real frequencies. |
| **Censoring / censored** | Follow-up ended before the event; true event time unknown. |
| **C-index / concordance** | Share of usable patient pairs ranked in correct order. |
| **CoxPH** | Cox proportional hazards model. |
| **CoxBoost** | Cox model improved by boosting. |
| **ECOG** | 0–5 score for daily activity ability. |
| **Ensemble** | Average/combination of several models. |
| **Feature** | A column the model is allowed to use. |
| **Hazard** | Immediate risk of event right now, given survival so far. |
| **Leakage** | Future information sneaking into a prediction feature. |
| **Lesion** | Area of abnormal tissue. |
| **Metastasis** | Cancer spread to another body part. |
| **OOF (out-of-fold)** | Predictions on folds the model did not train on. |
| **PFS (progression-free survival)** | Time until progression or death. |
| **PROGRESSDAY** | Days until progression, or until follow-up stopped. |
| **PROGRESS** | 1 if progression was seen, 0 if censored. |
| **Progression** | Cancer measurably worsening. |
| **QS** | Questionnaire / patient-reported survey data. |
| **QT interval** | Part of heart electrical cycle on ECG. |
| **RECIST** | Standard rules for tumour response. |
| **Stratified** | Folds balanced by event/censoring share. |
| **Survival analysis** | Statistics for time-to-event with censoring. |
| **Trajectory** | How a measurement changes over time. |
| **Vacuous audit** | A check that passes because it checked nothing. |
| **XGBoost** | Fast gradient-boosted tree library. |

**Engineering words**

| Term | Plain-language meaning |
|---|---|
| **API key** | One long secret that identifies a caller. |
| **ADR** | One page that records a design decision and its reasons. |
| **Agent** | A language model that chooses its own next step and may use tools. |
| **Backoff and jitter** | Waiting longer after each failure, with a random part. |
| **BM25** | A keyword search that gives rare words more weight. |
| **Broadcasting** | NumPy stretching small arrays to compare whole blocks at once. |
| **Checkpoint** | A saved finished step, so that a restart does not begin again. |
| **Chunk** | A piece of a document that makes sense alone. |
| **CI/CD** | Automatic checks for every change, and an automatic path to release. |
| **Circuit breaker** | A rule that stops calling a service that keeps failing. |
| **Container** | A program packed with everything it needs to run. |
| **CTE** | A named step inside an SQL query. |
| **Data contract** | A written promise of what data will look like. |
| **Dead letter** | The place where refused rows wait, with the reason. |
| **Delta table** | Parquet files plus a log of changes. |
| **Embedding** | A list of numbers that stands for the meaning of a text. |
| **ETL / ELT** | Two orders for moving data: clean before storing, or store before cleaning. |
| **Fixture** | Something prepared before a test and tidied up afterwards. |
| **Idempotent** | Giving the same result however often it runs. |
| **JWT** | A signed token that carries facts and an end time. |
| **Medallion** | Bronze, silver and gold copies of data, each cleaner than the last. |
| **Mock** | A stand-in for an outside system during a test. |
| **Pagination** | Sending a long answer in pages. |
| **Parameterised query** | SQL where values travel separately from the command. |
| **Pod** | One running copy of a program in Kubernetes. |
| **Prompt injection** | Text in a document that tries to give a language model orders. |
| **RAG** | Finding the right passages first, then letting a model answer from them. |
| **RBAC** | Rules about who may do what. |
| **Recall at k** | How often the right passage is among the first k found. |
| **Schema drift** | The shape of incoming data changed without notice. |
| **Semantic version** | MAJOR.MINOR.PATCH: breaks, adds, repairs. |
| **Upsert** | Insert if new, update if known. |
| **Virtual environment** | A private folder of libraries for one project. |
| **Window function** | SQL that calculates across related rows and keeps each row. |