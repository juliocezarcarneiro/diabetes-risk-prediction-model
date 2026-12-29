"""Train the model behind the app and score it on people it has never seen.

    python train.py

One survey file, repeated rows removed, and the split made before anything else. It writes
app/model.json (what the app reads) and results.json (every score quoted in the README).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Resources" / "diabetes_binary_health_indicators_BRFSS2015.csv"
ASKED = ["BMI", "Age", "HighBP", "GenHlth", "HighChol"]   # the five questions in the app
FIND = 0.75                                               # find three in four people with diabetes


def split():
    """60% to train, 20% to choose the cut point, 20% kept aside for the final score."""
    people = pd.read_csv(DATA).drop_duplicates()
    X, y = people.drop(columns="Diabetes_binary"), people["Diabetes_binary"].astype(int)
    rest, test, y_rest, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    train, choose, y_train, y_choose = train_test_split(rest, y_rest, test_size=0.25, random_state=42, stratify=y_rest)
    return (train, y_train), (choose, y_choose), (test, y_test)


def models():
    return {
        "Logistic regression": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "Random forest": lambda: RandomForestClassifier(n_estimators=200, min_samples_leaf=20, n_jobs=-1, random_state=42),
        "XGBoost": lambda: XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, random_state=42),
    }


def score(model, columns, parts):
    (train, y_train), (choose, y_choose), (test, y_test) = parts
    model.fit(train[columns], y_train)
    chance = model.predict_proba(choose[columns])[:, 1]
    cut = float(np.quantile(chance[y_choose == 1], 1 - FIND))   # chosen without looking at the test people
    chance = model.predict_proba(test[columns])[:, 1]
    flagged = chance >= cut
    return {
        "auc": round(roc_auc_score(y_test, chance), 3),
        "cut": round(cut, 4),
        "recall": round(recall_score(y_test, flagged), 3),
        "precision": round(precision_score(y_test, flagged), 3),
        "flagged": round(float(flagged.mean()), 3),
        "accuracy": round(accuracy_score(y_test, flagged), 3),
        "recall_at_half": round(recall_score(y_test, chance >= 0.5), 3),
        "accuracy_at_half": round(accuracy_score(y_test, chance >= 0.5), 3),
    }


def main():
    parts = split()
    train, _, test = parts
    everything = list(train[0].columns)
    results = {
        "people": {"train": len(train[0]), "choose": len(parts[1][0]), "test": len(test[0]), "with_diabetes": round(float(test[1].mean()), 3)},
        "all_answers": {name: score(make(), everything, parts) for name, make in models().items()},
    }
    # the forest of the first version, same settings, on one survey file instead of the merged one
    first = score(RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42), everything, parts)
    results["first_version_on_new_people"] = {k: first[k] for k in ("auc", "accuracy_at_half", "recall_at_half")}
    app = models()["Logistic regression"]()
    results["app"] = score(app, ASKED, parts)
    (ROOT / "results.json").write_text(json.dumps(results, indent=2) + "\n")

    scaler, line = app[0], app[1]
    model = {
        "questions": ASKED,
        "mean": [round(float(v), 6) for v in scaler.mean_],
        "scale": [round(float(v), 6) for v in scaler.scale_],
        "weight": [round(float(v), 6) for v in line.coef_[0]],
        "intercept": round(float(line.intercept_[0]), 6),
        "cut": results["app"]["cut"],
        "average": round(float(train[1].mean()), 4),
    }
    (ROOT / "app" / "model.json").write_text(json.dumps(model, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
