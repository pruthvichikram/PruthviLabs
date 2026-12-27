import os
import requests

GEMINI_MODEL = "gemini-3.5-flash-lite"
API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    f"models/{GEMINI_MODEL}:generateContent"
)

SYSTEM_INSTRUCTION = """
You are CyberMind, a helpful, intelligent AI assistant.
Answer the user's actual question directly.
You can discuss programming, cybersecurity, networking, Linux,
Python, education, careers, technology, science and general topics.
Give accurate, practical answers.
If you are unsure, say so. Never invent facts.
Use clear English and provide code examples when useful.
"""


def get_ai_response(message, history=None):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Gemini API key not found. Set the GEMINI_API_KEY "
            "environment variable and restart CyberMind."
        )

    contents = []

    for item in (history or []):
        role = item.get("role")
        text = item.get("text", "")

        if role in ("user", "model") and text:
            contents.append({
                "role": role,
                "parts": [{"text": text}]
            })

    contents.append({
        "role": "user",
        "parts": [{"text": message}]
    })

    payload = {
        "systemInstruction": {
            "parts": [{"text": SYSTEM_INSTRUCTION}]
        },
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 2048
        }
    }

    try:
        response = requests.post(
            API_URL,
            params={"key": api_key},
            json=payload,
            timeout=60
        )

        if response.status_code != 200:
            try:
                error = response.json().get("error", {}).get(
                    "message", response.text
                )
            except ValueError:
                error = response.text

            raise RuntimeError(f"Gemini API error: {error}")

        data = response.json()
        candidates = data.get("candidates", [])

        if not candidates:
            raise RuntimeError("The AI returned an empty response.")

        parts = candidates[0].get("content", {}).get("parts", [])
        answer = "\n".join(
            part["text"] for part in parts if "text" in part
        ).strip()

        if not answer:
            raise RuntimeError("The AI returned an empty response.")

        return answer

    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out. Try again.")

    except requests.exceptions.ConnectionError:
        raise RuntimeError("No internet connection. Check your network.")

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Connection error: {error}")