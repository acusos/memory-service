from fastapi import FastAPI
from app.api.conversation_recorder import router as conversation_router
from app.api.retrieval import router as retrieval_router
from app.api.enrichment import router as enrichment_router
from app.database.session import engine, init_db

init_db()

app = FastAPI(title="AI Memory Service", version="1.0")

app.include_router(conversation_router, prefix="/api", tags=["conversation"])
app.include_router(retrieval_router, prefix="/api", tags=["retrieval"])
app.include_router(enrichment_router, prefix="/api", tags=["enrichment"])

@app.get("/health")
def health():
    return {"status": "ok"}
