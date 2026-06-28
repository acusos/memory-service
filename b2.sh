mkdir -p app/workers

cat << 'EOF' > app/workers/extraction_worker.py
import logging
import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.database.models import Message, Conversation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """Extract long-term useful information from the conversation.
Return only valid JSON with this structure:
{
  "projects": [...],
  "tasks": [...],
  "architecture": [...],
  "facts": [...],
  "preferences": [...],
  "outstanding_issues": [...]
}
Only include items that are truly useful for long-term context. Return empty arrays if nothing relevant."""

def get_unprocessed_messages(db: Session):
    """Get messages not yet processed by the extraction worker."""
    cutoff = datetime.utcnow() - timedelta(minutes=5)
    return db.query(Message).filter(
        Message.timestamp >= cutoff
    ).all()

def process_conversations(db: Session):
    """Process new conversations and extract memories."""
    messages = get_unprocessed_messages(db)
    if not messages:
        logger.info("No new messages to process")
        return

    for message in messages:
        try:
            extract_memories(message, db)
        except Exception as e:
            logger.error(f"Error processing message {message.id}: {e}")

def extract_memories(message: Message, db: Session):
    """Call LiteLLM to extract memories from a message."""
    logger.info(f"Extracting memories from message {message.id}")

    # TODO: Integrate LiteLLM call
    # For now, return empty extraction
    memories = {
        "projects": [],
        "tasks": [],
        "architecture": [],
        "facts": [],
        "preferences": [],
        "outstanding_issues": []
    }

    # TODO: Store extracted memories in database

def run_extraction_loop():
    """Run the extraction worker in a loop."""
    logger.info("Extraction worker starting")
    db = next(get_db())
    while True:
        try:
            process_conversations(db)
        except Exception as e:
            logger.error(f"Error in extraction loop: {e}")
        import time
        time.sleep(300)  # Every 5 minutes

if __name__ == "__main__":
    run_extraction_loop()
EOF

