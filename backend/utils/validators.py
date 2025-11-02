"""
Input validation utilities
Security & Compliance - Input validation best practices
"""

import re
from typing import Tuple, List


class SchemaValidator:
    """Validates database schema input"""

    # Dangerous SQL keywords that shouldn't appear in schema
    DANGEROUS_KEYWORDS = [
        "DROP",
        "DELETE",
        "TRUNCATE",
        "EXEC",
        "EXECUTE",
        "SCRIPT",
    ]

    @staticmethod
    def validate_schema(schema: str) -> Tuple[bool, str]:
        """
        Validate database schema for safety and correctness

        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        # Check for dangerous keywords
        schema_upper = schema.upper()
        for keyword in SchemaValidator.DANGEROUS_KEYWORDS:
            if keyword in schema_upper:
                return False, f"Schema contains dangerous keyword: {keyword}"

        # Check basic structure - should contain table definitions
        if "TABLE" not in schema_upper and "COLLECTION" not in schema_upper:
            return (
                False,
                "Schema should contain at least one table or collection definition",
            )

        return True, ""

    @staticmethod
    def extract_tables(schema: str) -> List[str]:
        """Extract table names from schema"""
        tables = []
        # Pattern to match "Table: table_name" or "CREATE TABLE table_name"
        patterns = [
            r"Table:\s*(\w+)",
            r"CREATE\s+TABLE\s+(\w+)",
            r"table\s+(\w+)\s*\(",
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, schema, re.IGNORECASE)
            tables.extend([match.group(1) for match in matches])

        return list(set(tables))  # Remove duplicates


class QuestionValidator:
    """Validates natural language questions"""

    # SQL injection patterns to detect
    INJECTION_PATTERNS = [
        r";\s*DROP",
        r";\s*DELETE",
        r"--",
        r"/\*.*\*/",
        r"UNION\s+SELECT",
        r"1\s*=\s*1",
    ]

    @staticmethod
    def validate_question(question: str) -> Tuple[bool, str]:
        """
        Validate question for safety

        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        # Check for SQL injection patterns
        for pattern in QuestionValidator.INJECTION_PATTERNS:
            if re.search(pattern, question, re.IGNORECASE):
                return False, "Question contains potentially dangerous SQL patterns"

        # Check minimum length
        if len(question.strip()) < 5:
            return False, "Question is too short"

        return True, ""

    @staticmethod
    def detect_ambiguity(question: str, schema_tables: List[str]) -> List[str]:
        """
        Detect potential ambiguities in the question

        Returns:
            List[str]: List of detected ambiguities
        """
        ambiguities = []
        question_lower = question.lower()

        # Check for time-related ambiguity
        time_keywords = ["recent", "latest", "last", "current", "today", "this month"]
        if any(keyword in question_lower for keyword in time_keywords):
            if not any(
                period in question_lower
                for period in ["day", "week", "month", "year", "hour"]
            ):
                ambiguities.append(
                    "Time period is ambiguous. Please specify the exact time range."
                )

        # Check for aggregation ambiguity
        if any(
            keyword in question_lower for keyword in ["top", "best", "most", "highest"]
        ):
            if not any(num in question for num in ["5", "10", "20", "100"]):
                ambiguities.append("Number of results not specified for 'top' query.")

        # Check for sorting ambiguity
        if "sort" in question_lower or "order" in question_lower:
            if not any(
                direction in question_lower for direction in ["asc", "desc", "ascending", "descending"]
            ):
                ambiguities.append("Sort direction not specified.")

        return ambiguities


# Convenience wrapper functions for easier imports
def validate_schema_safety(schema: str) -> Tuple[bool, str]:
    """
    Validate database schema for safety

    Args:
        schema: Database schema string

    Returns:
        Tuple[bool, str]: (is_valid, error_message or None)
    """
    from config.settings import settings

    # Check if empty or whitespace only
    if not schema or not schema.strip():
        return False, "Schema cannot be empty"

    # Check length
    if len(schema) > settings.MAX_SCHEMA_SIZE:
        return False, f"Schema is too long (max {settings.MAX_SCHEMA_SIZE} characters)"

    # Use the class method for validation
    is_valid, error = SchemaValidator.validate_schema(schema)
    return is_valid, error if error else None


def validate_question_safety(question: str) -> Tuple[bool, str]:
    """
    Validate question for safety

    Args:
        question: Natural language question

    Returns:
        Tuple[bool, str]: (is_valid, error_message or None)
    """
    from config.settings import settings

    # Check if empty or whitespace only
    if not question or not question.strip():
        return False, "Question cannot be empty"

    # Check length
    if len(question) > settings.MAX_QUESTION_LENGTH:
        return False, f"Question is too long (max {settings.MAX_QUESTION_LENGTH} characters)"

    # Use the class method for validation
    is_valid, error = QuestionValidator.validate_question(question)
    return is_valid, error if error else None


def detect_ambiguities(question: str, schema_tables: List[str] = None) -> List[str]:
    """
    Detect ambiguities in the question

    Args:
        question: Natural language question
        schema_tables: Optional list of table names from schema

    Returns:
        List[str]: List of detected ambiguities
    """
    if schema_tables is None:
        schema_tables = []

    return QuestionValidator.detect_ambiguity(question, schema_tables)
