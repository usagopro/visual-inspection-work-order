
import json
from pathlib import Path
from collections import defaultdict


GROUND_TRUTH_FILE = Path("dataset/metadata/ground_truth.json")
V1_RESULTS_FILE = Path("reports/vision_full_results.json")
V2_RESULTS_FILE = Path("reports/vision_full_v2_results.json")
OUTPUT_FILE = Path("reports/vision_full_v1_v2_comparison.json")


def calculate_metrics(records):
    tp = fp = tn = fn = 0

    for record in records:
        actual = record["actual"]
        predicted = record["predicted"]

        if actual == "anomalous" and predicted == "anomalous":
            tp += 1
        elif actual == "normal" and predicted == "anomalous":
            fp += 1
        elif actual == "normal" and predicted == "normal":
            tn += 1
        elif actual == "anomalous" and predicted == "normal":
            fn += 1

    total = tp + fp + tn + fn

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    specificity = tn / (tn + fp) if tn + fp else 0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )
    accuracy = (tp + tn) / total if total else 0

    return {
        "total": total,
        "true_positive": tp,
        "false_positive": fp,
        "true_negative": tn,
        "false_negative": fn,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "specificity": round(specificity, 4),
        "f1_score": round(f1, 4),
    }


def load_successful_results(filepath):
    with filepath.open(encoding="utf-8") as file:
        results = json.load(file)

    successful = {}

    for result in results:
        if not result.get("success"):
            continue

        sample_id = Path(result["image"]).stem
        successful[sample_id] = result

    return successful


def evaluate(results, sample_ids, ground_truth, rule):
    records = []

    for sample_id in sorted(sample_ids):
        result = results[sample_id]
        analysis = result["analysis"]

        if sample_id not in ground_truth:
            print("WARNING: Missing ground truth:", sample_id)
            continue

        actual = (
            "normal"
            if ground_truth[sample_id]["defect_label"] == "good"
            else "anomalous"
        )

        physical = analysis.get("physical_abnormalities") or []
        configuration = analysis.get("configuration_concerns") or []

        if rule == "physical_only":
            predicted_anomalous = bool(physical)
        elif rule == "physical_or_configuration":
            predicted_anomalous = bool(physical or configuration)
        else:
            raise ValueError(f"Unknown evaluation rule: {rule}")

        records.append({
            "sample_id": sample_id,
            "category": ground_truth[sample_id]["category"],
            "actual": actual,
            "predicted": (
                "anomalous" if predicted_anomalous else "normal"
            ),
        })

    overall = calculate_metrics(records)

    category_records = defaultdict(list)

    for record in records:
        category_records[record["category"]].append(record)

    category_metrics = {
        category: calculate_metrics(category_records[category])
        for category in sorted(category_records)
    }

    return {
        "evaluated_count": len(records),
        "overall_metrics": overall,
        "category_metrics": category_metrics,
    }


def main():
    with GROUND_TRUTH_FILE.open(encoding="utf-8") as file:
        ground_truth = json.load(file)

    v1_results = load_successful_results(V1_RESULTS_FILE)
    v2_results = load_successful_results(V2_RESULTS_FILE)

    # Use only images successfully evaluated by BOTH versions.
    common_ids = set(v1_results) & set(v2_results)

    print("V1 successful:", len(v1_results))
    print("V2 successful:", len(v2_results))
    print("Common successful images:", len(common_ids))

    if not common_ids:
        raise ValueError("No common successful images found.")

    comparison = {}

    for rule in ("physical_only", "physical_or_configuration"):
        comparison[rule] = {
            "V1": evaluate(
                v1_results, common_ids, ground_truth, rule
            ),
            "V2": evaluate(
                v2_results, common_ids, ground_truth, rule
            ),
        }

    output = {
        "experiment": "Full V1 versus V2 paired evaluation",
        "comparison_method": (
            "Both versions evaluated on exactly the same successfully "
            "processed image IDs."
        ),
        "common_image_count": len(common_ids),
        "evaluation_rules": {
            "physical_only": (
                "Anomalous if physical_abnormalities is non-empty."
            ),
            "physical_or_configuration": (
                "Anomalous if either physical_abnormalities or "
                "configuration_concerns is non-empty."
            ),
        },
        "comparison": comparison,
        "common_sample_ids": sorted(common_ids),
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    for rule, versions in comparison.items():
        print(f"\n========== {rule.upper()} ==========")

        for version, metrics in versions.items():
            print(f"\n{version}")
            for key, value in metrics["overall_metrics"].items():
                print(f"  {key}: {value}")

    print("\nSaved comparison:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
