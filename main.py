import os
from fastapi import FastAPI, HTTPException
from schema import TriageInput, TriageOutput, CategoryEnum, UrgencyEnum
from llm_client import llm

app = FastAPI()

@app.post("/triage")
def triage(input: TriageInput):
    """Classify a support message by category and urgency"""
    
    # Check stub mode
    if os.environ.get("LLM_STUB") == "1":
        return TriageOutput(
            category=CategoryEnum.OTHER,
            urgency=UrgencyEnum.NORMAL,
            confidence=1.0,
            reason="Stub mode enabled"
        )
    
    # Load prompt from file
    system_prompt = llm.load_prompt("triage-v1.md")
    
    # Call the LLM
    raw_response = llm.call_model(system_prompt, input.text)
    
    # For now, just print and return raw response
    # (Stage 3 will add validation + repair)
    print(f"Raw response: {raw_response}")
    
    return {"raw_response": raw_response}

@app.get("/")
def read_root():
    return {"message": "LLM Triage API is running"}
