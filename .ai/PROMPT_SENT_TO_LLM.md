# SOFTWARE PROJECT CONTEXT

Generated: 2026-06-28 21:01:15.911629


============================================================
PREVIOUS PROJECT
============================================================

============================================================
PREVIOUS PROJECT CONTEXT
============================================================

# AI Memory Service — Project Context

## 1. Architecture

A **worker-based microservice** orchestrated via Docker Compose, consisting of four containers:

| Service | Role |
|---|---|
| `memory-api` | FastAPI REST API (port 8002→8000) — main entry point |
| `extraction-worker` | Polls conversations, extracts memories via LLM |
| `owui-sync` | Syncs messages from Open WebUI → AMS |
| `context-inject` | Injects retrieved memories back into Open WebUI prompts |

**Data layer**: Qdrant (vector DB) for memory storage and retrieval.  
**LLM layer**: LiteLLM proxy at `http://192.168.20.116:8080/v1` (OpenAI-compatible).  
**Framework**: FastAPI + SQLAlchemy + Pydantic v2.

## 2. What This Software Does

Remembers facts, preferences, and decisions across conversations with Open WebUI. It:
1. **Records** conversations (Phase 1)
2. **Extracts** structured memories from them via LLM (Phase 2)
3. **Stores** memories in Qdrant for semantic retrieval (Phase 3)
4. **Injects** relevant memories into future Open WebUI prompts

## 3. Current Development Progress

All three phases are **implemented**:

- ✅ **Phase 1** — Conversation Recorder (`3d4b392`)
- ✅ **Phase 2** — Extraction Worker (`db4fd4b`)
- ✅ **Phase 3** — Qdrant Integration (`35b4e88`)

Recent stabilization commits:
- `c9174bc` — Fixed circular imports, Pydantic v2 config, tests
- `f80396b` — Added `openai` dependency
- `68dc071` — Fixed LiteLLM port to 8080, improved robustness

## 4. Current Task

**Cleanup and stabilization.** The working tree shows:
- **Removed** 18 legacy build scripts (`buildscripts/b*.sh`) — 923 lines deleted
- **Updated** `compose.yml` (48 lines changed) — likely service config refinements
- **Updated** `docker/Dockerfile` (7 lines changed)
- **Updated** `scripts/inject_context.py` (57 lines changed) — context injection logic
- **Updated** `app/workers/extraction_worker.py` (35 lines changed) — extraction robustness
- **Updated** `app/main.py` (2 lines changed)
- **Updated** `tests/test_conversation_recorder.py` (2 lines changed)
- **Updated** `README.md` (28 lines changed)

No files are staged or committed yet — this is an in-progress cleanup pass.

## 5. Outstanding Bugs

No explicit bug tracker entries, but recent fixes imply these were issues:
- **LiteLLM port mismatch** — was wrong, fixed to 8080
- **Circular imports** — resolved in `c9174bc`
- **Pydantic v2 compatibility** — config updated
- **Test failures** — fixed alongside Pydantic changes

Potential areas to watch:
- `owui-sync` worker — no test file visible
- `context-inject` worker — no test file visible
- Extraction worker robustness — recent changes suggest fragility

## 6. Important Design Decisions

- **LiteLLM as LLM abstraction** — allows swapping models without code changes
- **Qdrant for vector storage** — semantic memory retrieval
- **Worker separation** — each concern (sync, extract, inject) is an independent container
- **Volume mounts for dev** — `./app` mounted into containers for hot-reload
- **Open WebUI filesystem access** — `owui-sync` and `context-inject` mount `/opt/ai/openwebui` directly

## 7. Files That Matter

| File | Why |
|---|---|
| `app/main.py` | FastAPI app entry point |
| `app/workers/extraction_worker.py` | Core memory extraction logic |
| `scripts/inject_context.py` | Memory injection into Open WebUI |
| `scripts/owui_sync.py` | Message sync from Open WebUI |
| `compose.yml` | Full service orchestration |
| `docker/Dockerfile` | Container build |
| `requirements.txt` | Dependencies |
| `tests/test_conversation_recorder.py` | Only test file present |

## 8. What Should Be Worked on Next

1. **Commit the current cleanup** — the working tree has uncommitted changes (buildscript removal, compose/Dockerfile/inject_context updates)
2. **Add tests for extraction worker** — `extraction_worker.py` has no dedicated test
3. **Add tests for context injection** — `inject_context.py` has no dedicated test
4. **Add tests for owui-sync** — `owui_sync.py` has no dedicated test
5. **Error handling & observability** — workers lack visible logging/health-check endpoints
6. **Graceful shutdown** — workers should handle SIGTERM cleanly
7. **Configuration externalization** — hardcoded `LITELLM_URL` and Open WebUI paths should be configurable via env vars

============================================================
PREVIOUS PROJECT STATE
============================================================

# Project State

Generated: 2026-06-28 20:52:14.403929

Branch: master

Changed files
  - README.md
  - app/main.py
  - app/workers/extraction_worker.py
  - compose.yml
  - docker/Dockerfile
  - scripts/inject_context.py
  - tests/test_conversation_recorder.py

============================================================
PREVIOUS SESSION
============================================================

# Session

Generated: 2026-06-28 20:52:14.404098

## Branch
master

## Recent commits

68dc071 Fix LiteLLM port to 8080, improve robustness
f80396b Add openai dependency to requirements
c9174bc Fix circular imports, Pydantic v2 config, and tests
35b4e88 Implement Phase 3: Qdrant Integration
db4fd4b Implement Phase 2: Extraction Worker
3d4b392 Implement Phase 1: Conversation Recorder

## Files changed

- README.md
- app/main.py
- app/workers/extraction_worker.py
- compose.yml
- docker/Dockerfile
- scripts/inject_context.py
- tests/test_conversation_recorder.py

## Repository summary

# AI Memory Service — Project Context

## 1. Architecture

A **worker-based microservice** orchestrated via Docker Compose, consisting of four containers:

| Service | Role |
|---|---|
| `memory-api` | FastAPI REST API (port 8002→8000) — main entry point |
| `extraction-worker` | Polls conversations, extracts memories via LLM |
| `owui-sync` | Syncs messages from Open WebUI → AMS |
| `context-inject` | Injects retrieved memories back into Open WebUI prompts |

**Data layer**: Qdrant (vector DB) for memory storage and retrieval.  
**LLM layer**: LiteLLM proxy at `http://192.168.20.116:8080/v1` (OpenAI-compatible).  
**Framework**: FastAPI + SQLAlchemy + Pydantic v2.

## 2. What This Software Does

Remembers facts, preferences, and decisions across conversations with Open WebUI. It:
1. **Records** conversations (Phase 1)
2. **Extracts** structured memories from them via LLM (Phase 2)
3. **Stores** memories in Qdrant for semantic retrieval (Phase 3)
4. **Injects** relevant memories into future Open WebUI prompts

## 3. Current Development Progress

All three phases are **implemented**:

- ✅ **Phase 1** — Conversation Recorder (`3d4b392`)
- ✅ **Phase 2** — Extraction Worker (`db4fd4b`)
- ✅ **Phase 3** — Qdrant Integration (`35b4e88`)

Recent stabilization commits:
- `c9174bc` — Fixed circular imports, Pydantic v2 config, tests
- `f80396b` — Added `openai` dependency
- `68dc071` — Fixed LiteLLM port to 8080, improved robustness

## 4. Current Task

**Cleanup and stabilization.** The working tree shows:
- **Removed** 18 legacy build scripts (`buildscripts/b*.sh`) — 923 lines deleted
- **Updated** `compose.yml` (48 lines changed) — likely service config refinements
- **Updated** `docker/Dockerfile` (7 lines changed)
- **Updated** `scripts/inject_context.py` (57 lines changed) — context injection logic
- **Updated** `app/workers/extraction_worker.py` (35 lines changed) — extraction robustness
- **Updated** `app/main.py` (2 lines changed)
- **Updated** `tests/test_conversation_recorder.py` (2 lines changed)
- **Updated** `README.md` (28 lines changed)

No files are staged or committed yet — this is an in-progress cleanup pass.

## 5. Outstanding Bugs

No explicit bug tracker entries, but recent fixes imply these were issues:
- **LiteLLM port mismatch** — was wrong, fixed to 8080
- **Circular imports** — resolved in `c9174bc`
- **Pydantic v2 compatibility** — config updated
- **Test failures** — fixed alongside Pydantic changes

Potential areas to watch:
- `owui-sync` worker — no test file visible
- `context-inject` worker — no test file visible
- Extraction worker robustness — recent changes suggest fragility

## 6. Important Design Decisions

- **LiteLLM as LLM abstraction** — allows swapping models without code changes
- **Qdrant for vector storage** — semantic memory retrieval
- **Worker separation** — each concern (sync, extract, inject) is an independent container
- **Volume mounts for dev** — `./app` mounted into containers for hot-reload
- **Open WebUI filesystem access** — `owui-sync` and `context-inject` mount `/opt/ai/openwebui` directly

## 7. Files That Matter

| File | Why |
|---|---|
| `app/main.py` | FastAPI app entry point |
| `app/workers/extraction_worker.py` | Core memory extraction logic |
| `scripts/inject_context.py` | Memory injection into Open WebUI |
| `scripts/owui_sync.py` | Message sync from Open WebUI |
| `compose.yml` | Full service orchestration |
| `docker/Dockerfile` | Container build |
| `requirements.txt` | Dependencies |
| `tests/test_conversation_recorder.py` | Only test file present |

## 8. What Should Be Worked on Next

1. **Commit the current cleanup** — the working tree has uncommitted changes (buildscript removal, compose/Dockerfile/inject_context updates)
2. **Add tests for extraction worker** — `extraction_worker.py` has no dedicated test
3. **Add tests for context injection** — `inject_context.py` has no dedicated test
4. **Add tests for owui-sync** — `owui_sync.py` has no dedicated test
5. **Error handling & observability** — workers lack visible logging/health-check endpoints
6. **Graceful shutdown** — workers should handle SIGTERM cleanly
7. **Configuration externalization** — hardcoded `LITELLM_URL` and Open WebUI paths should be configurable via env vars



============================================================
CURRENT GIT BRANCH
============================================================

master


============================================================
FILES CHANGED
============================================================

README.md
app/main.py
app/workers/extraction_worker.py
compose.yml
docker/Dockerfile
scripts/inject_context.py
tests/test_conversation_recorder.py


============================================================
RECENT COMMITS
============================================================

68dc071 Fix LiteLLM port to 8080, improve robustness
f80396b Add openai dependency to requirements
c9174bc Fix circular imports, Pydantic v2 config, and tests
35b4e88 Implement Phase 3: Qdrant Integration
db4fd4b Implement Phase 2: Extraction Worker
3d4b392 Implement Phase 1: Conversation Recorder


============================================================
CHANGE SUMMARY
============================================================


FILES CHANGED

README.md
app/main.py
app/workers/extraction_worker.py
compose.yml
docker/Dockerfile
scripts/inject_context.py
tests/test_conversation_recorder.py

SUMMARY

README.md                           |  28 ++--
 app/main.py                         |   2 +
 app/workers/extraction_worker.py    |  35 ++++-
 buildscripts/b.sh                   | 292 ------------------------------------
 buildscripts/b10.sh                 |  24 ---
 buildscripts/b11.sh                 |  18 ---
 buildscripts/b12.sh                 |  48 ------
 buildscripts/b13.sh                 |  30 ----
 buildscripts/b14.sh                 |  24 ---
 buildscripts/b15.sh                 |  24 ---
 buildscripts/b16.sh                 |  48 ------
 buildscripts/b17.sh                 |  48 ------
 buildscripts/b2.sh                  |  78 ----------
 buildscripts/b3.sh                  |  73 ---------
 buildscripts/b4.sh                  |  38 -----
 buildscripts/b5.sh                  |  28 ----
 buildscripts/b6.sh                  |  14 --
 buildscripts/b7.sh                  |  38 -----
 buildscripts/b8.sh                  |  18 ---
 buildscripts/b9.sh                  |  30 ----
 compose.yml                         |  48 +++++-
 docker/Dockerfile                   |   7 +-
 scripts/inject_context.py           |  57 ++++---
 tests/test_conversation_recorder.py |   2 +-
 24 files changed, 129 insertions(+), 923 deletions(-)



============================================================
IMPORTANT PROJECT FILES
============================================================

FILE: /opt/ai/projects/memory-service/README.md
------------------------------------------------------------
# AI Memory Service

A service that remembers facts, preferences, and decisions across conversations with Open WebUI.

## Quick Start

```bash
# Start all services
./start_services.sh

# View logs
docker compose logs -f

# Stop all services
docker compose down



FILE: /opt/ai/projects/memory-service/compose.yml
------------------------------------------------------------
services:
  # Main API service
  memory-api:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8002:8000"
    volumes:
      - .:/app
    environment:
      - PYTHONPATH=/app
      - LITELLM_URL=http://192.168.20.116:8080/v1
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    restart: unless-stopped

  # Extraction worker - extracts memories from conversations
  extraction-worker:
    build:
      context: .
      dockerfile: docker/Dockerfile
    volumes:
      - .:/app
    environment:
      - PYTHONPATH=/app
      - LITELLM_URL=http://192.168.20.116:8080/v1
    command: python -m app.workers.extraction_worker
    restart: unless-stopped

  # Sync worker - syncs messages from Open WebUI to AMS
  owui-sync:
    build:
      context: .
      dockerfile: docker/Dockerfile
    volumes:
      - .:/app
      - /opt/ai/openwebui:/opt/ai/openwebui
    environment:
      - PYTHONPATH=/app
    command: python scripts/owui_sync.py
    restart: unless-stopped

  # Context injection worker - injects memories into Open WebUI
  context-inject:
    build:
      context: .
      dockerfile: docker/Dockerfile
    volumes:
      - .:/app
      - /opt/ai/openwebui:/opt/ai/openwebui
    environment:
      - PYTHONPATH=/app
    command: python scripts/inject_context.py
    restart: unless-stopped


FILE: /opt/ai/projects/memory-service/requirements.txt
------------------------------------------------------------
fastapi
uvicorn
sqlalchemy
pydantic
python-dotenv
qdrant-client
openai
requests



============================================================
CHANGED SOURCE FILES
============================================================

FILE: /opt/ai/projects/memory-service/README.md
------------------------------------------------------------
# AI Memory Service

A service that remembers facts, preferences, and decisions across conversations with Open WebUI.

## Quick Start

```bash
# Start all services
./start_services.sh

# View logs
docker compose logs -f

# Stop all services
docker compose down



FILE: /opt/ai/projects/memory-service/app/main.py
------------------------------------------------------------
# /opt/ai/projects/memory-service/app/main.py

Imports
-------
- app.api.conversation_recorder.router
- app.api.enrichment.router
- app.api.retrieval.router
- app.database.session.engine
- app.database.session.init_db
- fastapi.FastAPI

Functions
---------
- health()  [line 16]

FILE: /opt/ai/projects/memory-service/app/workers/extraction_worker.py
------------------------------------------------------------
# /opt/ai/projects/memory-service/app/workers/extraction_worker.py

Imports
-------
- app.database.models.Memory
- app.database.models.Message
- app.database.session.get_db
- app.services.qdrant_service.get_qdrant_client
- app.services.qdrant_service.store_memory
- datetime.datetime
- json
- logging
- os
- requests
- sqlalchemy.orm.Session
- time

Functions
---------
- extract_memories(messages, db)  [line 37]
- get_unprocessed_messages(db, limit)  [line 114]
- run_extraction_loop()  [line 117]

FILE: /opt/ai/projects/memory-service/compose.yml
------------------------------------------------------------
services:
  # Main API service
  memory-api:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8002:8000"
    volumes:
      - .:/app
    environment:
      - PYTHONPATH=/app
      - LITELLM_URL=http://192.168.20.116:8080/v1
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    restart: unless-stopped

  # Extraction worker - extracts memories from conversations
  extraction-worker:
    build:
      context: .
      dockerfile: docker/Dockerfile
    volumes:
      - .:/app
    environment:
      - PYTHONPATH=/app
      - LITELLM_URL=http://192.168.20.116:8080/v1
    command: python -m app.workers.extraction_worker
    restart: unless-stopped

  # Sync worker - syncs messages from Open WebUI to AMS
  owui-sync:
    build:
      context: .
      dockerfile: docker/Dockerfile
    volumes:
      - .:/app
      - /opt/ai/openwebui:/opt/ai/openwebui
    environment:
      - PYTHONPATH=/app
    command: python scripts/owui_sync.py
    restart: unless-stopped

  # Context injection worker - injects memories into Open WebUI
  context-inject:
    build:
      context: .
      dockerfile: docker/Dockerfile
    volumes:
      - .:/app
      - /opt/ai/openwebui:/opt/ai/openwebui
    environment:
      - PYTHONPATH=/app
    command: python scripts/inject_context.py
    restart: unless-stopped


FILE: /opt/ai/projects/memory-service/scripts/inject_context.py
------------------------------------------------------------
# /opt/ai/projects/memory-service/scripts/inject_context.py

Description
-----------
Inject AMS context into Open WebUI conversations.

Imports
-------
- datetime.datetime
- json
- logging
- os
- requests
- sqlite3
- time

Functions
---------
- get_context_from_ams(question)  [line 18]
- inject_into_chat(chat_id, user_id, context_text)  [line 46]
- run_injection_loop()  [line 80]

FILE: /opt/ai/projects/memory-service/tests/test_conversation_recorder.py
------------------------------------------------------------
# /opt/ai/projects/memory-service/tests/test_conversation_recorder.py

Imports
-------
- app.database.models.Base
- app.database.session.SessionLocal
- app.database.session.engine
- app.database.session.get_db
- app.main.app
- fastapi.testclient.TestClient

Functions
---------
- override_get_db()  [line 10]
- test_health()  [line 19]
- test_record_message()  [line 24]
- test_get_history()  [line 41]


============================================================
YOUR TASK
============================================================


You are continuing development of this software project.

The previous project summary describes the project as it existed at the
end of the last coding session.

The Git information and repository analysis describe everything that
has changed since then.

Your job is NOT to redesign the software.

Your job is to understand:

• what this project is

• what changed since the previous session

• the current architecture

• important design decisions

• unfinished work

• bugs

• the next development task

Produce a concise PROJECT_CONTEXT that another coding model can use to
continue development immediately.

Do not include unnecessary prose.

Do not rewrite README files.

Do not restate unchanged code.

Focus on what another developer needs to know to continue coding.
