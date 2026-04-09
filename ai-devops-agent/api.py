from fastapi import FastAPI
from pydantic import BaseModel
import requests
import json
import re

app = FastAPI()

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "neural-chat:7b"


class ErrorRequest(BaseModel):
    error: str


@app.get("/")
def home():
    return {"message": "AI DevOps Agent API is running 🚀"}


import re
import json

def clean_llm_output(text: str):
    try:
        # Remove markdown
        text = text.replace("```json", "").replace("```", "").strip()

        # Find first { and last }
        start = text.find("{")
        end = text.rfind("}") + 1

        if start != -1 and end != -1:
            json_str = text[start:end]
            return json.loads(json_str)

        return None
    except Exception as e:
        print("Parsing error:", e)
        return None

def call_llm(prompt: str):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            }
        )

        data = response.json()
        raw_text = data.get("response", "")

        print("\nRAW LLM OUTPUT:\n", raw_text)

        # 🔥 Try direct JSON first
        try:
            return json.loads(raw_text)
        except:
            pass

        # 🔥 Clean and retry
        cleaned = clean_llm_output(raw_text)
        if cleaned:
            return cleaned

        # 🔥 FINAL fallback (VERY IMPORTANT)
        return {
            "root_cause": "Model formatting issue",
            "fix_steps": "Try using a better model like mistral or llama3",
            "explanation": raw_text[:200]
        }

    except Exception as e:
        return {
            "root_cause": "API Error",
            "fix_steps": "",
            "explanation": str(e)
        }
    

@app.post("/analyze")
def analyze_error(req: ErrorRequest):
    prompt = f"""
You are a JSON generator.

Rules:
- Output ONLY valid JSON
- Do NOT use markdown
- Do NOT add ```json
- Do NOT explain anything
- Do NOT add extra text

Return exactly this format:

{{
  "root_cause": "string",
  "fix_steps": "string",
  "explanation": "string"
}}

Error:
{req.error}
"""

    result = call_llm(prompt)
    return result