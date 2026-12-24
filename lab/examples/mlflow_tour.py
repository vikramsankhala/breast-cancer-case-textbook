"""Record several seeds as one experiment, so nobody can report only the lucky one."""

import sys

import mlflow
import numpy as np

from mondaylist.features import build_features
from mondaylist.model import out_of_fold
from mondaylist.synth import make_patients

mlflow.set_tracking_uri(f"sqlite:///{sys.argv[1]}")
mlflow.set_experiment("monday-list")
data = build_features(**make_patients(400, seed=3))
with mlflow.start_run(run_name="cox-penalised"):
    mlflow.log_params({"model": "cox", "penalizer": 0.1, "folds": 5})
    scores = [out_of_fold(data, seed=s) for s in range(5)]
    for step, score in enumerate(scores):
        mlflow.log_metric("oof_cindex", score, step=step)
    mlflow.log_metrics({"mean": float(np.mean(scores)), "sd": float(np.std(scores, ddof=1))})
print(
    "seeds:",
    np.round(scores, 4),
    f"mean {np.mean(scores):.4f}, SD {np.std(scores, ddof=1):.4f}",
)
