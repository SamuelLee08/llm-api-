import os
import time
import random
import json
import logging
from datetime import datetime
from pathlib import Path
from openai import OpenAI, APIError, RateLimitError, APIConnectionError

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            base_url=os.environ["LLM_BASE_URL"],
            api_key=os.environ["LLM_API_KEY"],
            timeout=30.0  # 30 seconds, not SDK default of 10 minutes
        )
    
    def load_prompt(self, filename: str) -> str:
        """Load prompt from file"""
        path = Path("prompts") / filename
        with open(path, "r") as f:
            return f.read()
    
    def call_model_with_retries(self, prompt: str, user_input: str, max_retries: int = 2) -> str:
        """
        Call model with exponential backoff + jitter.
        Returns response text, or None on unrecoverable error.
        """
        
        for attempt in range(max_retries + 1):
            try:
                response = self.client.chat.completions.create(
                    model=os.environ["LLM_MODEL"],
                    temperature=0.2,
                    messages=[
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": user_input}
                    ]
                )
                return response.choices[0].message.content
            
            except (APIConnectionError, TimeoutError) as e:
                # Network/timeout errors: retry
                if attempt < max_retries:
                    wait = (2 ** attempt) + random.uniform(0, 1)
                    logger.warning(f"Timeout/connection error, retrying in {wait:.1f}s: {e}")
                    time.sleep(wait)
                    continue
                logger.error(f"Timeout after {max_retries} retries")
                return None
            
            except RateLimitError as e:
                # 429: check Retry-After header
                retry_after = e.response.headers.get("Retry-After") if hasattr(e, "response") else None
                if retry_after:
                    wait = float(retry_after)
                else:
                    wait = (2 ** attempt) + random.uniform(0, 1)
                
                if attempt < max_retries:
                    logger.warning(f"Rate limited, retrying in {wait:.1f}s")
                    time.sleep(wait)
                    continue
                return None
            
            except APIError as e:
                # Check if 5xx (retriable) or 4xx (not retriable)
                status_code = getattr(e, "status_code", None)
                if status_code and 500 <= status_code < 600:
                    if attempt < max_retries:
                        wait = (2 ** attempt) + random.uniform(0, 1)
                        logger.warning(f"5xx error, retrying in {wait:.1f}s: {e}")
                        time.sleep(wait)
                        continue
                
                # 4xx errors: never retry (bad key, invalid model, etc)
                logger.error(f"Non-retriable API error: {e}")
                return None
            
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                return None
        
        return None
    
    def call_model_with_logging(self, prompt: str, user_input: str) -> tuple:
        """
        Call model and log cost data.
        Returns (response_text, log_entry)
        """
        
        start_time = time.time()
        response_text = self.call_model_with_retries(prompt, user_input)
        duration_ms = (time.time() - start_time) * 1000
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "prompt_version": "triage-v1",
            "model": os.environ["LLM_MODEL"],
            "duration_ms": int(duration_ms),
            "status": "success" if response_text else "failed"
        }
        
        # Log to stdout as JSON line
        print(json.dumps(log_entry))
        
        return response_text, log_entry
    
    def call_model(self, system_prompt: str, user_input: str) -> str:
        """Call model (for backwards compatibility)"""
        response, _ = self.call_model_with_logging(system_prompt, user_input)
        return response

llm = LLMClient()
