from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models.schemas import DebugRequest, DebugResponse
from app.pipeline.orchestrator import run_debug_pipeline

app = FastAPI(
    title="AI Code Debugger",
    description="Multi-agent AI debugging team powered by AutoGen and Groq",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "AI Debugger is running"}

@app.post("/debug", response_model=DebugResponse)
def debug_code(request: DebugRequest):
    try:
        result = run_debug_pipeline(
            code=request.code,
            language=request.language.value
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))