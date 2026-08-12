import os
from fastapi import FastAPI, HTTPException
from schema import TriageInput, TriageOutput, CategoryEnum, UrgencyEnum

app = FastAPI()

@app.post("/triage")
def triage(input: TriageInput):
    """Classify a support message by category, urgency, and confidence"""
    
    # Check stub mode
    if os.environ.get("LLM_STUB") == "1":
        return TriageOutput(
            category=CategoryEnum.OTHER,
            urgency=UrgencyEnum.NORMAL,
            confidence=1.0,
            reason="Stub mode enabled"
        )
    
    # TODO: Stage 2 - call the actual model
    raise HTTPException(status_code=501, detail="LLM integration not implemented yet")

@app.get("/")
def read_root():
    return {"message": "LLM Triage API is running"}
