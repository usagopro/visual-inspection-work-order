# Dataset Documentation

## 1. Overview

This dataset supports the Visual Inspection and Intelligent Maintenance Work-Order Generator project.

It combines industrial product images with simulated operator complaints to evaluate whether an AI system can identify visible abnormalities, interpret operator observations, and generate evidence-grounded maintenance recommendations.

The dataset is intended for experimentation, prototyping, and evaluation. It is not a substitute for real industrial inspection data or professional maintenance procedures.

## 2. Original Dataset

**Source:** [MVTec Anomaly Detection (MVTec AD)](https://www.mvtec.com/company/research/datasets/mvtec-ad)

**Hugging Face mirror:** [Voxel51/mvtec-ad](https://huggingface.co/datasets/Voxel51/mvtec-ad)

**Original license:** CC BY-NC-SA 4.0.

The original dataset contains normal and anomalous industrial product images, with pixel-level ground-truth annotations for anomalous samples.

The project uses a selected subset of three categories:

- Cable
- Metal nut
- Screw

The original dataset's training and testing splits are preserved.

## 3. Dataset Composition

A total of 120 images were selected.

| Category | Train normal | Test normal | Test anomaly | Total |
|---|---:|---:|---:|---:|
| Cable | 10 | 10 | 20 | 40 |
| Metal nut | 10 | 10 | 20 | 40 |
| Screw | 10 | 10 | 20 | 40 |
| **Total** | **30** | **30** | **60** | **120** |

The dataset contains:

- 60 normal images.
- 60 anomalous images.
- 60 anomaly ground-truth masks.

## 4. Directory Structure

```text
dataset/
├── images/
│   ├── cable/
│   ├── metal_nut/
│   └── screw/
├── masks/
│   ├── cable/
│   ├── metal_nut/
│   └── screw/
├── metadata/
│   ├── samples.csv
│   └── ground_truth.json
├── complaints/
│   ├── operator_complaints.json
│   └── complaint_evaluation.json
└── README.md
```

## 5. Metadata and Ground Truth

### samples.csv

Contains the selected sample IDs, image paths, categories, and original dataset split information.

### ground_truth.json

Contains the actual visual condition and anomaly annotation references for evaluation.

Ground-truth labels and masks must not be provided to the AI during inference.

### Anomaly masks

Pixel-level annotations identifying anomalous regions in the original images. These are reserved for evaluation if anomaly localization is implemented.

## 6. Operator Complaints

A synthetic operator complaint was generated for every selected image, resulting in 120 complaint records.

The complaints simulate different workplace communication styles and levels of technical experience.

### Operator personas

Twelve personas were used, with ten complaints per persona:

- Experienced technician
- New operator
- Production operator
- Quality inspector
- Shift supervisor
- Maintenance engineer
- Busy operator
- Cautious operator
- Urgent shift operator
- Previous-shift reporter
- Detail-oriented operator
- Routine inspector

### Complaint scenarios

| Scenario | Count |
|---|---:|
| Operator suspects issue | 30 |
| Operator reports normal | 25 |
| Neutral inspection | 30 |
| Vague or uncertain | 20 |
| Operational concern | 15 |
| **Total** | **120** |

Complaints are intentionally not always consistent with the actual visual condition. This tests whether the AI can independently assess the image instead of blindly accepting the operator's description.

## 7. Inference and Evaluation Separation

**Intended inference inputs:**

- Equipment image
- Corresponding operator complaint

**Evaluation-only information:**

- Ground-truth labels
- Anomaly masks
- Complaint evaluation references

The AI system must not access evaluation-only information when generating inspection reports or work orders.

## 8. Data Preparation and Validation

The dataset was selected and downloaded using scripts in the `scripts/` directory.

Validation checks include:

- Sample count and unique sample IDs.
- Image readability.
- Anomaly mask readability.
- Image and mask dimension consistency.
- Presence of masks for anomalous samples.
- Correct sample-to-complaint mapping.
- Complaint and evaluation record counts.

## 9. Limitations

- This is a small subset of a public industrial anomaly dataset.
- Images represent controlled inspection conditions and may not reflect the complexity of real factory environments.
- Operator complaints are synthetically generated, not collected from actual technicians.
- The dataset covers only three industrial product categories.
- Image-based inspection cannot independently establish hidden mechanical or operational failures.
- AI-generated recommendations require human review before any maintenance action.

## 10. License and Attribution

The original MVTec AD dataset is distributed under CC BY-NC-SA 4.0.

This project uses a selected subset for non-commercial educational and experimental purposes. The original dataset must be appropriately attributed, and its license terms must be respected.

Commercial use requires checking the original licensing terms and obtaining any additional permissions that may be necessary.