
import json
from pathlib import Path
from collections import defaultdict


GROUND_TRUTH_FILE = Path("dataset/metadata/ground_truth.json")
RESULTS_FILE = Path("reports/vision_full_v2_results.json")
OUTPUT_FILE = Path("reports/vision_full_v2_metrics.json")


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


def main():
    with GROUND_TRUTH_FILE.open(encoding="utf-8") as file:
        ground_truth = json.load(file)

    with RESULTS_FILE.open(encoding="utf-8") as file:
        results = json.load(file)

    evaluated = []
    failed = []

    for result in results:
        if not result.get("success"):
            failed.append(result.get("image"))
            continue

        sample_id = Path(result["image"]).stem

        if sample_id not in ground_truth:
            print("WARNING: No ground truth for", sample_id)
            continue

        actual = (
            "normal"
            if ground_truth[sample_id]["defect_label"] == "good"
            else "anomalous"
        )

        analysis = result["analysis"]

        predicted = (
            "anomalous"
            if analysis.get("physical_abnormalities")
            else "normal"
        )

        evaluated.append({
            "sample_id": sample_id,
            "category": ground_truth[sample_id]["category"],
            "actual": actual,
            "predicted": predicted,
            "correct": actual == predicted,
            "abnormality_count": len(
                analysis.get("physical_abnormalities", [])
            ),
            "configuration_concern_count": len(
                analysis.get("configuration_concerns", [])
            ),
        })

    overall = calculate_metrics(evaluated)

    category_records = defaultdict(list)

    for record in evaluated:
        category_records[record["category"]].append(record)

    category_metrics = {
        category: calculate_metrics(records)
        for category, records in category_records.items()
    }

    output = {
        "evaluation_rule": (
            "Non-empty physical_abnormalities means anomalous; "
            "otherwise normal."
        ),
        "results_file": str(RESULTS_FILE),
        "evaluated_count": len(evaluated),
        "failed_count": len(failed),
        "overall_metrics": overall,
        "category_metrics": category_metrics,
        "individual_predictions": evaluated,
        "failed_images": failed,
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    print("\n========== VISION EVALUATION ==========")
    print("Evaluated:", len(evaluated))
    print("Failed:", len(failed))

    print("\nOVERALL METRICS")
    for key, value in overall.items():
        print(f"{key}: {value}")

    print("\nCATEGORY METRICS")
    for category, metrics in category_metrics.items():
        print(f"\n{category}")
        for key, value in metrics.items():
            print(f"  {key}: {value}")

    print("\nSaved detailed report:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
