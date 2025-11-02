"""
Perplexity AI Service
Following layered architecture - Service layer handles business logic
"""

import json
from typing import Dict, Any, Union, List
from openai import OpenAI

from config.settings import settings
from models.schemas import (
    ClarificationQuestion,
    SQLQueryResponse,
    ClarificationNeededResponse,
    ErrorResponse,
    ResponseType,
)
from utils.logger import logger
from utils.validators import SchemaValidator, QuestionValidator


class PerplexityService:
    """Service for interacting with Perplexity AI API"""

    def __init__(self):
        """Initialize Perplexity client"""
        self.client = OpenAI(
            api_key=settings.PERPLEXITY_API_KEY,
            base_url=settings.PERPLEXITY_BASE_URL,
        )
        self.model = settings.PERPLEXITY_MODEL

    def _build_system_prompt(self) -> str:
        """Build system prompt for SQL generation"""
        return """You are an expert SQL query generator assistant for product managers.

Your responsibilities:
1. Analyze database schemas and natural language questions
2. Generate accurate, optimized SQL queries
3. Identify ambiguities and ask clarification questions when needed
4. Provide clear explanations for complex queries

When you need clarifications:
- Ask ALL clarification questions in a SINGLE response
- Format your response as JSON with structure:
  {
    "needs_clarification": true,
    "message": "Brief explanation",
    "clarifications": [
      {
        "question_id": "q1",
        "question_text": "Your question here",
        "options": ["option1", "option2"],
        "is_required": true
      }
    ]
  }

When generating SQL:
- Format response as JSON:
  {
    "needs_clarification": false,
    "sql_query": "SELECT ...",
    "explanation": "Brief explanation of the query",
    "confidence_score": 0.95
  }

Important:
- Use proper JOIN syntax
- Consider performance and indexing
- Handle NULL values appropriately
- Add comments for complex logic
- Always validate the query makes sense for the schema
- Ask for clarification if the question is ambiguous
"""

    def _build_user_prompt(
        self, schema: str, question: str, context: Dict[str, Any] = None
    ) -> str:
        """Build user prompt with schema and question"""
        prompt = f"""Database Schema:
{schema}

Question: {question}
"""

        if context:
            prompt += f"\nAdditional Context:\n{json.dumps(context, indent=2)}\n"

        prompt += "\nGenerate the SQL query or ask clarification questions. Respond ONLY with valid JSON."

        return prompt

    def generate_sql_query(
        self, schema: str, question: str, context: Dict[str, Any] = None
    ) -> Union[SQLQueryResponse, ClarificationNeededResponse, ErrorResponse]:
        """
        Generate SQL query from natural language question

        Args:
            schema: Database schema definition
            question: Natural language question
            context: Additional context or clarifications

        Returns:
            Response object (SQL, Clarification, or Error)
        """
        try:
            # Validate inputs
            schema_valid, schema_error = SchemaValidator.validate_schema(schema)
            if not schema_valid:
                logger.error("Schema validation failed", {"error": schema_error})
                return ErrorResponse(
                    error_message=schema_error, error_code="INVALID_SCHEMA"
                )

            question_valid, question_error = QuestionValidator.validate_question(
                question
            )
            if not question_valid:
                logger.error("Question validation failed", {"error": question_error})
                return ErrorResponse(
                    error_message=question_error, error_code="INVALID_QUESTION"
                )

            # Check for obvious ambiguities
            tables = SchemaValidator.extract_tables(schema)
            ambiguities = QuestionValidator.detect_ambiguity(question, tables)

            if ambiguities and not context:
                logger.info("Ambiguities detected, requesting clarifications")
                clarifications = [
                    ClarificationQuestion(
                        question_id=f"ambiguity_{i}",
                        question_text=amb,
                        options=None,
                        is_required=True,
                    )
                    for i, amb in enumerate(ambiguities)
                ]
                return ClarificationNeededResponse(
                    message="Some aspects of your question need clarification",
                    clarifications=clarifications,
                )

            # Call Perplexity API
            logger.info("Calling Perplexity API", {"model": self.model})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._build_system_prompt()},
                    {
                        "role": "user",
                        "content": self._build_user_prompt(schema, question, context),
                    },
                ],
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
            )

            # Parse response
            response_text = response.choices[0].message.content.strip()
            logger.info("Received response from Perplexity")

            # Extract JSON from response (handle markdown code blocks)
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            try:
                result = json.loads(response_text)
            except json.JSONDecodeError:
                logger.error("Failed to parse JSON response")
                return ErrorResponse(
                    error_message="Invalid response format from AI",
                    error_code="PARSE_ERROR",
                    details={"raw_response": response_text[:500]},
                )

            # Process result
            if result.get("needs_clarification"):
                logger.info("AI requested clarifications")
                clarifications = [
                    ClarificationQuestion(**q) for q in result.get("clarifications", [])
                ]
                return ClarificationNeededResponse(
                    message=result.get("message", "Clarification needed"),
                    clarifications=clarifications,
                )
            else:
                logger.info("SQL query generated successfully")
                return SQLQueryResponse(
                    sql_query=result.get("sql_query", ""),
                    explanation=result.get("explanation"),
                    confidence_score=result.get("confidence_score"),
                )

        except Exception as e:
            logger.error("Error generating SQL query", {"error": str(e)})
            return ErrorResponse(
                error_message=f"An error occurred: {str(e)}",
                error_code="INTERNAL_ERROR",
            )

    def health_check(self) -> bool:
        """Check if Perplexity API is accessible"""
        try:
            # Simple API call to check connectivity
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10,
            )
            return True
        except Exception as e:
            logger.error("Perplexity health check failed", {"error": str(e)})
            return False
