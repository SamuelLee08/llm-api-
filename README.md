# LLM Triage API

Classify customer support messages by category, urgency, and confidence.

## Setup

```bash
pip3 install fastapi uvicorn pydantic openai
export LLM_BASE_URL=https://openrouter.ai/api/v1
export LLM_API_KEY=sk-or-v1-your-key
export LLM_MODEL=openrouter/free
export LLM_STUB=1
uvicorn main:app --reload
```

## Usage

### Valid Request
```bash
curl -X POST http://localhost:8000/triage \
  -H "Content-Type: application/json" \
  -d '{"text": "My payment failed"}'
```

Response (200):
```json
{
  "category": "billing",
  "urgency": "normal",
  "confidence": 1.0,
  "reason": "Stub mode enabled"
}
```

### Invalid Request (missing field)
```bash
curl -X POST http://localhost:8000/triage \
  -H "Content-Type: application/json" \
  -d '{}'
```

Response (400):
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "text"],
      "msg": "Field required"
    }
  ]
}
```

## Job Card

**What it does:** Classify customer support messages by category and urgency.

**Input:**
```json
{
  "text": "string, 1-2000 characters"
}
```

**Output:**
```json
{
  "category": "one of [billing, bug, feature, other]",
  "urgency": "one of [low, normal, high]",
  "confidence": 0.0-1.0,
  "reason": "one short sentence"
}
```

**It must never:**
- Invent a category outside the list
- Return free text
- Give medical, legal, or financial advice

**When unsure:**
- Return "other" with confidence < 0.5
EOFgit add main.py schema.py README.md
git commit -m "Stage 1: endpoint, input validation, output schema, stub mode"
git log --oneline

