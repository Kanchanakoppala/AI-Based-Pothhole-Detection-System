# llm_layer.py
from dotenv import load_dotenv
load_dotenv()

import os
import time
from google import genai

USE_LLM = os.getenv("USE_LLM", "true").lower() == "true"
PRIMARY = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"]) if USE_LLM else None


def _fallback_models():
    try:
        names = [
            m.name.replace("models/", "")
            for m in client.models.list()
            if "generateContent" in (m.supported_actions or [])
        ]
        return [
            n for n in names
            if "flash" in n and n != PRIMARY
            and not any(x in n for x in ("image", "tts", "live", "audio", "2.5"))
        ][:3]
    except Exception:
        return []


def _generate(prompt):
    if not USE_LLM or client is None:
        return None
    for model in [PRIMARY] + _fallback_models():
        for attempt in range(2):
            try:
                return client.models.generate_content(model=model, contents=prompt).text
            except Exception as e:
                print(f"LLM error ({model}, attempt {attempt + 1}/2): {str(e)[:120]}")
                if "404" in str(e):
                    break
                time.sleep(3)
    return None


def explain_road(total, score, severity, source="Image"):
    """Takes the numbers app.py already computes and returns a short summary."""
    counts = {s: severity.count(s) for s in set(severity)}
    prompt = (
        f"A pothole detection system analysed a road {source.lower()}. "
        f"Potholes found: {total}. Road condition score: {score} out of 100 "
        f"(higher is better). Severity counts: {counts}. "
        "Write a short road-condition summary in 3 sentences and suggest "
        "a repair priority (High, Medium or Low)."
    )
    return _generate(prompt)