import json
import math
from pathlib import Path

import joblib


ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "champion_model.joblib"
METADATA_PATH = ROOT / "models" / "model_metadata.json"
OUTPUT_PATH = ROOT / "docs" / "browser_model.json"
FRIENDLY = {
    "tenant_id": "Tenant",
    "quota_warning": "Quota warning",
    "concurrent_jobs": "Active jobs for this tenant",
    "queue_depth": "System queue depth",
    "dest_latency_ms": "Destination latency",
    "size_mb": "File size",
    "file_type": "File type",
    "hour_of_day": "Start hour",
    "day_of_week": "Day of week",
    "protocol": "Transfer protocol",
    "source": "Submission source",
    "region": "Destination region",
    "chunk_size_mb": "Transfer chunk size",
    "queue_per_concurrency": "Queue depth per active job",
}
DERIVED_GROUPS = {
    "hour_sin": "hour_of_day",
    "hour_cos": "hour_of_day",
    "dow_sin": "day_of_week",
    "dow_cos": "day_of_week",
    "log_size_mb": "size_mb",
    "latency_log": "dest_latency_ms",
}


def feature_group(feature_name, columns):
    raw_name = feature_name.replace("cat__", "").replace("num__", "")
    raw_name = DERIVED_GROUPS.get(raw_name, raw_name)
    return next(
        (column for column in sorted(columns, key=len, reverse=True)
         if raw_name == column or raw_name.startswith(column + "_")),
        raw_name,
    )


def export_model():
    model = joblib.load(MODEL_PATH)
    metadata = json.loads(METADATA_PATH.read_text())
    calibrated = model.calibrated_classifiers_[0]
    pipeline = calibrated.estimator
    preprocessor = pipeline.named_steps["prep"]
    classifier = pipeline.named_steps["model"]
    booster = classifier.get_booster()
    category_transformer = preprocessor.named_transformers_["cat"]
    numeric_transformer = preprocessor.named_transformers_["num"]
    category_columns = list(preprocessor.transformers_[0][2])
    numeric_columns = list(preprocessor.transformers_[1][2])
    category_values = category_transformer.named_steps["onehot"].categories_
    scaler = numeric_transformer.named_steps["scale"]
    feature_names = list(preprocessor.get_feature_names_out())
    importances = classifier.feature_importances_
    grouped_importance = {}
    for feature_name, importance in zip(feature_names, importances):
        group = feature_group(feature_name, metadata["predictors"])
        grouped_importance[group] = grouped_importance.get(group, 0.0) + float(importance)
    importance_total = sum(grouped_importance.values())
    factors = sorted(
        (
            {
                "name": FRIENDLY.get(name, name.replace("_", " ")),
                "importance": importance / importance_total if importance_total else 0.0,
            }
            for name, importance in grouped_importance.items()
        ),
        key=lambda item: item["importance"],
        reverse=True,
    )[:3]
    config = json.loads(booster.save_config())
    base_score = float(config["learner"]["learner_model_param"]["base_score"].strip("[]"))
    calibration = calibrated.calibrators[0]
    output = {
        "model_version": metadata["model_version"],
        "category_columns": category_columns,
        "categories": [values.tolist() for values in category_values],
        "numeric_columns": numeric_columns,
        "numeric_means": scaler.mean_.tolist(),
        "numeric_scales": scaler.scale_.tolist(),
        "feature_names": feature_names,
        "trees": [json.loads(tree) for tree in booster.get_dump(dump_format="json")],
        "base_margin": math.log(base_score / (1.0 - base_score)),
        "calibration": {"a": float(calibration.a_), "b": float(calibration.b_)},
        "decision_threshold": 2.0 / 22.0,
        "ranges": metadata["ranges"],
        "supported_categories": metadata["categories"],
        "global_factors": factors,
    }
    OUTPUT_PATH.write_text(json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n")
    print(f"Exported {len(output['trees'])} trees to {OUTPUT_PATH} ({OUTPUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    export_model()
