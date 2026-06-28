#!/usr/bin/env python3
"""Sync Open WebUI messages to AMS."""
import sqlite3, requests, json, time, logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OWUI_DB = "/opt/ai/openwebui/webui.db"
AMS_URL = "http://memory-api:8000/api"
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
        except Exception as e:
            logger.error(f"Loop error: {e}")
        time.sleep(SYNC_INTERVAL)
