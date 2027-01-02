
import json
from pathlib import Path

V1_FILE = Path("reports/vision_full_results.json")
V2_FILE = Path("reports/vision_targeted_v2_results.json")
GROUND_TRUTH_FILE = Path("dataset/metadata/ground_truth.json")
OUTPUT_FILE = Path("reports/vision_v1_v2_comparison.json")


def load_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def sample_id(record):
    return Path(record["image"]).stem


def get_prediction(record, include_configuration):
    analysis = record.get("analysis") or {}

    physical = analysis.get("physical_abnormalities") or []
    configuration = analysis.get("configuration_concerns") or []

    if include_configuration:
        return bool(physical or configuration)

    return bool(physical)


def calculate_metrics(records, ground_truth, include_configuration):
    tp = fp = tn = fn = 0
    details = []

    for record in records:
        sid = sample_id(record)

        if sid not in ground_truth:
            raise ValueError(f"Missing ground truth for {sid}")

        if not record.get("success"):
            raise ValueError(f"Unsuccessful inference for {sid}")

        actual = ground_truth[sid]["defect_label"] != "good"
        predicted = get_prediction(record, include_configuration)

        if actual and predicted:
            tp += 1
            outcome = "TP"
        elif not actual and predicted:
            fp += 1
            outcome = "FP"
        elif not actual and not predicted:
            tn += 1
            outcome = "TN"
        else:
            fn += 1
            outcome = "FN"

        details.append({
            "sample_id": sid,
            "category": ground_truth[sid]["category"],
            "actual_anomaly": actual,
            "predicted_anomaly": predicted,
            "outcome": outcome,
        })

    total = tp + fp + tn + fn

    def percentage(numerator, denominator):
        return round(numerator / denominator * 100, 2) if denominator else 0

    return {
        "total": total,
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "accuracy": percentage(tp + tn, total),
        "precision": percentage(tp, tp + fp),
        "recall": percentage(tp, tp + fn),
        "specificity": percentage(tn, tn + fp),
        "f1_score": percentage(
            2 * tp, 2 * tp + fp + fn
        ),
        "individual_predictions": details,
    }


def main():
    v1_results = load_json(V1_FILE)
    v2_results = load_json(V2_FILE)
    ground_truth = load_json(GROUND_TRUTH_FILE)

    # Select exactly the 25 samples evaluated in V2.
    v2_ids = {sample_id(r) for r in v2_results}

    v1_subset = [
        r for r in v1_results
        if sample_id(r) in v2_ids
    ]

    if len(v1_subset) != len(v2_ids):
        raise ValueError(
            f"V1 contains {len(v1_subset)} matching samples, "
            f"but V2 contains {len(v2_ids)} unique samples."
        )

    if len(v2_results) != len(v2_ids):
        raise ValueError("V2 contains duplicate sample IDs.")

    print(f"V1 matching samples: {len(v1_subset)}")
    print(f"V2 samples: {len(v2_results)}")

    comparison = {}

    for mode, include_configuration in [
        ("physical_only", False),
        ("physical_or_configuration", True),
    ]:
        v1_metrics = calculate_metrics(
            v1_subset, ground_truth, include_configuration
        )
        v2_metrics = calculate_metrics(
            v2_results, ground_truth, include_configuration
        )

        comparison[mode] = {
            "V1": v1_metrics,
            "V2": v2_metrics,
        }

        print(f"\n===== {mode.upper()} =====")

        for version, metrics in [
            ("V1", v1_metrics),
            ("V2", v2_metrics),
        ]:
            print(f"\n{version}")
            for key in [
                "TP", "FP", "TN", "FN",
                "accuracy", "precision", "recall",
                "specificity", "f1_score",
            ]:
                print(f"{key}: {metrics[key]}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(comparison, indent=2),
        encoding="utf-8",
    )

    print(f"\nComparison saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
