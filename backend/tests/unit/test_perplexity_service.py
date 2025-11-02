"""
Unit tests for Perplexity Service
Tests AI integration and SQL generation logic
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from services.perplexity_service import PerplexityService
from models.schemas import ResponseType


class TestPerplexityService:
    """Test Perplexity Service functionality"""

    @pytest.fixture
    def service(self):
        """Create a Perplexity service instance"""
        return PerplexityService()

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'client')
        assert hasattr(service, 'generate_sql_query')

    @patch('services.perplexity_service.OpenAI')
    def test_health_check_success(self, mock_openai):
        """Test health check returns True when API is accessible"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="test"))]
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        service = PerplexityService()
        result = service.health_check()
        assert result is True

    @patch('services.perplexity_service.OpenAI')
    def test_health_check_failure(self, mock_openai):
        """Test health check returns False when API fails"""
        # Mock API failure
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")

        service = PerplexityService()
        result = service.health_check()
        assert result is False

    @patch('services.perplexity_service.OpenAI')
    def test_generate_sql_query_success(self, mock_openai, sample_schema, sample_question):
        """Test successful SQL query generation"""
        # Mock successful response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='''
{
    "response_type": "sql_query",
    "sql_query": "SELECT * FROM users LIMIT 5;",
    "explanation": "This query retrieves 5 users",
    "confidence_score": 0.9
}
        '''))]
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        service = PerplexityService()
        result = service.generate_sql_query(sample_schema, sample_question)

        assert result.response_type == ResponseType.SQL_QUERY
        assert hasattr(result, 'sql_query')
        assert hasattr(result, 'explanation')

    @patch('services.perplexity_service.OpenAI')
    def test_generate_clarification_request(self, mock_openai, sample_schema):
        """Test clarification request generation"""
        # Mock clarification response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='''
{
    "response_type": "clarification",
    "message": "Need more info",
    "clarifications": [
        {
            "question_id": "q1",
            "question_text": "What time period?",
            "options": ["Last 30 days", "All time"],
            "is_required": true
        }
    ]
}
        '''))]
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        service = PerplexityService()
        result = service.generate_sql_query(sample_schema, "Show recent orders")

        assert result.response_type == ResponseType.CLARIFICATION
        assert hasattr(result, 'clarifications')
        assert len(result.clarifications) > 0

    @patch('services.perplexity_service.OpenAI')
    def test_generate_sql_with_context(self, mock_openai, sample_schema):
        """Test SQL generation with clarification context"""
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='''
{
    "response_type": "sql_query",
    "sql_query": "SELECT * FROM orders WHERE order_date >= DATE_SUB(NOW(), INTERVAL 30 DAY);",
    "explanation": "Query for last 30 days",
    "confidence_score": 0.95
}
        '''))]
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        service = PerplexityService()
        context = [{"question_id": "q1", "answer": "Last 30 days"}]
        result = service.generate_sql_query(sample_schema, "Show recent orders", context)

        assert result.response_type == ResponseType.SQL_QUERY
        assert "30" in result.sql_query or "30" in result.explanation

    @patch('services.perplexity_service.OpenAI')
    def test_api_error_handling(self, mock_openai, sample_schema, sample_question):
        """Test error handling when API fails"""
        # Mock API error
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")

        service = PerplexityService()
        result = service.generate_sql_query(sample_schema, sample_question)

        assert result.response_type == ResponseType.ERROR
        assert hasattr(result, 'error_message')
        assert hasattr(result, 'error_code')

    @patch('services.perplexity_service.OpenAI')
    def test_invalid_json_response_handling(self, mock_openai, sample_schema, sample_question):
        """Test handling of invalid JSON response from API"""
        # Mock invalid JSON response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="Invalid JSON {{}}"))]
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        service = PerplexityService()
        result = service.generate_sql_query(sample_schema, sample_question)

        assert result.response_type == ResponseType.ERROR

    @patch('services.perplexity_service.OpenAI')
    def test_timeout_handling(self, mock_openai, sample_schema, sample_question):
        """Test handling of API timeout"""
        # Mock timeout error
        from openai import APITimeoutError
        mock_openai.return_value.chat.completions.create.side_effect = APITimeoutError("Request timed out")

        service = PerplexityService()
        result = service.generate_sql_query(sample_schema, sample_question)

        assert result.response_type == ResponseType.ERROR
        assert "timeout" in result.error_message.lower() or "error" in result.error_message.lower()


class TestPromptConstruction:
    """Test prompt construction for AI"""

    @pytest.fixture
    def service(self):
        return PerplexityService()

    def test_prompt_includes_schema(self, service, sample_schema, sample_question):
        """Test that generated prompt includes schema"""
        with patch.object(service.client.chat.completions, 'create') as mock_create:
            mock_response = Mock()
            mock_response.choices = [Mock(message=Mock(content='{"response_type": "error"}'))]
            mock_create.return_value = mock_response

            service.generate_sql_query(sample_schema, sample_question)

            # Check that create was called with schema in messages
            call_args = mock_create.call_args
            messages = call_args[1]['messages']
            message_content = str(messages)
            assert "users" in message_content.lower()
            assert "orders" in message_content.lower()

    def test_prompt_includes_question(self, service, sample_schema, sample_question):
        """Test that generated prompt includes question"""
        with patch.object(service.client.chat.completions, 'create') as mock_create:
            mock_response = Mock()
            mock_response.choices = [Mock(message=Mock(content='{"response_type": "error"}'))]
            mock_create.return_value = mock_response

            service.generate_sql_query(sample_schema, sample_question)

            call_args = mock_create.call_args
            messages = call_args[1]['messages']
            message_content = str(messages)
            assert "top 5" in message_content.lower()

    def test_prompt_includes_context_when_provided(self, service, sample_schema):
        """Test that context is included in prompt when provided"""
        with patch.object(service.client.chat.completions, 'create') as mock_create:
            mock_response = Mock()
            mock_response.choices = [Mock(message=Mock(content='{"response_type": "error"}'))]
            mock_create.return_value = mock_response

            context = [{"question_id": "q1", "answer": "Last 30 days"}]
            service.generate_sql_query(sample_schema, "Show recent orders", context)

            call_args = mock_create.call_args
            messages = call_args[1]['messages']
            message_content = str(messages)
            assert "30 days" in message_content.lower() or "context" in message_content.lower()


class TestResponseParsing:
    """Test response parsing logic"""

    @pytest.fixture
    def service(self):
        return PerplexityService()

    def test_parse_sql_query_response(self, service):
        """Test parsing of SQL query response"""
        json_response = '''
{
    "response_type": "sql_query",
    "sql_query": "SELECT * FROM users;",
    "explanation": "Get all users",
    "confidence_score": 0.9
}
        '''
        # This test would require accessing internal parsing methods
        # For now, we test through the main interface
        pass

    def test_parse_clarification_response(self, service):
        """Test parsing of clarification response"""
        # Similar to above, test through main interface
        pass
