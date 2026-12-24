# mondaylist

The teaching code for the case-based textbook. It builds a fictional clinic's Monday list, which ranks patients by risk of progression. **All patients are synthetic.** It is for learning and is not a medical device.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest --cov=mondaylist
python -m mondaylist.pipeline      # writes out/<date>/submission.csv
```

Start the API with a throwaway secret of your own:

```bash
export DATABASE_URL=sqlite:///monday.db
export JWT_SECRET=$(python -c "import secrets; print(secrets.token_hex(32))")
uvicorn mondaylist.service:app --port 8000
```

## What was checked, and what was not

Run on 24 December 2026: the tests (Python 3.11, 3.13 and 3.14), ruff, mypy, bandit and pip-audit; the pipeline and SQL on a real PostgreSQL server; `examples/spark_tour.py` on local Spark 4.3 with Delta 4.5; the LangChain example with a scripted stand-in model.

Checked but not run: the Kubernetes files (kustomize and kubeconform) and the GitHub Actions files (actionlint).

Not run: the Docker build, Compose, a real cluster, GitHub Actions itself, and any real language or embedding model.

## Examples

Each file in `examples/` runs on its own, for example `python examples/pandas_tour.py`. `chunk_tour.py` needs `pypdf python-docx beautifulsoup4 reportlab`, `langchain_tour.py` needs `langchain langgraph`, `mlflow_tour.py` needs `mlflow` and a database file name, and `spark_tour.py` needs `pyspark delta-spark`, Java and an empty folder name.
