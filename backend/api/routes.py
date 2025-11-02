"""
API Routes
Controller layer - handles HTTP requests and responses
Following layered architecture pattern
"""

from fastapi import APIRouter, HTTPException, status
from typing import Union

from models.schemas import (
    QueryRequest,
    SQLQueryResponse,
    ClarificationNeededResponse,
    ErrorResponse,
    HealthResponse,
    ResponseType,
)
from services.perplexity_service import PerplexityService
from utils.logger import logger

# Initialize router
router = APIRouter()

# Initialize service
perplexity_service = PerplexityService()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint
    Returns service status and API availability
    """
    logger.info("Health check requested")

    perplexity_available = perplexity_service.health_check()

    return HealthResponse(
        status="healthy" if perplexity_available else "degraded",
        version="1.0.0",
        perplexity_available=perplexity_available,
    )


@router.post(
    "/generate-sql",
    response_model=Union[SQLQueryResponse, ClarificationNeededResponse, ErrorResponse],
    tags=["SQL Generation"],
    status_code=status.HTTP_200_OK,
)
async def generate_sql(
    request: QueryRequest,
) -> Union[SQLQueryResponse, ClarificationNeededResponse, ErrorResponse]:
    """
    Generate SQL query from natural language question

    This endpoint:
    1. Validates the database schema and question
    2. Checks for ambiguities
    3. Either generates SQL query or requests clarifications
    4. Returns appropriate response

    Args:
        request: QueryRequest containing schema, question, and optional context

    Returns:
        - SQLQueryResponse: If query was generated successfully
        - ClarificationNeededResponse: If clarifications are needed
        - ErrorResponse: If an error occurred
    """
    logger.info(
        "SQL generation requested",
        {
            "question_length": len(request.question),
            "schema_length": len(request.database_schema),
            "has_context": request.context is not None,
        },
    )

    try:
        # Generate SQL query using service
        result = perplexity_service.generate_sql_query(
            schema=request.database_schema,
            question=request.question,
            context=request.context,
        )

        # Log result type
        logger.info(
            "SQL generation completed", {"response_type": result.response_type.value}
        )

        return result

    except Exception as e:
        logger.error("Unexpected error in generate_sql endpoint", {"error": str(e)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": "SQL Query Generator API",
        "version": "1.0.0",
        "description": "Generate SQL queries from natural language using Perplexity AI",
        "endpoints": {
            "health": "/api/health",
            "generate_sql": "/api/generate-sql",
            "docs": "/docs",
        },
    }
