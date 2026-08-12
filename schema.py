from pydantic import BaseModel, Field
from enum import Enum
from typing import List

class CategoryEnum(str, Enum):
    BILLING = "billing"
    BUG = "bug"
    FEATURE = "feature"
    OTHER = "other"

class UrgencyEnum(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"

class TriageOutput(BaseModel):
    category: CategoryEnum = Field(..., description="Message category")
    urgency: UrgencyEnum = Field(..., description="Urgency level")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence 0-1")
    reason: str = Field(..., max_length=200, description="Why this classification")

class TriageInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="Support message")
