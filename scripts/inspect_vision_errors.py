
import json
from pathlib import Path

METRICS_FILE = Path("reports/vision_full_metrics.json")
RESULTS_FILE = Path("reports/vision_full_results.json")


def main():
    metrics = json.loads(METRICS_FILE.read_text(encoding="utf-8"))
    results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))

    incorrect_ids = {
        item["sample_id"]
        for item in metrics["individual_predictions"]
        if not item["correct"]
    }

    print("Incorrect predictions:", len(incorrect_ids))

    for result in results:
        sample_id = Path(result["image"]).stem

        if sample_id not in incorrect_ids:
            continue

        print("\n" + "=" * 75)
        print("SAMPLE:", sample_id)

        if not result.get("success"):
            print("API FAILURE:", result.get("error"))
            continue

        analysis = result["analysis"]

        print("\nCOMPONENT:", analysis["component_type"])

        print("\nPHYSICAL OBSERVATIONS:")
        for item in analysis["physical_observations"]:
            print("-", item)

        print("\nPHYSICAL ABNORMALITIES:")
        for item in analysis["physical_abnormalities"]:
            print("-", item)

        print("\nCONFIGURATION CONCERNS:")
        for item in analysis["configuration_concerns"]:
            print("-", item)

        print("\nUNCERTAINTY:")
        for item in analysis["uncertainty_and_limitations"]:
            print("-", item)


if __name__ == "__main__":
    main()
