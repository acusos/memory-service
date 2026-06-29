#!/bin/bash
# Push a memory directly to AMS without LLM extraction
# Usage: ./scripts/push_memory.sh "Server 192.168.20.112 runs Ollama" [category]
TEXT="$1"
CATEGORY="${2:-facts}"
curl -s -X POST "http://localhost:8002/api/memories/push" \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"$TEXT\", \"category\": \"$CATEGORY\"}" | python3 -m json.tool
