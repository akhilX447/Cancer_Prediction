import argparse
import json
import os
from datetime import datetime

import joblib
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import SVC
import sklearn


TARGET_CANDIDATES = ["target", "label", "diagnosis", "class", "outcome", "cancer"]


def build_candidates(random_state):
    return [
        {
            "name": "logistic",
            "pipeline": Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                    (
                        "classifier",
                        LogisticRegression(max_iter=4000, class_weight="balanced"),
                    ),
                ]
            ),
            "params": {
                "classifier__C": [0.1, 0.3, 1.0, 3.0, 10.0],
            },
        },
        {
            "name": "svm",
            "pipeline": Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                    (
                        "classifier",
                        SVC(
                            kernel="rbf",
                            probability=True,
                            class_weight="balanced",
                            random_state=random_state,
                        ),
                    ),
                ]
            ),
            "params": {
                "classifier__C": [0.3, 1.0, 3.0, 10.0, 30.0],
                "classifier__gamma": ["scale", "auto", 0.01, 0.03, 0.1],
                "classifier__class_weight": [None, "balanced"],
            },
        },
        {
            "name": "random_forest",
            "pipeline": Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    (
                        "classifier",
                        RandomForestClassifier(
                            n_estimators=600,
                            class_weight="balanced",
                            random_state=random_state,
                        ),
                    ),
                ]
            ),
            "params": {
                "classifier__max_depth": [None, 6, 10, 16],
                "classifier__min_samples_split": [2, 5, 10],
                "classifier__min_samples_leaf": [1, 2, 4],
                "classifier__max_features": ["sqrt", "log2"],
            },
        },
        {
            "name": "extra_trees",
            "pipeline": Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    (
                        "classifier",
                        ExtraTreesClassifier(
                            n_estimators=600,
                            random_state=random_state,
                        ),
                    ),
                ]
            ),
            "params": {
                "classifier__max_depth": [None, 6, 10, 16],
                "classifier__min_samples_split": [2, 5, 10],
                "classifier__min_samples_leaf": [1, 2, 4],
                "classifier__max_features": ["sqrt", "log2"],
            },
        },
        {
            "name": "gradient_boost",
            "pipeline": Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    (
                        "classifier",
                        GradientBoostingClassifier(random_state=random_state),
                    ),
                ]
            ),
            "params": {
                "classifier__n_estimators": [200, 400],
                "classifier__learning_rate": [0.03, 0.05, 0.1],
                "classifier__max_depth": [2, 3],
                "classifier__subsample": [0.8, 1.0],
            },
        },
    ]


def select_best_model(X_train, y_train, candidates, scoring, random_state):
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=random_state)
    best_model = None
    best_name = None
    best_params = None
    best_score = float("-inf")

    for candidate in candidates:
        search = GridSearchCV(
            candidate["pipeline"],
            candidate["params"],
            scoring=scoring,
            cv=cv,
            n_jobs=-1,
        )
        search.fit(X_train, y_train)
        if search.best_score_ > best_score:
            best_score = search.best_score_
            best_model = search.best_estimator_
            best_name = candidate["name"]
            best_params = search.best_params_

    return best_model, best_name, best_params, best_score


def choose_target_column(df, target):
    if target:
        return target
    candidates = [col for col in df.columns if col.lower() in TARGET_CANDIDATES]
    if len(candidates) == 1:
        return candidates[0]
    raise ValueError("Target column not specified. Use --target to set it explicitly.")


def train_model(
    dataset_path,
    target_column,
    model_path,
    meta_path,
    test_size,
    random_state,
    model_choice,
):
    df = pd.read_csv(dataset_path)
    target_column = choose_target_column(df, target_column)

    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found in dataset.")

    df = df.dropna(subset=[target_column])
    y_raw = df[target_column]

    label_encoder = None
    if y_raw.dtype.kind not in "biufc":
        label_encoder = LabelEncoder()
        y = label_encoder.fit_transform(y_raw.astype(str))
    else:
        y = y_raw.values

    X = df.drop(columns=[target_column])
    X = X.select_dtypes(include=["number"]).dropna(axis=1, how="all")

    if X.empty:
        raise ValueError("No numeric feature columns found after removing target column.")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if len(set(y)) > 1 else None,
    )

    scoring = "roc_auc" if len(set(y)) == 2 else "accuracy"
    candidates = build_candidates(random_state)

    if model_choice != "auto":
        candidates = [c for c in candidates if c["name"] == model_choice]
        if not candidates:
            raise ValueError(f"Unknown model choice: {model_choice}")

    pipeline, model_name, best_params, cv_score = select_best_model(
        X_train, y_train, candidates, scoring, random_state
    )

    predictions = pipeline.predict(X_test)

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
    }

    if len(set(y_test)) == 2:
        try:
            probabilities = pipeline.predict_proba(X_test)[:, 1]
            metrics["roc_auc"] = float(roc_auc_score(y_test, probabilities))
        except Exception:
            pass

    label_mapping = {}
    if label_encoder is not None:
        label_mapping = {
            str(index): label
            for index, label in enumerate(label_encoder.classes_.tolist())
        }

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(pipeline, model_path)

    meta = {
        "features": X.columns.tolist(),
        "target": target_column,
        "trained_at": datetime.utcnow().isoformat() + "Z",
        "metrics": metrics,
        "model_name": model_name,
        "best_params": best_params,
        "cv_score": cv_score,
        "label_mapping": label_mapping,
        "sklearn_version": sklearn.__version__,
    }

    with open(meta_path, "w", encoding="utf-8") as handle:
        json.dump(meta, handle, indent=2)

    return metrics, target_column, model_name, cv_score


def main():
    parser = argparse.ArgumentParser(description="Train a cancer prediction model.")
    parser.add_argument("--dataset", required=True, help="Path to CSV dataset")
    parser.add_argument("--target", help="Target column name")
    parser.add_argument("--model-path", default=os.path.join("instance", "model.joblib"))
    parser.add_argument("--meta-path", default=os.path.join("instance", "model_meta.json"))
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument(
        "--model",
        default="auto",
        choices=[
            "auto",
            "logistic",
            "svm",
            "random_forest",
            "extra_trees",
            "gradient_boost",
        ],
        help="Model family to train (auto runs a small model search).",
    )

    args = parser.parse_args()
    metrics, target, model_name, cv_score = train_model(
        args.dataset,
        args.target,
        args.model_path,
        args.meta_path,
        args.test_size,
        args.random_state,
        args.model,
    )

    print("Training complete")
    print(f"Target: {target}")
    print(f"Model: {model_name} (cv {cv_score:.4f})")
    for key, value in metrics.items():
        print(f"{key}: {value:.4f}")


if __name__ == "__main__":
    main()
