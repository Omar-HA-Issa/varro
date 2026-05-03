import json
import ollama

MODEL = "llama3.1:8b"

_SYSTEM = """\
You are an intent extractor for a home robot. Extract the user's intent and return ONLY valid JSON with no other text.

Rules:
- Finding an object: {"action": "find", "object": "<name>"}
- Updating an object's location: {"action": "update", "object": "<name>", "place": "<room>"}
- Anything else: {"action": "unknown"}

Normalise object and place names to title case (e.g. "cup" -> "Cup", "kitchen" -> "Kitchen").
"""


def extract_intent(text: str, known_objects: list[str] | None = None) -> dict:
    system = _SYSTEM
    if known_objects:
        system += f"\nKnown objects: {', '.join(known_objects)}"

    try:
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
            format="json",
        )
        return json.loads(response["message"]["content"])
    except Exception:
        return {"action": "unknown"}
