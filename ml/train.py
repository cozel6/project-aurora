# ml/train.py
# PC/Mac only: load prepared matrix -> StandardScaler + RandomForest -> metrics -> export .joblib.
# Never on the Pi. Run from repo root: python -m ml.train
import sys
from datetime import date
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from common.labels import Label
from common.schema import FEATURE_NAMES, FEATURE_SCHEMA_VERSION

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "datasets" / "aurora_train.npz"
MODELS = ROOT / "ml" / "models"
SEED = 42


# scaler fits ONLY on what's passed -> pass train split (Pipeline avoids leakage automatically)
def train(X, y):
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("rf", RandomForestClassifier(n_estimators=150, class_weight="balanced", random_state=SEED)),
    ])
    pipe.fit(X, y)
    return pipe


def evaluate(pipe, X_test, y_test):
    pred = pipe.predict(X_test)
    labels = sorted(set(y_test.tolist()))
    names = [Label(i).name for i in labels]
    print(classification_report(y_test, pred, labels=labels, target_names=names))
    print("confusion matrix (rows=true, cols=pred):")
    print(confusion_matrix(y_test, pred, labels=labels))


# one .joblib = one dict (scaler lives INSIDE the pipeline) so inference loads the whole contract at once
def save_model(pipe, path):
    joblib.dump({
        "model": pipe,
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "feature_names": FEATURE_NAMES,
        "model_version": f"rf_v1_{date.today().isoformat()}",
    }, path)


def load_model(path):
    bundle = joblib.load(path)
    if bundle["feature_schema_version"] != FEATURE_SCHEMA_VERSION:   # catch train<->inference drift
        raise ValueError(
            f"schema drift: model={bundle['feature_schema_version']} code={FEATURE_SCHEMA_VERSION}")
    return bundle


def main():
    if not DATA.exists():
        sys.exit(f"Missing {DATA} - run `python -m ml.prepare` first")
    d = np.load(DATA, allow_pickle=True)
    X, y = d["X"], d["y"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    pipe = train(X_tr, y_tr)
    evaluate(pipe, X_te, y_te)
    MODELS.mkdir(parents=True, exist_ok=True)
    out = MODELS / f"rf_v1_{date.today().isoformat()}.joblib"
    save_model(pipe, out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()