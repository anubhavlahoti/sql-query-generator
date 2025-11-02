"""
Unit tests for Pydantic models
Tests data validation and schema definitions
"""

import pytest
from pydantic import ValidationError
from models.schemas import (
    QueryRequest,
    SQLQueryResponse,
    ClarificationNeededResponse,
    ClarificationQuestion,
    ErrorResponse,
    HealthResponse,
    ResponseType
)


class TestQueryRequest:
    """Test QueryRequest model"""

    def test_valid_query_request(self, sample_schema, sample_question):
        """Test creating valid query request"""
        request = QueryRequest(
            database_schema=sample_schema,
            question=sample_question,
            context=None
        )

        assert request.database_schema == sample_schema
        assert request.question == sample_question
        assert request.context is None

    def test_query_request_with_context(self, sample_schema):
        """Test query request with clarification context"""
        context = [{"question_id": "q1", "answer": "Last 30 days"}]
        request = QueryRequest(
            database_schema=sample_schema,
            question="Show orders",
            context=context
        )

        assert request.context == context

    def test_query_request_missing_schema(self):
        """Test that schema is required"""
        with pytest.raises(ValidationError):
            QueryRequest(question="Show users")

    def test_query_request_missing_question(self, sample_schema):
        """Test that question is required"""
        with pytest.raises(ValidationError):
            QueryRequest(database_schema=sample_schema)

    def test_query_request_empty_strings(self):
        """Test that empty strings are validated"""
        # Pydantic will accept empty strings unless we add validators
        request = QueryRequest(
            database_schema="",
            question="",
            context=None
        )
        # Model should be created but business logic should reject it
        assert request.database_schema == ""
        assert request.question == ""


class TestSQLQueryResponse:
    """Test SQLQueryResponse model"""

    def test_valid_sql_response(self):
        """Test creating valid SQL query response"""
        response = SQLQueryResponse(
            response_type=ResponseType.SQL_QUERY,
            sql_query="SELECT * FROM users;",
            explanation="Get all users",
            confidence_score=0.9
        )

        assert response.response_type == ResponseType.SQL_QUERY
        assert response.sql_query == "SELECT * FROM users;"
        assert response.explanation == "Get all users"
        assert response.confidence_score == 0.9

    def test_sql_response_missing_query(self):
        """Test that sql_query is required"""
        with pytest.raises(ValidationError):
            SQLQueryResponse(
                response_type=ResponseType.SQL_QUERY,
                explanation="Test",
                confidence_score=0.9
            )

    def test_sql_response_missing_explanation(self):
        """Test that explanation is required"""
        with pytest.raises(ValidationError):
            SQLQueryResponse(
                response_type=ResponseType.SQL_QUERY,
                sql_query="SELECT * FROM users;",
                confidence_score=0.9
            )

    def test_confidence_score_range(self):
        """Test confidence score validation"""
        # Valid confidence score
        response = SQLQueryResponse(
            response_type=ResponseType.SQL_QUERY,
            sql_query="SELECT * FROM users;",
            explanation="Test",
            confidence_score=0.5
        )
        assert response.confidence_score == 0.5


class TestClarificationNeededResponse:
    """Test ClarificationNeededResponse model"""

    def test_valid_clarification_response(self):
        """Test creating valid clarification response"""
        clarifications = [
            ClarificationQuestion(
                question_id="q1",
                question_text="What time period?",
                options=["Last 30 days", "All time"],
                is_required=True
            )
        ]

        response = ClarificationNeededResponse(
            response_type=ResponseType.CLARIFICATION,
            message="Need more information",
            clarifications=clarifications
        )

        assert response.response_type == ResponseType.CLARIFICATION
        assert len(response.clarifications) == 1
        assert response.clarifications[0].question_id == "q1"

    def test_clarification_missing_questions(self):
        """Test that clarifications list is required"""
        with pytest.raises(ValidationError):
            ClarificationNeededResponse(
                response_type=ResponseType.CLARIFICATION,
                message="Need info"
            )

    def test_multiple_clarifications(self):
        """Test response with multiple clarification questions"""
        clarifications = [
            ClarificationQuestion(
                question_id="q1",
                question_text="Question 1?",
                options=["Option A", "Option B"],
                is_required=True
            ),
            ClarificationQuestion(
                question_id="q2",
                question_text="Question 2?",
                options=["Yes", "No"],
                is_required=False
            )
        ]

        response = ClarificationNeededResponse(
            response_type=ResponseType.CLARIFICATION,
            message="Multiple questions",
            clarifications=clarifications
        )

        assert len(response.clarifications) == 2


class TestClarificationQuestion:
    """Test ClarificationQuestion model"""

    def test_valid_clarification_question(self):
        """Test creating valid clarification question"""
        question = ClarificationQuestion(
            question_id="q1",
            question_text="What time period?",
            options=["Last 30 days", "All time"],
            is_required=True
        )

        assert question.question_id == "q1"
        assert len(question.options) == 2
        assert question.is_required is True

    def test_clarification_missing_options(self):
        """Test that options are required"""
        with pytest.raises(ValidationError):
            ClarificationQuestion(
                question_id="q1",
                question_text="Question?",
                is_required=True
            )

    def test_clarification_optional_question(self):
        """Test optional clarification question"""
        question = ClarificationQuestion(
            question_id="q1",
            question_text="Optional question?",
            options=["Yes", "No"],
            is_required=False
        )

        assert question.is_required is False


class TestErrorResponse:
    """Test ErrorResponse model"""

    def test_valid_error_response(self):
        """Test creating valid error response"""
        response = ErrorResponse(
            response_type=ResponseType.ERROR,
            error_message="An error occurred",
            error_code="VALIDATION_ERROR"
        )

        assert response.response_type == ResponseType.ERROR
        assert response.error_message == "An error occurred"
        assert response.error_code == "VALIDATION_ERROR"

    def test_error_response_missing_message(self):
        """Test that error message is required"""
        with pytest.raises(ValidationError):
            ErrorResponse(
                response_type=ResponseType.ERROR,
                error_code="ERROR"
            )

    def test_error_response_missing_code(self):
        """Test that error code is required"""
        with pytest.raises(ValidationError):
            ErrorResponse(
                response_type=ResponseType.ERROR,
                error_message="Error occurred"
            )


class TestHealthResponse:
    """Test HealthResponse model"""

    def test_valid_health_response(self):
        """Test creating valid health response"""
        response = HealthResponse(
            status="healthy",
            version="1.0.0",
            perplexity_available=True
        )

        assert response.status == "healthy"
        assert response.version == "1.0.0"
        assert response.perplexity_available is True

    def test_health_response_degraded(self):
        """Test degraded health status"""
        response = HealthResponse(
            status="degraded",
            version="1.0.0",
            perplexity_available=False
        )

        assert response.status == "degraded"
        assert response.perplexity_available is False

    def test_health_response_missing_fields(self):
        """Test that all fields are required"""
        with pytest.raises(ValidationError):
            HealthResponse(status="healthy")


class TestResponseType:
    """Test ResponseType enum"""

    def test_response_type_values(self):
        """Test that ResponseType has expected values"""
        assert ResponseType.SQL_QUERY == "sql_query"
        assert ResponseType.CLARIFICATION == "clarification"
        assert ResponseType.ERROR == "error"

    def test_response_type_in_model(self):
        """Test using ResponseType in models"""
        response = ErrorResponse(
            response_type=ResponseType.ERROR,
            error_message="Test",
            error_code="TEST"
        )

        assert response.response_type.value == "error"


class TestModelSerialization:
    """Test model serialization"""

    def test_sql_response_to_dict(self):
        """Test converting SQL response to dictionary"""
        response = SQLQueryResponse(
            response_type=ResponseType.SQL_QUERY,
            sql_query="SELECT * FROM users;",
            explanation="Test",
            confidence_score=0.9
        )

        data = response.model_dump()

        assert isinstance(data, dict)
        assert data["response_type"] == "sql_query"
        assert data["sql_query"] == "SELECT * FROM users;"

    def test_clarification_response_to_dict(self):
        """Test converting clarification response to dictionary"""
        clarifications = [
            ClarificationQuestion(
                question_id="q1",
                question_text="Question?",
                options=["A", "B"],
                is_required=True
            )
        ]

        response = ClarificationNeededResponse(
            response_type=ResponseType.CLARIFICATION,
            message="Test",
            clarifications=clarifications
        )

        data = response.model_dump()

        assert isinstance(data, dict)
        assert "clarifications" in data
        assert len(data["clarifications"]) == 1

    def test_model_to_json(self):
        """Test converting model to JSON"""
        response = HealthResponse(
            status="healthy",
            version="1.0.0",
            perplexity_available=True
        )

        json_str = response.model_dump_json()

        assert isinstance(json_str, str)
        assert "healthy" in json_str
        assert "1.0.0" in json_str
