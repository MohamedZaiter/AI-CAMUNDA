import pytest
import sys
import os
from unittest.mock import MagicMock, patch

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from groq_client import GroqClient
from utils.knowledge_manager import KnowledgeManager

@pytest.fixture
def mock_groq():
    with patch('groq_client.Groq') as mock:
        yield mock

def test_knowledge_manager_load():
    # Create a temp KB dir or use the existing one if it has data
    kb_manager = KnowledgeManager(kb_directory="knowledge_base")
    assert len(kb_manager.kb_data["security"]) > 0
    assert len(kb_manager.kb_data["telecom"]) > 0
    assert len(kb_manager.kb_data["it"]) > 0

def test_knowledge_manager_search():
    kb_manager = KnowledgeManager(kb_directory="knowledge_base")
    # Search for VPN in security
    results = kb_manager.search("security", ["vpn"])
    assert len(results) > 0
    assert any("VPN" in r["title"] for r in results)

@patch('groq_client.Groq')
def test_groq_classify(mock_groq_class):
    # Setup mock response
    mock_client = MagicMock()
    mock_groq_class.return_value = mock_client
    
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content='{"category": "security", "priority": "high", "urgency": 4, "confidence": 0.9}'))]
    mock_client.chat.completions.create.return_value = mock_response
    
    client = GroqClient(api_key="test_key")
    result = client.classify_ticket("My account is locked", "Lockout issue")
    
    assert result["category"] == "security"
    assert result["priority"] == "high"

def test_knowledge_manager_add_entry():
    kb_manager = KnowledgeManager(kb_directory="knowledge_base")
    new_entry = {
        "id": "TEST-001",
        "title": "Test Issue",
        "category": "it",
        "keywords": ["test"],
        "problem": "test problem",
        "solution": "test solution"
    }
    
    # We won't actually write to file in a unit test usually, but for this project we can
    success = kb_manager.add_entry("it", new_entry)
    assert success is True
    assert kb_manager.get_by_id("TEST-001") is not None
