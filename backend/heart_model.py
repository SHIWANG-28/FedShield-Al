import csv
import hashlib
from collections import Counter
from datetime import datetime, timezone
import io
import json
import math
import random
import statistics
import zipfile
from pathlib import Path
from urllib.request import urlretrieve

from health_content import DISCLAIMER


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

UCI_HEART_DISEASE_URL = (
    "https://archive.ics.uci.edu/static/public/45/heart+disease.zip"
)
ZIP_PATH = DATA_DIR / "uci_heart_disease.zip"
PROCESSED_DATA_PATH = DATA_DIR / "heart_disease_uci_processed.csv"
MODEL_PATH = MODEL_DIR / "heart_disease_model.json"
METRICS_PATH = MODEL_DIR / "heart_disease_metrics.json"

RAW_COLUMNS = [
    "age",
    "sex",
    "cp",
    "trestbps",
    "chol",
    "fbs",
    "restecg",
    "thalach",
    "exang",
    "oldpeak",
    "slope",
    "ca",
    "thal",
    "num",
]

FEATURES = RAW_COLUMNS[:-1]

FEATURE_LABELS = {
    "age": "Age",
    "sex": "Sex (0=female, 1=male)",
    "cp": "Chest pain type (1-4)",
    "trestbps": "Resting blood pressure (mm Hg)",
    "chol": "Serum cholesterol (mg/dL)",
    "fbs": "Fasting blood sugar > 120 mg/dL (0/1)",
    "restecg": "Resting ECG result (0-2)",
    "thalach": "Maximum heart rate achieved",
    "exang": "Exercise-induced angina (0/1)",
    "oldpeak": "ST depression induced by exercise",
    "slope": "Slope of peak exercise ST segment (1-3)",
    "ca": "Major vessels colored by fluoroscopy (0-3)",
    "thal": "Thalassemia result (3, 6, or 7)",
}

REQUIRED_INPUTS = FEATURES
CATEGORY_VALUES = {"sex": {0, 1}, "cp": {1, 2, 3, 4}, "fbs": {0, 1}, "restecg": {0, 1, 2}, "exang": {0, 1}, "slope": {1, 2, 3}, "ca": {0, 1, 2, 3}, "thal": {3, 6, 7}}
NUMERIC_RANGES = {"age": (1, 120), "trestbps": (50, 300), "chol": (50, 700), "thalach": (30, 250), "oldpeak": (-5, 10)}


def download_dataset(force=False):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if force or not ZIP_PATH.exists():
        urlretrieve(UCI_HEART_DISEASE_URL, ZIP_PATH)

    return ZIP_PATH


def _to_float(value):
    if value in (None, "", "?"):
        return None

    try:
        return float(value)
    except ValueError:
        return None


def build_processed_dataset(force_download=False):
    zip_path = download_dataset(force=force_download)
    rows = []

    with zipfile.ZipFile(zip_path) as archive:
        processed_members = [
            member
            for member in archive.namelist()
            if Path(member).name in {"processed.cleveland.data", "processed.hungarian.data", "processed.switzerland.data", "processed.va.data"}
        ]

        if not processed_members:
            raise RuntimeError("No processed UCI Heart Disease files were found.")

        for member in processed_members:
            with archive.open(member) as file:
                text_file = io.TextIOWrapper(file, encoding="utf-8", errors="ignore")
                for record in csv.reader(text_file):
                    if len(record) < len(RAW_COLUMNS):
                        continue

                    row = {
                        column: _to_float(record[index])
                        for index, column in enumerate(RAW_COLUMNS)
                    }
                    if row["num"] is None:
                        continue

                    row["source_file"] = Path(member).name
                    row["target"] = 1 if row["num"] > 0 else 0
                    rows.append(row)

    _write_processed_csv(rows)
    return rows


def _write_processed_csv(rows):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    columns = RAW_COLUMNS + ["source_file", "target"]

    with PROCESSED_DATA_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def _read_processed_csv():
    rows = []

    with PROCESSED_DATA_PATH.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            parsed = {column: _to_float(row.get(column)) for column in RAW_COLUMNS}
            parsed["source_file"] = row.get("source_file", "")
            parsed["target"] = int(float(row["target"]))
            rows.append(parsed)

    return rows


def _stratified_split(rows, test_size=0.2, seed=42):
    rng = random.Random(seed)
    positive = [row for row in rows if row["target"] == 1]
    negative = [row for row in rows if row["target"] == 0]
    rng.shuffle(positive)
    rng.shuffle(negative)

    def split_group(group):
        test_count = max(1, round(len(group) * test_size))
        return group[test_count:], group[:test_count]

    pos_train, pos_test = split_group(positive)
    neg_train, neg_test = split_group(negative)
    train_rows = pos_train + neg_train
    test_rows = pos_test + neg_test
    rng.shuffle(train_rows)
    rng.shuffle(test_rows)
    return train_rows, test_rows


def _median(values):
    clean_values = [value for value in values if value is not None]
    if not clean_values:
        return 0.0

    return float(statistics.median(clean_values))


def _prepare_transform(rows):
    medians = {
        feature: _median(row[feature] for row in rows)
        for feature in FEATURES
    }
    filled_rows = [
        [row[feature] if row[feature] is not None else medians[feature] for feature in FEATURES]
        for row in rows
    ]
    means = []
    stds = []

    for index in range(len(FEATURES)):
        values = [row[index] for row in filled_rows]
        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / len(values)
        std = math.sqrt(variance) or 1.0
        means.append(mean)
        stds.append(std)

    return medians, means, stds


def _transform_row(row, medians, means, stds):
    values = []

    for index, feature in enumerate(FEATURES):
        value = row.get(feature)
        if value is None or (isinstance(value, float) and math.isnan(value)):
            value = medians[feature]
        values.append((float(value) - means[index]) / stds[index])

    return values


def _sigmoid(value):
    if value >= 0:
        z = math.exp(-value)
        return 1 / (1 + z)

    z = math.exp(value)
    return z / (1 + z)


def _fit_logistic_regression(train_rows, medians, means, stds):
    weights = [0.0 for _ in FEATURES]
    bias = 0.0
    positives = sum(row["target"] for row in train_rows)
    negatives = len(train_rows) - positives
    positive_weight = len(train_rows) / (2 * positives) if positives else 1.0
    negative_weight = len(train_rows) / (2 * negatives) if negatives else 1.0
    learning_rate = 0.04
    l2 = 0.001

    transformed = [
        (_transform_row(row, medians, means, stds), row["target"])
        for row in train_rows
    ]

    for _ in range(3500):
        gradient_weights = [0.0 for _ in FEATURES]
        gradient_bias = 0.0

        for values, target in transformed:
            linear = bias + sum(weight * value for weight, value in zip(weights, values))
            prediction = _sigmoid(linear)
            class_weight = positive_weight if target == 1 else negative_weight
            error = (prediction - target) * class_weight

            for index, value in enumerate(values):
                gradient_weights[index] += error * value
            gradient_bias += error

        row_count = len(transformed)
        for index in range(len(weights)):
            gradient = (gradient_weights[index] / row_count) + (l2 * weights[index])
            weights[index] -= learning_rate * gradient

        bias -= learning_rate * (gradient_bias / row_count)

    return weights, bias


def _predict_probability(row, model):
    values = _transform_row(row, model["medians"], model["means"], model["stds"])
    linear = model["bias"] + sum(
        weight * value for weight, value in zip(model["weights"], values)
    )
    return _sigmoid(linear)


def _confusion_matrix(targets, predictions):
    tn = fp = fn = tp = 0

    for target, prediction in zip(targets, predictions):
        if target == 1 and prediction == 1:
            tp += 1
        elif target == 0 and prediction == 0:
            tn += 1
        elif target == 0 and prediction == 1:
            fp += 1
        else:
            fn += 1

    return [[tn, fp], [fn, tp]]


def _roc_auc(targets, probabilities):
    pairs = sorted(zip(probabilities, targets), key=lambda item: item[0])
    positive_count = sum(targets)
    negative_count = len(targets) - positive_count

    if positive_count == 0 or negative_count == 0:
        return 0.0

    rank_sum = 0.0
    index = 0

    while index < len(pairs):
        end = index
        while end < len(pairs) and pairs[end][0] == pairs[index][0]:
            end += 1

        average_rank = (index + 1 + end) / 2
        positives_in_group = sum(target for _, target in pairs[index:end])
        rank_sum += positives_in_group * average_rank
        index = end

    auc = (rank_sum - positive_count * (positive_count + 1) / 2) / (
        positive_count * negative_count
    )
    return auc


def _metrics(rows, model):
    targets = [row["target"] for row in rows]
    probabilities = [_predict_probability(row, model) for row in rows]
    predictions = [1 if probability >= 0.5 else 0 for probability in probabilities]
    matrix = _confusion_matrix(targets, predictions)
    tn, fp = matrix[0]
    fn, tp = matrix[1]
    accuracy = (tp + tn) / len(rows)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "roc_auc": _roc_auc(targets, probabilities),
        "confusion_matrix": matrix,
    }


def train_and_save(force_download=False):
    rows = build_processed_dataset(force_download=force_download)
    train_rows, test_rows = _stratified_split(rows)
    medians, means, stds = _prepare_transform(train_rows)
    weights, bias = _fit_logistic_regression(train_rows, medians, means, stds)
    model = {
        "features": FEATURES,
        "medians": medians,
        "means": means,
        "stds": stds,
        "weights": weights,
        "bias": bias,
    }
    train_scores = _metrics(train_rows, model)
    test_scores = _metrics(test_rows, model)
    positives = sum(row["target"] for row in rows)
    negatives = len(rows) - positives

    metrics = {
        "model_name": "Pure Python Logistic Regression",
        "dataset_name": "UCI Heart Disease",
        "dataset_url": UCI_HEART_DISEASE_URL,
        "dataset_size": len(rows),
        "dataset_sha256": hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest(),
        "source_counts": dict(sorted(Counter(row["source_file"] for row in rows).items())),
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "split": "Stratified 80/20 holdout, random seed 42",
        "positive_cases": positives,
        "negative_cases": negatives,
        "train_size": len(train_rows),
        "test_size": len(test_rows),
        "accuracy": round(test_scores["accuracy"] * 100, 2),
        "precision": round(test_scores["precision"] * 100, 2),
        "recall": round(test_scores["recall"] * 100, 2),
        "f1": round(test_scores["f1"] * 100, 2),
        "roc_auc": round(test_scores["roc_auc"] * 100, 2),
        "train_accuracy": round(train_scores["accuracy"] * 100, 2),
        "test_accuracy": round(test_scores["accuracy"] * 100, 2),
        "overfitting_gap": round(
            (train_scores["accuracy"] - test_scores["accuracy"]) * 100,
            2,
        ),
        "confusion_matrix": test_scores["confusion_matrix"],
        "features": FEATURES,
        "feature_labels": FEATURE_LABELS,
        "target_definition": "0=no heart disease, 1=presence of heart disease",
        "disclaimer": DISCLAIMER,
    }

    model["metrics"] = metrics
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_PATH.write_text(json.dumps(model, indent=2), encoding="utf-8")
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def load_metrics():
    if not METRICS_PATH.exists():
        return None

    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


def load_or_train_model():
    if not MODEL_PATH.exists():
        train_and_save()

    model = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
    return model, model.get("metrics") or load_metrics()


def _parse_number(value):
    if value in (None, ""):
        return None

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError("All fields must contain valid numbers.")
    if not math.isfinite(number):
        raise ValueError("All fields must contain finite numbers.")
    return number


def validate_payload(payload):
    values = {}
    missing_required = []

    for feature in FEATURES:
        value = _parse_number(payload.get(feature))
        values[feature] = value

        if feature in REQUIRED_INPUTS and value is None:
            missing_required.append(FEATURE_LABELS[feature])

    if missing_required:
        raise ValueError("Missing required inputs: " + ", ".join(missing_required))

    for feature, allowed in CATEGORY_VALUES.items():
        if values[feature] not in allowed:
            raise ValueError(f"Invalid value for {FEATURE_LABELS[feature]}.")
    for feature, (minimum, maximum) in NUMERIC_RANGES.items():
        if not minimum <= values[feature] <= maximum:
            raise ValueError(f"{FEATURE_LABELS[feature]} must be between {minimum} and {maximum}.")
    return values


def explain_inputs(values):
    explanations = []

    if values["trestbps"] is not None and values["trestbps"] >= 140:
        explanations.append("Resting blood pressure is in a high range.")
    if values["chol"] is not None and values["chol"] >= 240:
        explanations.append("Cholesterol is in a high range.")
    if values["age"] is not None and values["age"] >= 60:
        explanations.append("Age is a non-modifiable heart disease risk factor.")
    if values["fbs"] == 1:
        explanations.append("Fasting blood sugar above 120 mg/dL can increase risk.")
    if values["exang"] == 1:
        explanations.append("Exercise-induced angina was reported.")
    if values["oldpeak"] is not None and values["oldpeak"] >= 2:
        explanations.append("Exercise ST depression is elevated.")

    if not explanations:
        explanations.append("No major simple threshold flags were found in the entered values.")

    return explanations



def predict_heart_disease(payload):
    values = validate_payload(payload or {})
    model, metrics = load_or_train_model()
    probability = _predict_probability(values, model)

    return {
        "disease": "Heart Disease",
        "model_score": round(probability * 100, 1),
        "explanations": explain_inputs(values),
        "recommendation": "This uncalibrated research model score is not a clinical risk or diagnosis. Discuss any concerns or symptoms with a qualified clinician.",
        "model": {
            "name": metrics.get("model_name"),
            "dataset": metrics.get("dataset_name"),
            "dataset_url": metrics.get("dataset_url"),
            "accuracy": metrics.get("accuracy"),
            "roc_auc": metrics.get("roc_auc"),
            "dataset_size": metrics.get("dataset_size"),
        },
        "disclaimer": DISCLAIMER,
    }
