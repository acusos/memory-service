#!/usr/bin/env python3
"""Inject AMS context into Open WebUI conversations."""
import os
import sqlite3
import requests
import json
import time
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OWUI_DB = "/opt/ai/openwebui/webui.db"
AMS_URL = os.getenv("AMS_URL", "http://memory-api:8000/api")
INJECT_INTERVAL = 60

def get_context_from_ams(question=""):
    """Get extracted memories from AMS using the context endpoint."""
    try:
        params = {}
        if question:
            params["question"] = question

        resp = requests.get(f"{AMS_URL}/context", params=params, timeout=10)
        if resp.status_code == 200:
            context = resp.json()
            context_parts = []

            if context.get("relevant_memories"):
                for mem in context["relevant_memories"][:5]:
                    if isinstance(mem, dict) and "text" in mem:
                        context_parts.append(mem["text"])
                    else:
                        context_parts.append(str(mem))

            if context.get("outstanding_tasks"):
                for task in context["outstanding_tasks"][:3]:
                    context_parts.append(f"[TASK] {task}")

            return "\n".join(context_parts)
    except Exception as e:
        logger.error(f"Error getting context: {e}")
    return ""

def inject_into_chat(chat_id, user_id, context_text):
    """Add context as a system message to a chat."""
    if not context_text:
        return

    try:
        conn = sqlite3.connect(OWUI_DB)
        c = conn.cursor()

        # Check if context already exists for this chat
        c.execute("""
            SELECT id FROM chat_message
            WHERE chat_id = ? AND role = 'system' AND content LIKE '%AMS_CONTEXT%'
        """, (chat_id,))

        if c.fetchone():
            conn.close()
            return  # Already injected

        # Add system message with context
        message_id = f"{chat_id}-ams-context"
        content = json.dumps({"text": f"[AMS_CONTEXT]\n{context_text}\n[/AMS_CONTEXT]"})

        c.execute("""
            INSERT INTO chat_message (id, chat_id, user_id, role, content)
            VALUES (?, ?, ?, 'system', ?)
        """, (message_id, chat_id, user_id, content))

        conn.commit()
        conn.close()
        logger.info(f"Injected context into chat {chat_id}")
    except Exception as e:
        logger.error(f"Error injecting context: {e}")

def run_injection_loop():
    """Check for new chats and inject context."""
    logger.info("Context injection worker starting")
    last_injected = 0

    while True:
        try:
            context = get_context_from_ams("relevant memories")

            if context:
                conn = sqlite3.connect(OWUI_DB)
                conn.row_factory = sqlite3.Row
                c = conn.cursor()
                c.execute("SELECT id, user_id FROM chat WHERE id NOT LIKE '%ams-injected%' ORDER BY id DESC LIMIT 10")
                chats = [dict(r) for r in c.fetchall()]
                conn.close()

                for chat in chats:
                    inject_into_chat(chat["id"], chat["user_id"], context)
        except Exception as e:
            logger.error(f"Injection loop error: {e}")

        time.sleep(INJECT_INTERVAL)

if __name__ == "__main__":
    run_injection_loop()
