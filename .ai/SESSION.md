# Session

Generated: 2026-06-28 21:01:38.524267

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

Worker-based microservice orchestrated via Docker Compose with four containers:

| Service | Role |
|---|---|
| `memory-api` | FastAPI REST API (port 8002→8000) — main entry point |
| `extraction-worker` | Polls conversations, extracts memories via LLM |
| `owui-sync` | Syncs messages from Open WebUI → AMS |
| `context-inject` | Injects retrieved memories back into Open WebUI prompts |

**Data layer**: Qdrant (vector DB) for memory storage and retrieval.  
**LLM layer**: LiteLLM proxy at `http://192.168.20.116:8080/v1` (OpenAI-compatible).  
**Framework**: FastAPI + SQLAlchemy + Pydantic v2.

## 2. Current Project Status

All three phases are **implemented**:

- ✅ **Phase 1** — Conversation Recorder (`3d4b392`)
- ✅ **Phase 2** — Extraction Worker (`db4fd4b`)
- ✅ **Phase 3** — Qdrant Integration (`35b4e88`)

Recent stabilization commits:
- `c9174bc` — Fixed circular imports, Pydantic v2 config, tests
- `f80396b` — Added `openai` dependency
- `68dc071` — Fixed LiteLLM port to 8080, improved robustness

## 3. Recent Work

**Cleanup and stabilization pass** (uncommitted):
- **Removed** 18 legacy build scripts (`buildscripts/b*.sh`) — 923 lines deleted
- **Updated** `compose.yml` (48 lines changed) — service config refinements
- **Updated** `docker/Dockerfile` (7 lines changed)
- **Updated** `scripts/inject_context.py` (57 lines changed) — context injection logic
- **Updated** `app/workers/extraction_worker.py` (35 lines changed) — extraction robustness
- **Updated** `app/main.py` (2 lines changed)
- **Updated** `tests/test_conversation_recorder.py` (2 lines changed)
- **Updated** `README.md` (28 lines changed)

## 4. Current Task

**Commit the cleanup pass.** The working tree has uncommitted changes across 8 files (buildscript removal, compose/Dockerfile/inject_context updates). No files are staged or committed yet.

## 5. Outstanding Bugs

No explicit bug tracker entries. Recent fixes imply these were issues:
- **LiteLLM port mismatch** — fixed to 8080
- **Circular imports** — resolved in `c9174bc`
- **Pydantic v2 compatibility** — config updated
- **Test failures** — fixed alongside Pydantic changes

**Areas to watch**:
- `owui-sync` worker — no test file
- `context-inject` worker — no test file
- Extraction worker robustness — recent changes suggest fragility

## 6. Important Files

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

## 7. Development Rules

- **LiteLLM as LLM abstraction** — allows swapping models without code changes
- **Qdrant for vector storage** — semantic memory retrieval
- **Worker separation** — each concern (sync, extract, inject) is an independent container
- **Volume mounts for dev** — `./app` mounted into containers for hot-reload
- **Open WebUI filesystem access** — `owui-sync` and `context-inject` mount `/opt/ai/openwebui` directly

## 8. Next Coding Task

1. **Commit the current cleanup** — the working tree has uncommitted changes (buildscript removal, compose/Dockerfile/inject_context updates)
2. **Add tests for extraction worker** — `extraction_worker.py` has no dedicated test
3. **Add tests for context injection** — `inject_context.py` has no dedicated test
4. **Add tests for owui-sync** — `owui_sync.py` has no dedicated test
5. **Error handling & observability** — workers lack visible logging/health-check endpoints
6. **Graceful shutdown** — workers should handle SIGTERM cleanly
7. **Configuration externalization** — hardcoded `LITELLM_URL` and Open WebUI paths should be configurable via env vars