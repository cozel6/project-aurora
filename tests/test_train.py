# tests/test_train.py
# The pipeline is pure -> fit/save/load/predict on synthetic separable data (no real dataset, no scapy).
import numpy as np

from common.schema import FEATURE_NAMES, FEATURE_SCHEMA_VERSION
from ml.train import train, save_model, load_model


def _data():
    rng = np.random.default_rng(0)
    n = len(FEATURE_NAMES)
    a = rng.normal(0.0, 0.1, size=(40, n))       # class 0
    b = rng.normal(5.0, 0.1, size=(40, n))       # class 1 (well separated)
    X = np.vstack([a, b])
    y = np.array([0] * 40 + [1] * 40)
    return X, y


def test_fit_save_load_predict(tmp_path):
    X, y = _data()
    pipe = train(X, y)
    path = tmp_path / "m.joblib"
    save_model(pipe, path)
    bundle = load_model(path)                     # also asserts schema version matches
    assert bundle["feature_schema_version"] == FEATURE_SCHEMA_VERSION
    assert bundle["feature_names"] == FEATURE_NAMES
    assert (bundle["model"].predict(X) == y).mean() > 0.95