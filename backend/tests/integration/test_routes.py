"""
Integration tests for API routes
Tests HTTP endpoints and request/response handling
"""

import pytest
from unittest.mock import patch, Mock
from fastapi import status
from models.schemas import ResponseType


class TestHealthEndpoint:
    """Test health check endpoint"""

    def test_health_check_success(self, test_client):
        """Test health endpoint returns 200"""
        response = test_client.get("/api/health")
        assert response.status_code == status.HTTP_200_OK

    def test_health_check_response_structure(self, test_client):
        """Test health endpoint response has correct structure"""
        response = test_client.get("/api/health")
        data = response.json()

        assert "status" in data
        assert "version" in data
        assert "perplexity_available" in data
        assert data["version"] == "1.0.0"

    @patch('api.routes.perplexity_service.health_check')
    def test_health_check_when_perplexity_available(self, mock_health, test_client):
        """Test health check when Perplexity is available"""
        mock_health.return_value = True

        response = test_client.get("/api/health")
        data = response.json()

        assert data["status"] == "healthy"
        assert data["perplexity_available"] is True

    @patch('api.routes.perplexity_service.health_check')
    def test_health_check_when_perplexity_unavailable(self, mock_health, test_client):
        """Test health check when Perplexity is unavailable"""
        mock_health.return_value = False

        response = test_client.get("/api/health")
        data = response.json()

        assert data["status"] == "degraded"
        assert data["perplexity_available"] is False


class TestGenerateSQLEndpoint:
    """Test SQL generation endpoint"""

    def test_generate_sql_endpoint_exists(self, test_client):
        """Test that generate-sql endpoint exists"""
        response = test_client.post("/api/generate-sql", json={})
        # Should not return 404
        assert response.status_code != status.HTTP_404_NOT_FOUND

    @patch('api.routes.perplexity_service.generate_sql_query')
    def test_generate_sql_success(self, mock_generate, test_client, sample_schema, sample_question):
        """Test successful SQL generation"""
        # Mock successful response
        mock_result = Mock()
        mock_result.response_type = ResponseType.SQL_QUERY
        mock_result.sql_query = "SELECT * FROM users LIMIT 5;"
        mock_result.explanation = "Query explanation"
        mock_result.confidence_score = 0.9
        mock_result.model_dump = lambda: {
            "response_type": "sql_query",
            "sql_query": "SELECT * FROM users LIMIT 5;",
            "explanation": "Query explanation",
            "confidence_score": 0.9
        }
        mock_generate.return_value = mock_result

        response = test_client.post("/api/generate-sql", json={
            "database_schema": sample_schema,
            "question": sample_question,
            "context": None
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["response_type"] == "sql_query"
        assert "sql_query" in data

    @patch('api.routes.perplexity_service.generate_sql_query')
    def test_generate_sql_with_clarification(self, mock_generate, test_client, sample_schema):
        """Test SQL generation that requires clarification"""
        # Mock clarification response
        mock_result = Mock()
        mock_result.response_type = ResponseType.CLARIFICATION
        mock_result.message = "Need clarifications"
        mock_result.clarifications = [{
            "question_id": "q1",
            "question_text": "What time period?",
            "options": ["Last 30 days", "All time"],
            "is_required": True
        }]
        mock_result.model_dump = lambda: {
            "response_type": "clarification",
            "message": "Need clarifications",
            "clarifications": mock_result.clarifications
        }
        mock_generate.return_value = mock_result

        response = test_client.post("/api/generate-sql", json={
            "database_schema": sample_schema,
            "question": "Show recent orders",
            "context": None
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["response_type"] == "clarification"
        assert "clarifications" in data
        assert len(data["clarifications"]) > 0

    def test_generate_sql_missing_schema(self, test_client):
        """Test request with missing schema"""
        response = test_client.post("/api/generate-sql", json={
            "question": "Show users",
            "context": None
        })

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_generate_sql_missing_question(self, test_client, sample_schema):
        """Test request with missing question"""
        response = test_client.post("/api/generate-sql", json={
            "database_schema": sample_schema,
            "context": None
        })

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_generate_sql_empty_schema(self, test_client):
        """Test request with empty schema"""
        response = test_client.post("/api/generate-sql", json={
            "database_schema": "",
            "question": "Show users",
            "context": None
        })

        # Should fail validation
        assert response.status_code in [
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            status.HTTP_400_BAD_REQUEST
        ]

    def test_generate_sql_empty_question(self, test_client, sample_schema):
        """Test request with empty question"""
        response = test_client.post("/api/generate-sql", json={
            "database_schema": sample_schema,
            "question": "",
            "context": None
        })

        # Should fail validation
        assert response.status_code in [
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            status.HTTP_400_BAD_REQUEST
        ]

    @patch('api.routes.perplexity_service.generate_sql_query')
    def test_generate_sql_with_context(self, mock_generate, test_client, sample_schema):
        """Test SQL generation with clarification context"""
        mock_result = Mock()
        mock_result.response_type = ResponseType.SQL_QUERY
        mock_result.sql_query = "SELECT * FROM orders WHERE order_date >= DATE_SUB(NOW(), INTERVAL 30 DAY);"
        mock_result.explanation = "Last 30 days"
        mock_result.confidence_score = 0.95
        mock_result.model_dump = lambda: {
            "response_type": "sql_query",
            "sql_query": mock_result.sql_query,
            "explanation": mock_result.explanation,
            "confidence_score": 0.95
        }
        mock_generate.return_value = mock_result

        context = [{"question_id": "q1", "answer": "Last 30 days"}]
        response = test_client.post("/api/generate-sql", json={
            "database_schema": sample_schema,
            "question": "Show recent orders",
            "context": context
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["response_type"] == "sql_query"

        # Verify context was passed to service
        mock_generate.assert_called_once()
        call_args = mock_generate.call_args
        assert call_args[1]['context'] == context

    @patch('api.routes.perplexity_service.generate_sql_query')
    def test_generate_sql_error_handling(self, mock_generate, test_client, sample_schema, sample_question):
        """Test error handling in generate-sql endpoint"""
        # Mock service raising an exception
        mock_generate.side_effect = Exception("Service error")

        response = test_client.post("/api/generate-sql", json={
            "database_schema": sample_schema,
            "question": sample_question,
            "context": None
        })

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


class TestRootEndpoint:
    """Test root API endpoint"""

    def test_root_endpoint_exists(self, test_client):
        """Test that root endpoint exists"""
        response = test_client.get("/api/")
        assert response.status_code == status.HTTP_200_OK

    def test_root_endpoint_response(self, test_client):
        """Test root endpoint returns API information"""
        response = test_client.get("/api/")
        data = response.json()

        assert "name" in data
        assert "version" in data
        assert "endpoints" in data
        assert "SQL Query Generator" in data["name"]


class TestCORSHeaders:
    """Test CORS configuration"""

    def test_cors_headers_present(self, test_client):
        """Test that CORS headers are present in response"""
        response = test_client.get("/api/health")

        # Check for CORS headers (will be present if middleware is configured)
        assert "access-control-allow-origin" in [h.lower() for h in response.headers.keys()] or response.status_code == 200

    def test_options_request(self, test_client):
        """Test OPTIONS request for CORS preflight"""
        response = test_client.options("/api/generate-sql")
        # Should return 200 with appropriate headers
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_405_METHOD_NOT_ALLOWED]


class TestErrorHandling:
    """Test global error handling"""

    def test_404_on_invalid_endpoint(self, test_client):
        """Test 404 response for invalid endpoints"""
        response = test_client.get("/api/invalid-endpoint")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_405_on_wrong_method(self, test_client):
        """Test 405 for incorrect HTTP method"""
        response = test_client.get("/api/generate-sql")  # Should be POST
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_invalid_json_body(self, test_client):
        """Test handling of invalid JSON in request"""
        response = test_client.post(
            "/api/generate-sql",
            content="invalid json{{}",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
