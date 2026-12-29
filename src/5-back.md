## Appendix A. Skill Map

Every skill in the presentation, where this book teaches it, and how honestly it fits the breast cancer case.

- **Natural**: the Kaggle work itself needs it.
- **Extension**: it needs the invented Monday list.
- **Beside the case**: it is taught around the case, and does not improve the prediction.

| Skill in the presentation | Slides | Chapter | Fit | What was run |
|---|---|---|---|---|
| Python scripting, modules, PEP 8, hints, docstrings | 4, 5, 39 | 15 | Natural | Run |
| Modern Python: unions, `match`, walrus, TypedDict, ParamSpec | 43 | 15 | Natural | Run |
| Environments and tools: pip, uv, pip-tools, venv, ruff, black, mypy | 43 | 15 | Natural | ruff, mypy and uv run. Poetry, conda and black described |
| YAML and `.env` configuration | 5, 31, 32 | 15 | Natural | Run |
| pandas: chaining, missing values, groupby, pivot, multi-index, resample, rolling | 9 | 16 | Natural | Run |
| NumPy: broadcasting, percentiles, correlation, similarity | 9 | 16, 24 | Natural | Run |
| CSV, Parquet, Excel, JSON, SQL sources | 9 | 16, 19 | Natural | CSV, Parquet, JSON and SQL run |
| SQL: joins, CTEs, window functions, parameterised queries | 4, 8 | 17 | Extension | Run on SQLite and PostgreSQL |
| SQLAlchemy, ORM, psycopg2, versioned SQL | 8 | 17 | Extension | Run. Migrations described |
| API clients: httpx, retries, jitter, pagination, asyncio | 4, 6, 7 | 18 | Extension | Run against a simulated server |
| API servers: FastAPI, pydantic, JWT, health checks | 6, 7 | 18 | Extension | Run in tests |
| Flask, API keys, OAuth2, secret rotation | 6, 7 | 18 | Extension | Described |
| Pipeline design: idempotent, observable, modular, config-driven | 31, 32 | 19 | Extension | Run |
| Resilience: retry, dead letter, circuit breaker, checkpoint, alerts | 33 | 18, 19 | Extension | Run. Alerts described |
| Data quality: contracts, profiling, integrity, freshness, drift | 55 | 17, 19 | Natural | Run. Freshness described |
| ETL and ELT | 53, 54 | 14, 25 | Extension | Both patterns run |
| pytest: fixtures, parametrise, mocks, coverage gates | 5, 34–36 | 20 | Natural | Run |
| Unit, integration, data quality and LLM evaluation tests | 34–36 | 20, 24 | Natural | Run |
| Docker: multi-stage, pinned, non-root, health check, Compose | 15 | 21 | Extension | Written, not built |
| Kubernetes: rollouts, HPA, ConfigMaps, RBAC, CronJob, Kustomize | 16, 40 | 21 | Extension | Checked against the schema, not deployed |
| Helm, monitoring | 16, 40 | 21 | Extension | Described |
| GitHub Actions: matrix, reusable, cache, gates, approvals, security scans | 17–20 | 22 | Extension | Syntax checked. The scans were run by hand |
| Azure DevOps | 28 | 22 | Extension | Described |
| README, CHANGELOG, semantic versions | 23 | 15 | Natural | In the package |
| Reusable packages, templates, shared libraries | 37, 38 | 15 | Extension | Package run. cookiecutter described |
| LLM: prompts, versions, parsing, checks | 11, 51 | 23 | Beside the case | Run with a stand-in model |
| LangChain: chains, agents, tools, memory | 11 | 23 | Beside the case | Run with a stand-in model |
| RAG: ingestion, chunking, FAISS, BM25, hybrid, MMR, recall | 12, 13, 52 | 24 | Beside the case | Run with a stand-in embedding |
| ChromaDB, cross-encoder, incremental updates | 12, 13, 52 | 24 | Beside the case | Described |
| Data Lake Gen2, Data Factory, Fabric, Synapse | 24–28 | 25 | Extension | Described |
| Databricks: PySpark, Delta, MLflow | 24–28 | 25 | Extension | Run locally, not on Databricks |
| Incident response and root cause | 40 | 19 | Extension | Worked example |
| Pull requests, ADRs, issues, stakeholder notes | 44, 45 | 26 | Natural | Worked examples |
| Review, branches, rebase, squash, conventional commits | 56 | 26 | Natural | Described |
| Live coding, whiteboard, screen sharing | 29, 30 | 14, 27 and every “Show it live” | Natural | Rehearsals |

**Left out on purpose.** Slides about employment history, fit for a role, a ramp-up timeline and contact details are claims about a person, not skills a case can teach. SAP’s own services have no counterpart in this data.

## Appendix B. What Changed from the First Edition

| Topic | First edition | This edition | Chapter |
|---|---|---|---|
| When we predict | At baseline, day 0 | On day 99. Everything up to then is allowed | 1, 5, 7 |
| The score | One C-index | Average of a registry and a trial C-index | 4, 13 |
| OOF 0.6246 against public 0.67 | “Easier” test set | The trial half is probably near 0.715 | 7, 13 |
| Kind of data | Clinical trial, with labs and lesion sizes | Registry, with nine named files | 5 |
| Column names | PFSDAY, PFSEVENT | PROGRESSDAY, PROGRESS | 3 |
| v2 audit | Proves there is no peeking | One of its two checks can never fail | 8, 20 |
| Day 30 and day 60 landmarks | Drop earlier progressors | Nobody progresses before day 100. Use windows inside days 0–99 | 13 |
| Competing risks | Worth testing | Not possible: no separate label for death | 13 |
| Lockbox | Confirms a +0.02 gain | Too small for that. Use it as a veto | 13 |
| XGBoost Cox (0.6015, and 0.6024 or lower) | Rejected, because “tuning can hurt” | Scores not valid: censored patients were labelled as progressed. Awaiting a rerun | 9, 12 |
| Submission | A file you upload | A notebook that Kaggle reruns | 11 |

Your own results (0.6246, 0.67, 0.6257, 0.6274, 0.6237, 0.6201, 0.6015 and 0.6024) are kept exactly as you recorded them. They come from your notebook and could not be rechecked here. Two of them, 0.6015 and 0.6024, are the XGBoost Cox scores. They are kept only as a record and are **not valid results**, because the training labels were wrong (Chapter 9).

## Appendix C. Glossary

The first part of this glossary is yours. The second part adds the engineering words.

{{glossary}}

## Appendix D. Project Timeline

{{timeline}}

## Appendix E. Run-It-Yourself Checklists

**For the competition**

{{checklist}}

**For the Monday list**

- [ ] `pytest` passes, and at least one test has been seen to fail.
- [ ] No secret in the code, the image or the log.
- [ ] A second run changes nothing.
- [ ] Refused rows are counted, and somebody is told when there are many.
- [ ] The image label names an exact version.
- [ ] Last week’s list can be shown again within five minutes.
- [ ] A person other than you has run it from the README.

## Appendix F. Sources

- Competition facts: [the competition page](https://www.kaggle.com/competitions/novartis-breastcancer) and the overview you saved. File and patient counts come from the public notebook you saved and [a participant’s public project](https://github.com/ameye/kaggle-novartis-breastcancer), which is also the source of the seed spread and the 818 trial-like patients. The full competition rules page could not be opened from here, so read it yourself before submitting.
- Python versions: [Python Developer’s Guide](https://devguide.python.org/versions/).
- LangChain: [version 1 migration guide](https://docs.langchain.com/oss/python/migrate/langchain-v1).
- Fabric and Data Factory: [Microsoft’s comparison](https://learn.microsoft.com/fabric/data-factory/compare-fabric-data-factory-and-azure-data-factory).
- Databricks names: [renamed products](https://docs.databricks.com/gcp/en/resources/product-name-changes).
- Simulations: `examples/noise_sim.py` in the package. Invented patients, about half censored, with a true C-index near 0.66.

*This book teaches a data problem with public competition facts and invented patients. It is not medical advice, and `mondaylist` is not a medical device.*
