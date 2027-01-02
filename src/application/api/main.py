
from fastapi import FastAPI

from src.application.api.routes import router


app = FastAPI(
    title="Visual Inspection & Maintenance Work-Order Generator",
    description=(
        "AI-assisted industrial component inspection "
        "and maintenance work-order generation."
    ),
    version="1.0.0"
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "application": "Visual Inspection & Maintenance Work-Order Generator",
        "message": "Backend API is running."
    }
