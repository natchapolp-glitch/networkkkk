from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any
from interpreter.sound_analyzer import analyze_sound
from interpreter.movement_analyzer import analyze_movement
from interpreter.biosignal_analyzer import analyze_biosignal
from interpreter.semantic_mapper import map_semantic

app = FastAPI(
    title="Animal-AI Network API",
    description="AI Semantic Interpreter สำหรับแปลสัญญาณชีวภาพของสัตว์",
    version="1.0.0",
)

# CORS — allow frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    use_case: str  # wildlife, livestock, companion
    data_type: str  # wav, csv, json
    file_name: str
    data: dict[str, Any]


class AnalyzeResponse(BaseModel):
    meaning: str
    label: str
    confidence: float
    action: str
    priority: str
    rawFeatures: dict[str, Any]
    details: str


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "Animal-AI Network API"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    try:
        # Route to the correct analyzer based on data type
        if request.data_type in ("wav", "sound"):
            analysis = analyze_sound(request.data)
        elif request.data_type == "csv":
            analysis = analyze_movement(request.data)
        elif request.data_type == "json":
            # Determine if it's biosignal or sound based on data keys
            if "heartRate_bpm" in request.data or "cortisol_ngml" in request.data or "temperature_c" in request.data:
                analysis = analyze_biosignal(request.data)
            elif "pitch_hz" in request.data or "bark_count" in request.data:
                analysis = analyze_sound(request.data)
            else:
                analysis = analyze_biosignal(request.data)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported data type: {request.data_type}")

        # Map to semantic meaning based on use case
        result = map_semantic(analysis, request.use_case)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
