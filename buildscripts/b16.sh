cat << 'EOF' > tests/test_conversation_recorder.py
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import SessionLocal, engine
from app.database.models import Base

Base.metadata.create_all(bind=engine)

client = TestClient(app)

def override_get_db():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[app.router.routes[1].endpoint.__globals__['get_db']] = override_get_db

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_record_message():
    response = client.post(
        "/api/record",
        json={
            "conversation_id": 1,
            "role": "user",
            "content": "Hello!",
            "model": "llama.cpp",
            "token_counts": 5,
            "metadata_": {}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "user"
    assert data["content"] == "Hello!"

def test_get_history():
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
EOF

