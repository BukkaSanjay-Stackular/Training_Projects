import json
import requests
from memory import store_error_solution, search_similar_error

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral:latest "


# 🔧 Safe response parser
def parse_ollama_response(response):
    try:
        return response.json()
    except:
        print("❌ Failed to parse JSON response")
        return {}


# 🤖 Agent decision
def agent_decide_action(error_message: str):
    prompt = f"""
You are an AI agent.

Decide the best action.

Actions:
1. use_memory
2. analyze

Return ONLY JSON:
{{ "action": "use_memory" }} or {{ "action": "analyze" }}

Error:
{error_message}
"""

    response = requests.post(
        OLLAMA_URL,
        json={"model": MODEL, "prompt": prompt, "stream": False}
    )

    data = parse_ollama_response(response)
    raw = data.get("response", "")

    try:
        cleaned = raw.replace("```json", "").replace("```", "").strip()
        decision = json.loads(cleaned)
        return decision.get("action", "analyze")
    except:
        return "analyze"



import re
import json

def extract_json(text: str):
    try:
        # Remove markdown
        text = text.replace("```json", "").replace("```", "").strip()

        # Extract JSON block
        start = text.find("{")
        end = text.rfind("}") + 1

        if start != -1 and end != -1:
            json_str = text[start:end]
            return json.loads(json_str)

        return None
    except Exception as e:
        print("JSON parse error:", e)
        return None

# 🧠 LLM analysis (STRUCTURED)
def analyze_with_llm(error_message: str):
    prompt = f"""
You are a senior DevOps engineer.

STRICT RULE:
Return ONLY valid JSON. No explanation outside JSON.

Format:
{{
  "root_cause": "...",
  "fix_steps": "...",
  "explanation": "..."
}}

Error:
{error_message}
"""

    response = requests.post(
        OLLAMA_URL,
        json={"model": MODEL, "prompt": prompt, "stream": False}
    )

    data = parse_ollama_response(response)
    raw = data.get("response", "")

    structured = extract_json(raw)

    if structured:
        return structured

    return {
        "root_cause": "Parsing failed",
        "fix_steps": raw,
        "explanation": "Model did not return clean JSON"
    }

# 🔁 Main agent flow
def analyze_error(error_message: str):
    if not error_message.strip():
        return "⚠️ Please enter a valid error."

    action = agent_decide_action(error_message)
    print(f"\n🤖 Agent decided: {action}")

    if action == "use_memory":
        result = search_similar_error(error_message)
        if result:
            return f"🧠 From Memory:\n{result}"
        else:
            action = "analyze"

    if action == "analyze":
        result = analyze_with_llm(error_message)

        # 🔧 store as string (IMPORTANT FIX)
        store_error_solution(error_message, json.dumps(result))

        return result


# 🖥 CLI loop
if __name__ == "__main__":
    while True:
        error = input("\nEnter your error (or 'exit'): ")

        if error.lower() == "exit":
            break

        result = analyze_error(error)

        if isinstance(result, dict):
            print("\n🔍 Root Cause:\n", result.get("root_cause"))
            print("\n🛠 Fix Steps:\n", result.get("fix_steps"))
            print("\n📘 Explanation:\n", result.get("explanation"))
        else:
            print("\n", result)