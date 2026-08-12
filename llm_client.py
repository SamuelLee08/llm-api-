import os
from openai import OpenAI
from pathlib import Path

class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            base_url=os.environ["LLM_BASE_URL"],
            api_key=os.environ["LLM_API_KEY"]
        )
    
    def load_prompt(self, filename: str) -> str:
        """Load prompt from file"""
        path = Path("prompts") / filename
        with open(path, "r") as f:
            return f.read()
    
    def call_model(self, system_prompt: str, user_input: str) -> str:
        """Call the LLM with system prompt + user input"""
        response = self.client.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            temperature=0.2,  # Low = consistent answers
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
        )
        return response.choices[0].message.content

# Create a global client instance
llm = LLMClient()
