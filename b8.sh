cat << 'EOF' > app/main.py
from fastapi import FastAPI
from app.api.conversation_recorder import router as conversation_router
from app.api.retrieval import router as retrieval_router
from app.database.session import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Memory Service", version="1.0")

app.include_router(conversation_router, prefix="/api", tags=["conversation"])
app.include_router(retrieval_router, prefix="/api", tags=["retrieval"])

@app.get("/health")
def health():
    return {"status": "ok"}
EOF

