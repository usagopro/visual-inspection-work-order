
# Visual Inspection & Intelligent Maintenance Work-Order Generator

An AI-powered industrial inspection and maintenance work-order generation system that combines Vision-Language Models (VLMs), Large Language Models (LLMs), and generative image models to assist with industrial component inspection and maintenance decision-making.

> **Project status:** Core implementation completed. Vision prompt V2 evaluation completed. Final evaluation results documented below.

## 1. Project Overview

Industrial inspection often requires engineers to examine component images, interpret operator observations, identify potential abnormalities, and prepare maintenance documentation.

This project explores how Generative AI can assist with this workflow.

The system accepts:
- An image of an industrial component.
- A textual complaint or observation from an operator.

It analyses the visual evidence, reconciles it with the operator's complaint, and generates a structured maintenance work order for human review.

The system is designed as a decision-support tool, not an autonomous maintenance system.

## 2. Key Features

### AI-powered visual inspection
- Analyses industrial component images using Google's Gemini Vision model.
- Identifies visible physical abnormalities and configuration concerns.
- Extracts structured visual observations.
- Reports uncertainty and limitations.
- Produces structured inspection reports using Pydantic schemas.

### Intelligent maintenance reasoning
- Combines visual inspection findings with operator complaints.
- Reconciles conflicting or incomplete evidence.
- Identifies potential maintenance issues.
- Assigns a suggested maintenance priority.
- Generates recommended actions and verification requirements.
- Includes safety precautions and human-review requirements.

### AI-generated maintenance illustrations
- Generates supporting maintenance and inspection illustrations using Cloudflare Workers AI and FLUX.1 Schnell.
- Supports different illustration types.
- Clearly distinguishes AI-generated illustrations from actual inspection evidence.

### Application interface
- Streamlit frontend.
- FastAPI backend.
- Image upload and operator complaint input.
- Structured visual inspection results.
- Generated maintenance work orders.
- Optional AI-generated illustrations.

## 3. System Architecture

```mermaid
flowchart TD
    A[Industrial Component Image] --> B[FastAPI Backend]
    C[Operator Complaint] --> B

    B --> D[Vision Analysis Module]
    D --> E[Gemini Vision Model]
    E --> F[Structured Inspection Report]

    F --> G[LLM Reasoning Module]
    C --> G
    G --> H[Gemini LLM]
    H --> I[Maintenance Work Order]

    I --> J{Illustration Requested?}
    J -->|Yes| K[Image Generation Module]
    K --> L[Cloudflare FLUX.1 Schnell]
    L --> M[AI-Generated Illustration]

    J -->|No| N[Final Response]
    M --> N
    I --> N

    N --> O[Streamlit Application]
    O --> P[Human Review]
```

### Processing workflow

1. The operator uploads an industrial component image and enters an observation or complaint.
2. The backend validates the uploaded image.
3. The Vision module analyses the image and generates a structured inspection report.
4. The LLM module receives the inspection report and operator complaint.
5. The reasoning engine generates a structured maintenance work order.
6. If requested, the image-generation module creates a supporting illustration.
7. The application displays the results for human review.

## 4. Technology Stack

| Area | Technologies |
|---|---|
| Programming language | Python |
| Vision-language model | Google Gemini |
| LLM reasoning | Google Gemini |
| Image generation | Cloudflare Workers AI, FLUX.1 Schnell |
| Backend | FastAPI |
| Frontend | Streamlit |
| Data validation | Pydantic |
| Image processing | Pillow |
| API integration | Google GenAI SDK, Requests |
| Configuration | python-dotenv |
| Version control | Git and GitHub |

## 5. Project Structure

```text
visual-inspection-work-order/
│
├── src/
│   ├── vision/
│   │   ├── prompts/
│   │   ├── schemas.py
│   │   ├── image_validator.py
│   │   ├── vision_client.py
│   │   └── interface.py
│   │
│   ├── llm/
│   │   ├── prompts/
│   │   ├── schemas.py
│   │   ├── llm_client.py
│   │   └── reasoning_engine.py
│   │
│   ├── image_generation/
│   │   ├── prompts/
│   │   ├── schemas.py
│   │   ├── image_client.py
│   │   └── generation_engine.py
│   │
│   └── application/
│       ├── api/
│       └── services/
│
├── frontend/
│   └── app.py
│
├── scripts/
│   ├── test_vision_analysis.py
│   ├── evaluate_vision_batch.py
│   ├── evaluate_vision_full.py
│   ├── evaluate_vision_targeted.py
│   ├── evaluate_vision_metrics.py
│   ├── compare_vision_v1_v2.py
│   ├── inspect_vision_errors.py
│   ├── test_llm_reasoning.py
│   ├── test_image_generation.py
│   ├── test_inspection_service.py
│   └── test_application_api.py
│
├── docs/
├── reports/
├── dataset/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Note: Dataset and generated report directories are used locally and are not distributed as part of the source repository. The structure above is representative; refer to the repository for the exact current file list.

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- Google Gemini API access.
- Cloudflare Workers AI access for image generation.

### Clone the repository

```bash
git clone https://github.com/usagopro/visual-inspection-work-order.git

cd visual-inspection-work-order
```

### Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file using the provided example:

```powershell
Copy-Item .env.example .env
```

Configure the required credentials and model settings in `.env`.

Do not commit API keys or other secrets to GitHub.

## 7. Running the Application

Start the FastAPI backend:

```powershell
python -m uvicorn src.application.api.main:app --reload
```

Start the Streamlit frontend in another terminal:

```powershell
streamlit run frontend/app.py
```

The frontend communicates with the FastAPI backend to execute the inspection workflow.

## 8. Vision Module Evaluation

The vision module was evaluated using a selected subset of the MVTec AD dataset.

### Dataset

Dataset source: [MVTec AD](https://www.mvtec.com/company/research/datasets/mvtec-ad)

Hugging Face mirror: [Voxel51/mvtec-ad](https://huggingface.co/datasets/Voxel51/mvtec-ad)

A local experimental subset contains 120 images from three component categories:

- Cable
- Metal nut
- Screw

Dataset composition:

| Split | Images |
|---|---:|
| Training | 30 |
| Testing | 90 |
| Total | 120 |

The test split contains 30 images per category, including normal and anomalous samples.

The dataset also contains corresponding masks and ground-truth metadata for offline evaluation.

**Dataset licence:** The Hugging Face mirror used for this experiment identifies the dataset under CC BY-NC-SA 4.0. Refer to the original dataset terms and attribution requirements before redistribution or commercial use.

Dataset images, masks, and evaluation annotations are not included in this repository.

### Prompt experiments

Two versions of the vision inspection prompt were developed.

**V1**
- Initial industrial visual inspection instructions.
- Four generic few-shot examples.
- Structured abnormality and configuration reporting.

**V2**
- Expanded industrial inspection instructions.
- Seven few-shot examples.
- Improved attention to surface integrity, geometric deviations, component completeness and configuration.
- More explicit defect evidence and uncertainty reporting.

### Evaluation methodology

The evaluation compares model predictions against the dataset's ground-truth labels.

The following metrics are used:

- Accuracy
- Precision
- Recall
- Specificity
- F1-score
- Confusion matrix

Two prediction definitions are considered:

1. **Physical abnormality only:** A prediction is anomalous when `physical_abnormalities` is non-empty.
2. **Physical abnormality or configuration concern:** A prediction is anomalous when either `physical_abnormalities` or `configuration_concerns` is non-empty.

The two definitions are reported separately because configuration concerns and physical abnormalities represent different inspection findings. A configuration concern may require an approved engineering specification or reference image before it can be confirmed as a defect.

Failed model inferences are recorded separately and excluded from classification metrics. They are not treated as normal predictions.

### V1 versus V2: Paired evaluation

To make the comparison fair, both prompt versions were evaluated on the same 87 images successfully processed by both versions.

V1 successfully processed 90 images, while V2 successfully processed 87. Three V2 inferences failed because of API availability errors and were excluded from the paired comparison.

#### Physical abnormalities only

| Metric | V1 | V2 |
|---|---:|---:|
| Evaluated images | 87 | 87 |
| True positives | 32 | 49 |
| False positives | 3 | 15 |
| True negatives | 27 | 15 |
| False negatives | 25 | 8 |
| Accuracy | 67.82% | **73.56%** |
| Precision | **91.43%** | 76.56% |
| Recall | 56.14% | **85.96%** |
| Specificity | **90.00%** | 50.00% |
| F1-score | 69.57% | **80.99%** |

#### Physical abnormalities OR configuration concerns

| Metric | V1 | V2 |
|---|---:|---:|
| Evaluated images | 87 | 87 |
| True positives | 34 | 51 |
| False positives | 3 | 16 |
| True negatives | 27 | 14 |
| False negatives | 23 | 6 |
| Accuracy | 70.11% | **74.71%** |
| Precision | **91.89%** | 76.12% |
| Recall | 59.65% | **89.47%** |
| Specificity | **90.00%** | 46.67% |
| F1-score | 72.34% | **82.26%** |

### Evaluation observations

V2 improved anomaly recall and F1-score under both prediction definitions.

For the physical-abnormality-only evaluation:

- V1 detected 32 of 57 anomalous images.
- V2 detected 49 of 57 anomalous images.
- V2 detected 17 additional anomalous images.
- False positives increased from 3 to 15.

For the combined evaluation:

- V1 detected 34 of 57 anomalous images.
- V2 detected 51 of 57 anomalous images.
- V2 detected 17 additional anomalous images.
- False positives increased from 3 to 16.

The results demonstrate a sensitivity-versus-false-alarm trade-off:

- V1 was more conservative, with higher precision and specificity.
- V2 was more sensitive, with higher recall and F1-score, but lower precision and specificity.

The physical-only evaluation is the primary benchmark because it is more directly aligned with the dataset's normal/anomalous labels. The combined evaluation is a secondary experiment that measures the effect of including configuration concerns.

### Evaluation limitations

- The experiment uses a limited subset of 120 images across three component categories.
- The test set contains 90 images; the paired V1/V2 comparison uses 87 successfully processed images.
- Three V2 inference failures were caused by API availability errors and were excluded from classification metrics.
- The results measure image-level normal/anomalous classification, not pixel-level localization accuracy.
- Configuration concerns may require approved engineering specifications to confirm whether they represent actual defects.
- Results from this dataset should not be interpreted as production-level industrial inspection performance.

## 9. Safety and Limitations

- The system provides recommendations for human review.
- It does not autonomously execute maintenance operations.
- Visual evidence alone may not establish the root cause of a defect.
- Component orientation and dimensional conformity may require approved reference images or engineering specifications.
- Reflections, lighting and image quality can affect visual interpretation.
- AI-generated illustrations are not actual inspection evidence.
- Maintenance recommendations must be verified by qualified personnel.
- Applicable manufacturer specifications and safety procedures take precedence over generated recommendations.

## 10. Future Improvements

Potential future development areas include:

- Reference-image-based component comparison.
- Generalized few-shot inspection examples.
- Two-stage visual observation and defect assessment.
- Image-processing-based geometric anomaly detection.
- Expanded industrial component categories.
- Larger and more diverse evaluation datasets.
- Improved quantitative evaluation and error analysis.
- Retrieval-augmented generation using technical manuals and manufacturer specifications.
- Integration with maintenance management systems.

## 11. Project Objective

This project demonstrates an applied Generative AI engineering workflow combining vision-language models, LLM reasoning, structured outputs, image generation, backend API development and frontend integration.

The primary objective is to build a practical AI-assisted industrial inspection system that transforms visual and textual observations into structured, evidence-based maintenance documentation while retaining human oversight.

---
