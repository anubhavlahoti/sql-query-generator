"""
Pydantic models for request/response validation
Following SOLID principles - Single Responsibility
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from enum import Enum


class ResponseType(str, Enum):
    """Response type enumeration"""

    SQL_QUERY = "sql_query"
    CLARIFICATION = "clarification"
    ERROR = "error"


class QueryRequest(BaseModel):
    """Request model for SQL query generation"""

    database_schema: str = Field(
        ..., description="Database schema definition", min_length=10, max_length=50000
    )
    question: str = Field(
        ..., description="Natural language question", min_length=5, max_length=500
    )
    context: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional context or previous clarifications"
    )

    @field_validator("database_schema")
    @classmethod
    def validate_schema(cls, v: str) -> str:
        """Validate database schema is not empty"""
        if not v.strip():
            raise ValueError("Database schema cannot be empty")
        return v.strip()

    @field_validator("question")
    @classmethod
    def validate_question(cls, v: str) -> str:
        """Validate question is meaningful"""
        if not v.strip():
            raise ValueError("Question cannot be empty")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "database_schema": """
                Table: users
                - user_id (INT, PRIMARY KEY)
                - username (VARCHAR)
                - email (VARCHAR)

                Table: orders
                - order_id (INT, PRIMARY KEY)
                - user_id (INT, FOREIGN KEY)
                - total_amount (DECIMAL)
                """,
                "question": "Show me the top 5 users by total order amount",
                "context": None,
            }
        }


class ClarificationQuestion(BaseModel):
    """Model for clarification questions"""

    question_id: str = Field(..., description="Unique identifier for the question")
    question_text: str = Field(..., description="The clarification question")
    options: Optional[List[str]] = Field(
        default=None, description="Suggested options if applicable"
    )
    is_required: bool = Field(
        default=True, description="Whether this clarification is required"
    )


class ClarificationResponse(BaseModel):
    """User's response to clarification questions"""

    question_id: str
    answer: str


class SQLQueryResponse(BaseModel):
    """Response model for successful SQL query generation"""

    response_type: ResponseType = ResponseType.SQL_QUERY
    sql_query: str = Field(..., description="Generated SQL query")
    explanation: Optional[str] = Field(
        default=None, description="Explanation of the query"
    )
    confidence_score: Optional[float] = Field(
        default=None, ge=0.0, le=1.0, description="Confidence score of the generation"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "response_type": "sql_query",
                "sql_query": "SELECT username, SUM(total_amount) FROM users...",
                "explanation": "This query joins users and orders tables...",
                "confidence_score": 0.95,
            }
        }


class ClarificationNeededResponse(BaseModel):
    """Response model when clarification is needed"""

    response_type: ResponseType = ResponseType.CLARIFICATION
    message: str = Field(..., description="Message explaining why clarification is needed")
    clarifications: List[ClarificationQuestion] = Field(
        ..., description="List of clarification questions"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "response_type": "clarification",
                "message": "I need some clarifications to generate the correct SQL query",
                "clarifications": [
                    {
                        "question_id": "q1",
                        "question_text": "Which time period should be considered?",
                        "options": ["Last 30 days", "Last 90 days", "All time"],
                        "is_required": True,
                    }
                ],
            }
        }


class ErrorResponse(BaseModel):
    """Response model for errors"""

    response_type: ResponseType = ResponseType.ERROR
    error_message: str = Field(..., description="Error description")
    error_code: Optional[str] = Field(default=None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional error details"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "response_type": "error",
                "error_message": "Invalid database schema format",
                "error_code": "INVALID_SCHEMA",
                "details": {"line": 5, "issue": "Missing column type"},
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""

    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    perplexity_available: bool = Field(
        ..., description="Whether Perplexity API is accessible"
    )
