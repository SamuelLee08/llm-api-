import os
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException
from schema import TriageInput, TriageOutput, CategoryEnum, UrgencyEnum
from llm_client import llm
from parse import parse_json_response
from validate import validate_output
from repair import repair_output

app = FastAPI()

@app.post("/triage")
def triage(input: TriageInput):
    """Classify a support message by category and urgency"""
    
    if os.environ.get("LLM_STUB") == "1":
        return TriageOutput(
            category=CategoryEnum.OTHER,
            urgency=UrgencyEnum.NORMAL,
            confidence=1.0,
            reason="Stub mode enabled"
        )
    
    system_prompt = llm.load_prompt("triage-v1.md")
    raw_response = llm.call_model(system_prompt, input.text)
    
    try:
        parsed = parse_json_response(raw_response)
    except ValueError as e:
        print(f"Parse failed: {str(e)}")
        print(f"Raw response: {raw_response}")
        raise HTTPException(status_code=422, detail="Model did not return valid JSON")
    
    output, validation_error = validate_output(parsed)
    
    if output:
        return output
    
    print(f"Validation failed: {validation_error}")
    
    repaired = repair_output(
        system_prompt,
        input.text,
        raw_response,
        str(validation_error)
    )
    
    if repaired:
        print("Repair succeeded")
        return repaired
    
    print(f"Repair failed for input: {input.text}")
    
    os.makedirs("logs", exist_ok=True)
    with open("logs/quarantine.jsonl", "a") as f:
        quarantine_entry = {
            "timestamp": datetime.now().isoformat(),
            "input": input.text,
            "raw_response": raw_response,
            "validation_error": str(validation_error),
            "prompt_version": "triage-v1"
        }
        f.write(json.dumps(quarantine_entry) + "\n")
    
    raise HTTPException(status_code=422, detail="Could not produce valid output")

@app.get("/")
def read_root():
    return {"message": "LLM Triage API is running"}
