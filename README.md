# Visual Inspection & Intelligent Maintenance Work-Order Generator

An AI-powered industrial inspection prototype that combines visual analysis,
operator observations, and LLM-based reasoning to generate structured
maintenance work-order recommendations.

## Architecture

1. **Image Input:** Accepts an industrial component image.
2. **Vision Analysis:** Uses a vision-language model to identify visual
   observations, abnormalities, and uncertainties.
3. **Maintenance Reasoning:** Combines vision findings with operator
   complaints to generate a structured maintenance work order.
4. **Image Generation:** Generates AI-created maintenance reference
   illustrations.
5. **Application:** FastAPI backend and Streamlit frontend orchestrate
   the workflow.

## Technology Stack

- Python
- Gemini API
- Cloudflare Workers AI
- Pydantic
- FastAPI
- Streamlit
- Pillow

## Project Structure

```text
src/
  vision/
  llm/
  image_generation/
  application/
    api/
    services/
frontend/
scripts/
docs/