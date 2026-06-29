#!/usr/bin/env python3
import json
import logging
import os
import re
import time
import requests
from datetime import datetime
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.database.models import Message, Memory
from app.services.qdrant_service import get_qdrant_client, store_memory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

LITELLM_URL = os.getenv("LITELLM_URL", "http://192.168.20.116:8080/v1")
LITELLM_MODEL = "Qwopus3.6-27B-Coder-MTP-Q5_K_M"
LITELLM_API_KEY = "sk-1234"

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

def strip_markdown_json(text: str) -> str:
    """Strip markdown code block wrappers from JSON responses."""
    text = text.strip()
    if text.startswith("```"):
        # Remove opening code block
        lines = text.split("\n")
        result_lines = []
        in_block = False
        for line in lines:
            if not in_block and line.strip().startswith("```"):
                in_block = True
                continue
            if in_block and line.strip().startswith("```"):
                in_block = False
                continue
            result_lines.append(line)
        text = "\n".join(result_lines)
    return text.strip()

def extract_memories(messages: list[Message], db: Session):
    if not messages:
        return

    conversation_text = "\n".join(
        [f"[{m.role}] {m.content[:500]}" for m in messages if m.content]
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

            # Strip markdown code block wrappers
            content = strip_markdown_json(content)

            try:
                memories = json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse extraction result: {content}")
                return

            # Save to SQL database first
            db_memories = []
            for category, items in memories.items():
                for item in items:
                    db_memory = Memory(
                        category=category,
                        text=item,
                        confidence="medium",
                        source_ref=str(messages[0].id),
                        extracted_at=datetime.utcnow(),
                        metadata_={"conversation_id": messages[0].conversation_id}
                    )
                    db.add(db_memory)
                    db_memories.append(db_memory)

            db.commit()

            # Store in Qdrant for semantic search
            try:
                qdrant_client = get_qdrant_client()
                for db_memory in db_memories:
                    db.refresh(db_memory)
                    if db_memory.id:
                        store_memory(
                            client=qdrant_client,
                            memory_id=db_memory.id,
                            text=db_memory.text,
                            metadata={
                                "category": db_memory.category,
                                "conversation_id": messages[0].conversation_id,
                                "confidence": db_memory.confidence
                            }
                        )
            except Exception as e:
                logger.error(f"Failed to store memories in Qdrant: {e}")

            logger.info(f"Extracted {len(db_memories)} memories")

            # Mark messages as processed
            for m in messages:
                m.processed = 1
            db.commit()
        else:
            logger.error(f"LiteLLM error: {response.status_code} {response.text}")
    except Exception as e:
        logger.error(f"Extraction error: {e}")

def get_unprocessed_messages(db: Session, limit: int = 20):
    return db.query(Message).order_by(Message.id.desc()).limit(limit).all()

def run_extraction_loop():
    logger.info("Extraction worker starting")
    db = next(get_db())
    while True:
        try:
            messages = get_unprocessed_messages(db)
            if messages:
                extract_memories(messages, db)
        except Exception as e:
            logger.error(f"Error in extraction loop: {e}")
        time.sleep(600)

if __name__ == "__main__":
    run_extraction_loop()
