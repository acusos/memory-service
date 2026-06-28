#!/usr/bin/env python3
"""Sync Open WebUI messages to AMS and push memories to OWUI."""
import sqlite3
import requests
import json
import time
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OWUI_DB = "/opt/ai/openwebui/webui.db"
AMS_URL = "http://memory-api:8000/api"
OWUI_URL = os.getenv("OWUI_URL", "http://open-webui:8080/api/v1")
OWUI_TOKEN = os.getenv("OWUI_TOKEN", "")
SYNC_INTERVAL = 15

def get_new_messages(after_created=0):
    try:
        conn = sqlite3.connect(OWUI_DB)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("""
            SELECT m.id, m.chat_id, m.user_id, m.role, m.content,
                   m.model_id, m.created_at
            FROM chat_message m
            WHERE m.created_at > ?
            ORDER BY m.created_at ASC LIMIT 100
        """, (after_created,))
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"DB error: {e}")
        return []

def record(msg):
    try:
        content = msg["content"]
        if isinstance(content, str):
            if content.startswith('"') or content.startswith('{'):
                try:
                    parsed = json.loads(content)
                    if isinstance(parsed, list):
                        content = " ".join([c.get("text", "") for c in parsed if c.get("type") == "text"])
                    else:
                        content = str(parsed)
                except:
                    pass

        requests.post(f"{AMS_URL}/record", json={
            "conversation_id": str(msg.get("chat_id") or "unknown"),
            "role": str(msg.get("role", "user")),
            "content": str(content)[:10000],
            "model": str(msg.get("model_id") or "unknown"),
            "token_counts": 0,
            "metadata_": {"owui_id": str(msg["id"])}
        }, timeout=10)
        return msg["created_at"]
    except Exception as e:
        logger.error(f"AMS error: {e}")
        return msg["created_at"]

def push_memories_to_owui(user_id):
    """Push extracted memories from AMS to Open WebUI memory system."""
    try:
        # Get memories from AMS
        resp = requests.get(f"{AMS_URL}/context", params={"project": "memory-service"}, timeout=10)
        if resp.status_code != 200:
            return

        context = resp.json()
        memories = []
        
        for mem in context.get("relevant_memories", []):
            if isinstance(mem, dict) and "text" in mem:
                memories.append(mem["text"])
        
        for task in context.get("outstanding_tasks", []):
            memories.append(f"[TASK] {task}")
        
        for note in context.get("architecture", []):
            memories.append(f"[ARCH] {note}")
        
        for dec in context.get("known_decisions", []):
            memories.append(f"[DECISION] {dec}")

        # Push each memory to OWUI
        headers = {}
        if OWUI_TOKEN:
            headers["Authorization"] = f"Bearer {OWUI_TOKEN}"

        for mem_text in memories:
            try:
                form_data = {
                    "content": mem_text,
                    "user_id": str(user_id)
                }
                requests.post(f"{OWUI_URL}/memories/add", data=form_data, headers=headers, timeout=10)
                logger.info(f"Pushed memory to OWUI: {mem_text[:80]}")
            except Exception as e:
                logger.error(f"Failed to push memory to OWUI: {e}")

    except Exception as e:
        logger.error(f"Memory sync error: {e}")

if __name__ == "__main__":
    logger.info("Starting OWUI->AMS sync")
    last_time = 0
    while True:
        try:
            msgs = get_new_messages(last_time)
            for msg in msgs:
                last_time = record(msg)
            if msgs:
                logger.info(f"Synced {len(msgs)} msgs, last_time={last_time}")
                # Push memories for each unique user
                user_ids = set(msg.get("user_id", "unknown") for msg in msgs)
                for uid in user_ids:
                    push_memories_to_owui(uid)
        except Exception as e:
            logger.error(f"Loop error: {e}")
        time.sleep(SYNC_INTERVAL)
