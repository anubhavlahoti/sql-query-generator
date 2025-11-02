"""
Test fixtures and configuration
Shared fixtures for all tests
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app
from services.perplexity_service import PerplexityService


@pytest.fixture
def test_client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def sample_schema():
    """Sample database schema for testing"""
    return """
Table: users
- user_id (INT, PRIMARY KEY)
- username (VARCHAR)
- email (VARCHAR)
- created_at (TIMESTAMP)

Table: orders
- order_id (INT, PRIMARY KEY)
- user_id (INT, FOREIGN KEY -> users.user_id)
- total_amount (DECIMAL)
- order_date (TIMESTAMP)
- status (VARCHAR)
"""


@pytest.fixture
def sample_question():
    """Sample question for testing"""
    return "Show me the top 5 users who spent the most money"


@pytest.fixture
def sample_sql_response():
    """Sample SQL query response"""
    return {
        "response_type": "sql_query",
        "sql_query": "SELECT u.username, SUM(o.total_amount) as total_spent FROM users u JOIN orders o ON u.user_id = o.user_id GROUP BY u.user_id, u.username ORDER BY total_spent DESC LIMIT 5;",
        "explanation": "This query joins users and orders tables, calculates total spending per user, and returns top 5.",
        "confidence_score": 0.95
    }


@pytest.fixture
def sample_clarification_response():
    """Sample clarification response"""
    return {
        "response_type": "clarification",
        "message": "I need some clarifications to generate the SQL query",
        "clarifications": [
            {
                "question_id": "q1",
                "question_text": "What time period should we consider?",
                "options": ["Last 30 days", "Last 90 days", "All time"],
                "is_required": True
            }
        ]
    }


@pytest.fixture
def mock_perplexity_service():
    """Mock Perplexity service for testing"""
    with patch('services.perplexity_service.PerplexityService') as mock:
        yield mock


@pytest.fixture
def invalid_schema():
    """Invalid schema for negative testing"""
    return "This is not a valid schema format"


@pytest.fixture
def dangerous_question():
    """Question with dangerous SQL patterns"""
    return "Show all users; DROP TABLE users; --"


@pytest.fixture
def empty_inputs():
    """Empty inputs for validation testing"""
    return {
        "database_schema": "",
        "question": "",
        "context": None
    }
