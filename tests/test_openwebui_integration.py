import pytest
from unittest.mock import Mock, patch

from app.integration.openwebui import enrich_prompt

class TestEnrichPrompt:
    """Test enrich_prompt function."""
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_no_context(self, mock_get_context, mock_db):
        """Test enriching prompt when no context is found."""
        mock_get_context.return_value = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "What is Python?"
        result = enrich_prompt(prompt, db=mock_db)
        
        # Should return original prompt unchanged
        assert result == prompt
        mock_get_context.assert_called_once()
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_memories(self, mock_get_context, mock_db):
        """Test enriching prompt with relevant memories."""
        mock_get_context.return_value = {
            "relevant_memories": [
                {"text": "User prefers Python"},
                {"text": "User has been coding for 5 years"},
                {"text": "User works with Django"},
                {"text": "User likes clean code"}
            ],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "What is Python?"
        result = enrich_prompt(prompt, db=mock_db)
        
        assert "--- Relevant Context ---" in result
        assert "Memories:" in result
        assert "User prefers Python" in result
        assert prompt in result
        
        # Should only include first 3 memories
        assert "User likes clean code" not in result
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_tasks(self, mock_get_context, mock_db):
        """Test enriching prompt with outstanding tasks."""
        mock_get_context.return_value = {
            "relevant_memories": [],
            "outstanding_tasks": [
                "Review pull request #123",
                "Update documentation",
                "Fix bug in auth module",
                "Write unit tests",
                "Deploy to staging",
                "Code review"
            ],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "What should I work on?"
        result = enrich_prompt(prompt, db=mock_db)
        
        assert "Tasks:" in result
        assert "Review pull request #123" in result
        
        # Should only include first 5 tasks
        assert "Code review" not in result
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_architecture(self, mock_get_context, mock_db):
        """Test enriching prompt with architecture details."""
        mock_get_context.return_value = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [
                "Microservices architecture",
                "RESTful API",
                "PostgreSQL database",
                "Redis for caching",
                "Docker containerized",
                "Kubernetes orchestrated"
            ],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "How is our system architected?"
        result = enrich_prompt(prompt, db=mock_db)
        
        assert "Architecture:" in result
        assert "Microservices architecture" in result
        
        # Should only include first 5 items
        assert "Kubernetes orchestrated" not in result
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_decisions(self, mock_get_context, mock_db):
        """Test enriching prompt with known decisions."""
        mock_get_context.return_value = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": [
                "Chose PostgreSQL over MySQL",
                "Using JWT for authentication",
                "Adopted CI/CD pipeline",
                "Selected React for frontend",
                "Using AWS for hosting",
                "Chose TypeScript over JavaScript"
            ]
        }
        
        prompt = "What tech decisions have we made?"
        result = enrich_prompt(prompt, db=mock_db)
        
        assert "Decisions:" in result
        assert "Chose PostgreSQL over MySQL" in result
        
        # Should only include first 5 items
        assert "Chose TypeScript over JavaScript" not in result
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_all_context_types(self, mock_get_context, mock_db):
        """Test enriching prompt with all types of context."""
        mock_get_context.return_value = {
            "relevant_memories": [{"text": "User loves Python"}],
            "outstanding_tasks": ["Task 1"],
            "architecture": ["Arch 1"],
            "recent_work": [],
            "known_decisions": ["Decision 1"]
        }
        
        prompt = "Tell me about our project"
        result = enrich_prompt(prompt, db=mock_db)
        
        assert "Memories:" in result
        assert "Tasks:" in result
        assert "Architecture:" in result
        assert "Decisions:" in result
        assert prompt in result
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_conversation_id(self, mock_get_context, mock_db):
        """Test enriching prompt with conversation ID."""
        mock_get_context.return_value = {
            "relevant_memories": [{"text": "Previous context"}],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "Continue our conversation"
        result = enrich_prompt(prompt, conversation_id=123, db=mock_db)
        
        # Verify get_context was called with conversation_id
        mock_get_context.assert_called_once()
        call_kwargs = mock_get_context.call_args.kwargs
        assert call_kwargs["conversation_id"] == 123
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_with_project(self, mock_get_context, mock_db):
        """Test enriching prompt with project parameter."""
        mock_get_context.return_value = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "Project question"
        result = enrich_prompt(prompt, project="myproject", db=mock_db)
        
        mock_get_context.assert_called_once()
        call_kwargs = mock_get_context.call_args.kwargs
        assert call_kwargs["project"] == "myproject"
    
    @patch('app.integration.openwebui.get_context')
    def test_enrich_prompt_context_order(self, mock_get_context, mock_db):
        """Test that context appears before the prompt."""
        mock_get_context.return_value = {
            "relevant_memories": [{"text": "Memory 1"}],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        
        prompt = "My question"
        result = enrich_prompt(prompt, db=mock_db)
        
        # Context should come before the prompt
        assert result.index("--- Relevant Context ---") < result.index(prompt)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
