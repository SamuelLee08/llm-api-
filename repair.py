from parse import parse_json_response
from validate import validate_output
from llm_client import llm

def repair_output(system_prompt: str, user_input: str, raw_response: str, validation_error: str) -> dict:
    repair_prompt = f"""Your previous answer was rejected for this reason:

{validation_error}

Here was your previous answer:
{raw_response}

Please return ONLY corrected JSON matching the schema, with no other text."""
    
    fixed_response = llm.call_model(system_prompt, repair_prompt)
    
    try:
        parsed = parse_json_response(fixed_response)
        output, error = validate_output(parsed)
        if output:
            return output
        return None
    except Exception:
        return None
