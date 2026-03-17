import json
import os

import joblib
import pandas as pd


def load_model(model_path, meta_path):
    if not os.path.exists(model_path) or not os.path.exists(meta_path):
        return None, None
    model = joblib.load(model_path)
    with open(meta_path, "r", encoding="utf-8") as handle:
        meta = json.load(handle)
    return model, meta


def _coerce_float(value):
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def build_feature_vector(payload, features):
    values = []
    errors = []
    for feature in features:
        raw_value = payload.get(feature)
        coerced = _coerce_float(raw_value)
        if coerced is None:
            errors.append(feature)
        values.append(coerced)
    return values, errors


def _map_label(label, meta):
    mapping = meta.get("label_mapping", {}) if meta else {}
    if mapping:
        return mapping.get(str(label), str(label))
    return str(label)


def predict_single(model, meta, payload):
    features = meta.get("features", [])
    vector, errors = build_feature_vector(payload, features)
    if errors:
        return None, None, errors

    frame = pd.DataFrame([vector], columns=features)
    prediction = model.predict(frame)[0]
    probability = None
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(frame)[0]
        probability = float(max(proba))
    return _map_label(prediction, meta), probability, []


def predict_batch(model, meta, frame):
    features = meta.get("features", [])
    missing = [feature for feature in features if feature not in frame.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")

    data = frame[features].copy()
    predictions = model.predict(data)
    probabilities = None
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(data).max(axis=1)

    labels = [_map_label(label, meta) for label in predictions]
    return labels, probabilities
