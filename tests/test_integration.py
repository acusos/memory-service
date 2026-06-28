"""Integration tests for the memory service."""
import pytest
import requests
import time
import json

BASE_URL = "http://127.0.0.1:8001"

class TestHealthCheck:
    """Test that services are running."""
    
    def test_health_endpoint(self):
        """Test that the health endpoint is responding."""
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            assert response.status_code == 200
            assert response.json()["status"] == "ok"
        except requests.ConnectionError:
            pytest.skip("Service not running")

class TestMessageRecording:
    """Test recording messages."""
    
    def test_record_message(self):
        """Test recording a message."""
        try:
            payload = {
                "conversation_id": "test_convo",
                "role": "user",
                "content": "My name is John and I work at Acme Corp",
                "model": "test-model",
                "token_counts": 10,
                "metadata_": {"source": "integration_test"}
            }
            
            response = requests.post(f"{BASE_URL}/api/record", json=payload, timeout=10)
            assert response.status_code == 200
            data = response.json()
            assert data["conversation_id"] == "test_convo"
        except requests.ConnectionError:
            pytest.skip("Service not running")
    
    def test_get_history(self):
        """Test getting conversation history."""
        try:
            response = requests.get(f"{BASE_URL}/api/history", timeout=10)
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
        except requests.ConnectionError:
            pytest.skip("Service not running")

class TestContextRetrieval:
    """Test retrieving context."""
    
    def test_get_context(self):
        """Test getting context."""
        try:
            response = requests.get(
                f"{BASE_URL}/api/context",
                params={"question": "What is my name?"},
                timeout=10
            )
            assert response.status_code == 200
            data = response.json()
            assert "relevant_memories" in data
            assert "recent_work" in data
        except requests.ConnectionError:
            pytest.skip("Service not running")
