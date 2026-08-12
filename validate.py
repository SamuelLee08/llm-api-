from pydantic import ValidationError
from schema import TriageOutput

def validate_output(parsed_dict: dict) -> tuple:
    """
    Validate parsed JSON against schema.
    Returns (output, error) — one will be None.
    """
    try:
        output = TriageOutput.model_validate(parsed_dict)
        return output, None
    except ValidationError as e:
        return None, e
