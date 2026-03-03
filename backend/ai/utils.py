# backend/ai/utils.py
import os
import requests

GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Ensure this is set in your .env or environment

def call_groq_llm(prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    json_data = {
        "messages": [
            {"role": "system", "content": "You are a helpful Telangana tourism assistant."},
            {"role": "user", "content": prompt}
        ],
        "model": "llama-3.3-70b-versatile"  # Groq supports LLaMA 3.3
    }

    response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=json_data)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()