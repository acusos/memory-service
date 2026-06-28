#!/usr/bin/env bash

set -euo pipefail

mkdir -p .ai

cat > .ai/NEXT_CHAT_PROMPT.md <<'EOF'
# CONTINUE THIS PROJECT

You are continuing work on an existing software project.

The information below is authoritative.

Do NOT rediscover information already listed.

Do NOT re-investigate solved problems.

Read the repository before making changes.

============================================================

AT THE END OF EVERY CODING SESSION YOU MUST UPDATE THIS FILE.

It must always contain:

1. Project objective.

2. Current architecture.

3. Infrastructure.
   • servers
   • ports
   • URLs
   • docker containers
   • APIs
   • model endpoints

4. Decisions made.

5. Problems solved.

6. Problems NOT solved.

7. Failed investigations that should NOT be repeated.

8. Files changed today and WHY they changed.

9. Current task.

10. EXACT next task.

11. Anything another engineer would need before writing code.

Keep this document under 1500 words.

Everything below this line should be rewritten at the end of every coding session.

============================================================

PASTE TODAY'S HANDOFF HERE

EOF

echo
echo "Created:"
echo
echo "    .ai/NEXT_CHAT_PROMPT.md"
echo
echo "Open it."
echo
echo "Paste it into your CURRENT llama-ui chat."
echo
echo "Tell the model:"
echo
echo "Update this file with today's completed work only."
echo
