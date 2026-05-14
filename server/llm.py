import json
import os
import httpx
SYSTEM_PROMPT = (
    "You are a helpful local voice assistant. "
    "Answer naturally in 1 to 3 short sentences."
)
async def ask_ollama(user_text: str) -> str:
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    prompt = f"User said: {user_text}\nAnswer:"
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{host}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "system": SYSTEM_PROMPT,
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_predict": 160,
                },
            },
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip()
