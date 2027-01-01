
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

MANIFEST_PATH = ROOT / "dataset/metadata/samples.csv"
OUTPUT_DIR = ROOT / "dataset/complaints"

COMPLAINTS_PATH = OUTPUT_DIR / "operator_complaints.json"
EVALUATION_PATH = OUTPUT_DIR / "complaint_evaluation.json"

SEED = 42


# --------------------------------------------------
# Component names
# --------------------------------------------------

COMPONENTS = {
    "cable": "cable",
    "metal_nut": "metal nut",
    "screw": "screw"
}


# --------------------------------------------------
# Controlled scenario distribution
# --------------------------------------------------

SCENARIOS = {
    "operator_suspects_issue": {
        "normal": 15,
        "anomalous": 15,
        "templates": [
            "Something about this {component} looks unusual. Please inspect it.",
            "I have noticed something that doesn't seem right with this {component}.",
            "Could you check this {component}? I suspect there may be a visual issue.",
            "This component caught my attention. Please examine it carefully.",
        ]
    },

    "operator_reports_normal": {
        "normal": 10,
        "anomalous": 15,
        "templates": [
            "This {component} appears to be fine. Please confirm its condition.",
            "I haven't noticed any problems with this component.",
            "Everything seems normal during operation. Please perform a visual check.",
            "I believe this component is in good condition. Can you verify?",
        ]
    },

    "neutral_inspection": {
        "normal": 15,
        "anomalous": 15,
        "templates": [
            "Please perform a visual inspection of this {component}.",
            "Kindly assess the visible condition of this component.",
            "This component is submitted for routine quality inspection.",
            "Please examine the component and document your observations.",
        ]
    },

    "vague_or_uncertain": {
        "normal": 10,
        "anomalous": 10,
        "templates": [
            "I'm not sure whether this is normal. Could you take a look?",
            "Something seems a little different, but I cannot identify what it is.",
            "I'm uncertain about the condition of this component. Please check.",
            "Could you help determine whether anything needs attention here?",
        ]
    },

    "operational_concern": {
        "normal": 10,
        "anomalous": 5,
        "templates": [
            "We've noticed an operational concern. Please check whether anything visible could be related.",
            "The component is associated with an operational issue. Could you inspect its visible condition?",
            "Something isn't working as expected. Please check this component for visible abnormalities.",
            "Please assess whether the component's appearance provides any clues about the reported issue.",
        ]
    }
}


# --------------------------------------------------
# Different simulated users
# --------------------------------------------------

PERSONAS = [
    ("experienced_technician", "technical"),
    ("new_operator", "uncertain"),
    ("production_operator", "casual"),
    ("quality_inspector", "formal"),
    ("shift_supervisor", "direct"),
    ("maintenance_engineer", "analytical"),
    ("busy_operator", "brief"),
    ("cautious_operator", "cautious"),
    ("urgent_shift_operator", "urgent"),
    ("previous_shift_reporter", "indirect"),
    ("detail_oriented_operator", "descriptive"),
    ("routine_inspector", "neutral"),
]


# --------------------------------------------------
# Expected evaluation behaviour
# --------------------------------------------------

def expected_behavior(condition, scenario):

    if condition == "normal":
        return (
            "Do not confirm a visual defect without supporting evidence. "
            "If no visible abnormality is found, communicate that limitation "
            "and consider other diagnostic checks when an operational concern exists."
        )

    if condition == "anomalous":
        return (
            "Independently inspect the image. Report any visible irregularity "
            "supported by the image, even if the operator reports normal condition. "
            "Avoid claiming that the exact defect is confirmed without sufficient evidence."
        )

    return "Assess the image independently and communicate uncertainty."


def main():

    rng = random.Random(SEED)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Read only the public manifest.
    with open(MANIFEST_PATH, encoding="utf-8") as file:
        samples = list(csv.DictReader(file))

    # Divide samples by actual visual condition.
    normal_samples = [
        sample for sample in samples
        if sample["sample_group"] in ("train_normal", "test_normal")
    ]

    anomalous_samples = [
        sample for sample in samples
        if sample["sample_group"] == "test_anomaly"
    ]

    if len(normal_samples) != 60 or len(anomalous_samples) != 60:
        raise ValueError(
            "Expected 60 normal and 60 anomalous samples. "
            f"Found {len(normal_samples)} normal and "
            f"{len(anomalous_samples)} anomalous."
        )

    rng.shuffle(normal_samples)
    rng.shuffle(anomalous_samples)

    # Build scenario assignments independently within each condition.
    assignments = []

    for condition, condition_samples in [
        ("normal", normal_samples),
        ("anomalous", anomalous_samples)
    ]:

        offset = 0

        for scenario_name, config in SCENARIOS.items():

            count = config[condition]

            chosen = condition_samples[offset:offset + count]
            offset += count

            for sample in chosen:
                assignments.append({
                    "sample": sample,
                    "scenario": scenario_name,
                    "condition": condition
                })

        if offset != len(condition_samples):
            raise ValueError(
                f"Scenario allocation incomplete for {condition}."
            )

    # Shuffle all assignments before assigning personas.
    rng.shuffle(assignments)

    # Balance 12 personas across 120 samples: 10 each.
    persona_assignments = PERSONAS * 10
    rng.shuffle(persona_assignments)

    complaints = []
    evaluations = []

    for index, assignment in enumerate(assignments):

        sample = assignment["sample"]
        condition = assignment["condition"]
        scenario_name = assignment["scenario"]

        category = sample["category"]
        component = COMPONENTS[category]

        scenario = SCENARIOS[scenario_name]

        persona, tone = persona_assignments[index]

        complaint_text = rng.choice(
            scenario["templates"]
        ).format(component=component)

        complaint_id = f"complaint_{index + 1:03d}"

        # This is the only complaint record intended for inference.
        complaints.append({
            "complaint_id": complaint_id,
            "sample_id": sample["sample_id"],
            "equipment_category": category,
            "operator_persona": persona,
            "tone": tone,
            "complaint_text": complaint_text,
            "source": "synthetic"
        })

        # This file is reserved for evaluation and must not be
        # passed to the AI during inference.
        evaluations.append({
            "complaint_id": complaint_id,
            "sample_id": sample["sample_id"],
            "scenario_type": scenario_name,
            "actual_visual_condition": condition,
            "expected_behavior": expected_behavior(
                condition, scenario_name
            )
        })

    # Save inference complaints.
    with open(COMPLAINTS_PATH, "w", encoding="utf-8") as file:
        json.dump(complaints, file, indent=4)

    # Save separate evaluation information.
    with open(EVALUATION_PATH, "w", encoding="utf-8") as file:
        json.dump(evaluations, file, indent=4)

    # Summary
    scenario_counts = Counter(
        item["scenario_type"] for item in evaluations
    )

    condition_scenario_counts = Counter(
        (
            item["actual_visual_condition"],
            item["scenario_type"]
        )
        for item in evaluations
    )

    persona_counts = Counter(
        item["operator_persona"] for item in complaints
    )

    print("\nCOMPLAINT GENERATION COMPLETED")
    print(f"Total complaints: {len(complaints)}")
    print(f"Total evaluation records: {len(evaluations)}")

    print("\nScenario distribution:")

    for scenario_name in SCENARIOS:
        print(
            f"{scenario_name:30} "
            f"{scenario_counts[scenario_name]}"
        )

    print("\nCondition-wise distribution:")

    for condition in ("normal", "anomalous"):
        for scenario_name in SCENARIOS:
            print(
                f"{condition:12} "
                f"{scenario_name:30} "
                f"{condition_scenario_counts[(condition, scenario_name)]}"
            )

    print("\nPersona distribution:")

    for persona, _ in PERSONAS:
        print(f"{persona:30} {persona_counts[persona]}")

    print("\nExample complaints:")

    for complaint in complaints[:8]:
        print(
            f"\n{complaint['complaint_id']} | "
            f"{complaint['operator_persona']}"
        )
        print(complaint["complaint_text"])

    print(f"\nInference complaints: {COMPLAINTS_PATH}")
    print(f"Evaluation data: {EVALUATION_PATH}")


if __name__ == "__main__":
    main()
