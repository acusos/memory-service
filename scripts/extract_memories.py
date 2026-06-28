#!/usr/bin/env python3
import json, logging, time, requests
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

AMS_URL = "http://127.0.0.1:8001/api"
LITELLM_URL = "http://192.168.20.116:8080/v1"
LITELLM_MODEL = "Qwopus3.6-27B-Coder-MTP-Q5_K_M"
LITELLM_API_KEY = "sk-1234"
EXTRACT_INTERVAL = 300

EXTRACTION_PROMPT = """Extract only long-term useful information from this conversation. Return valid JSON only.

Extract facts about the user, their environment, projects, tasks, preferences, architecture decisions, and outstanding issues.

Format:
{
  "facts": ["..."],
  "preferences": ["..."],
  "projects": ["..."],
  "tasks": ["..."],
  "architecture": ["..."],
  "decisions": ["..."],
  "issues": ["..."]
}

Only include truly useful long-term information. Return empty arrays if nothing relevant."""

def get_recent_messages(limit=5):
    try:
        resp = requests.get(f"{AMS_URL}/history", timeout=10)
        if resp.status_code == 200:
            messages = resp.json()
            return messages[-limit:] if messages else []
    except Exception as e:
        logger.error(f"Error fetching messages: {e}")
    return []

def extract_and_store(messages):
    if not messages:
        return

    conversation_text = "\n".join(
        [f"[{m.get('role', 'unknown')}] {m.get('content', '')[:500]}" for m in messages]
    )

    payload = {
        "model": LITELLM_MODEL,
        "messages": [
            {"role": "system", "content": EXTRACTION_PROMPT},
            {"role": "user", "content": conversation_text[:4000]}
        ],
        "response_format": {"type": "json_object"}
    }

    try:
        response = requests.post(
            f"{LITELLM_URL}/chat/completions",
            headers={"Authorization": f"Bearer {LITELLM_API_KEY}"},
            json=payload,
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()
            content = result["choices"][0]["message"]["content"]

            try:
                memories = json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse extraction: {content}")
                return

            for category, items in memories.items():
                for item in items:
                    try:
                        requests.post(f"{AMS_URL}/record", json={
                            "conversation_id": "extraction",
                            "role": "memory",
                            "content": f"[{category}] {item}",
                            "model": "extraction",
                            "token_counts": 0,
                            "metadata_": {"category": category, "extracted_text": item}
                        }, timeout=10)
                    except Exception as e:
                        logger.error(f"Error storing memory: {e}")

            logger.info(f"Extracted {sum(len(v) for v in memories.values())} memories")
        else:
            logger.error(f"LiteLLM error: {response.status_code} {response.text}")
    except Exception as e:
        logger.error(f"Extraction error: {e}")

def run_extraction_loop():
    logger.info("Standalone extraction worker starting")
    while True:
        try:
            messages = get_recent_messages()
            if messages:
                extract_and_store(messages)
        except Exception as e:
            logger.error(f"Loop error: {e}")
        time.sleep(EXTRACT_INTERVAL)

if __name__ == "__main__":
    run_extraction_loop()
