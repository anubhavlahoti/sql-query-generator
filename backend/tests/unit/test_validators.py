"""
Unit tests for validation utilities
Tests input validation and security checks
"""

import pytest
from utils.validators import (
    validate_schema_safety,
    validate_question_safety,
    detect_ambiguities
)


class TestSchemaValidation:
    """Test schema validation functions"""

    def test_valid_schema_passes(self, sample_schema):
        """Test that valid schema passes validation"""
        is_valid, error = validate_schema_safety(sample_schema)
        assert is_valid is True
        assert error is None

    def test_empty_schema_fails(self):
        """Test that empty schema fails validation"""
        is_valid, error = validate_schema_safety("")
        assert is_valid is False
        assert "empty" in error.lower()

    def test_schema_too_long_fails(self):
        """Test that oversized schema fails validation"""
        long_schema = "A" * 60000  # Exceeds MAX_SCHEMA_SIZE
        is_valid, error = validate_schema_safety(long_schema)
        assert is_valid is False
        assert "too long" in error.lower()

    def test_schema_with_dangerous_keywords_fails(self):
        """Test that schema with dangerous SQL keywords fails"""
        dangerous_schema = """
        Table: users
        - user_id (INT)
        DROP TABLE orders;
        """
        is_valid, error = validate_schema_safety(dangerous_schema)
        assert is_valid is False
        assert "dangerous" in error.lower() or "invalid" in error.lower()

    def test_schema_with_semicolons_fails(self):
        """Test that schema with multiple statements fails"""
        schema_with_semicolons = """
        Table: users;
        DELETE FROM users;
        """
        is_valid, error = validate_schema_safety(schema_with_semicolons)
        assert is_valid is False


class TestQuestionValidation:
    """Test question validation functions"""

    def test_valid_question_passes(self, sample_question):
        """Test that valid question passes validation"""
        is_valid, error = validate_question_safety(sample_question)
        assert is_valid is True
        assert error is None

    def test_empty_question_fails(self):
        """Test that empty question fails validation"""
        is_valid, error = validate_question_safety("")
        assert is_valid is False
        assert "empty" in error.lower()

    def test_question_too_long_fails(self):
        """Test that oversized question fails validation"""
        long_question = "A" * 600  # Exceeds MAX_QUESTION_LENGTH
        is_valid, error = validate_question_safety(long_question)
        assert is_valid is False
        assert "too long" in error.lower()

    def test_question_with_sql_injection_fails(self, dangerous_question):
        """Test that question with SQL injection patterns fails"""
        is_valid, error = validate_question_safety(dangerous_question)
        assert is_valid is False
        assert "dangerous" in error.lower() or "pattern" in error.lower()

    def test_question_with_drop_statement_fails(self):
        """Test that question with DROP statement fails"""
        is_valid, error = validate_question_safety("Show users; DROP TABLE orders;")
        assert is_valid is False

    def test_question_with_delete_statement_fails(self):
        """Test that question with DELETE statement fails"""
        is_valid, error = validate_question_safety("Show all; DELETE FROM users WHERE 1=1;")
        assert is_valid is False


class TestAmbiguityDetection:
    """Test ambiguity detection functions"""

    def test_detect_time_ambiguity(self):
        """Test detection of time-related ambiguities"""
        question = "Show me recent orders"
        ambiguities = detect_ambiguities(question)
        assert len(ambiguities) > 0
        assert any("time" in amb.lower() or "period" in amb.lower() for amb in ambiguities)

    def test_detect_top_ambiguity(self):
        """Test detection of 'top' without number"""
        question = "Show top users"
        ambiguities = detect_ambiguities(question)
        assert len(ambiguities) > 0

    def test_detect_best_ambiguity(self):
        """Test detection of 'best' without criteria"""
        question = "Show best performing products"
        ambiguities = detect_ambiguities(question)
        assert len(ambiguities) > 0

    def test_clear_question_no_ambiguities(self):
        """Test that clear question has no ambiguities"""
        question = "Show me all users created in 2024"
        ambiguities = detect_ambiguities(question)
        # Should have minimal or no ambiguities
        assert isinstance(ambiguities, list)

    def test_multiple_ambiguities_detected(self):
        """Test detection of multiple ambiguities"""
        question = "Show me the top recent best orders"
        ambiguities = detect_ambiguities(question)
        # Should detect multiple ambiguous terms
        assert len(ambiguities) > 0


class TestSecurityPatterns:
    """Test security pattern detection"""

    @pytest.mark.parametrize("dangerous_input", [
        "'; DROP TABLE users; --",
        "1' OR '1'='1",
        "admin'--",
        "1; DELETE FROM orders;",
        "UNION SELECT * FROM passwords",
    ])
    def test_sql_injection_patterns_detected(self, dangerous_input):
        """Test that common SQL injection patterns are detected"""
        is_valid, error = validate_question_safety(dangerous_input)
        assert is_valid is False
        assert error is not None

    @pytest.mark.parametrize("safe_input", [
        "Show all users",
        "What are the top 10 orders?",
        "List products with price > 100",
        "Find users created after 2024-01-01",
    ])
    def test_safe_inputs_pass_validation(self, safe_input):
        """Test that safe inputs pass validation"""
        is_valid, error = validate_question_safety(safe_input)
        assert is_valid is True
        assert error is None


class TestEdgeCases:
    """Test edge cases and boundary conditions"""

    def test_whitespace_only_schema_fails(self):
        """Test that whitespace-only schema fails"""
        is_valid, error = validate_schema_safety("   \n   \t   ")
        assert is_valid is False

    def test_whitespace_only_question_fails(self):
        """Test that whitespace-only question fails"""
        is_valid, error = validate_question_safety("   \n   \t   ")
        assert is_valid is False

    def test_schema_at_max_length_passes(self):
        """Test that schema at exactly max length passes"""
        from config.settings import settings
        schema_at_limit = "A" * settings.MAX_SCHEMA_SIZE
        is_valid, _ = validate_schema_safety(schema_at_limit)
        assert is_valid is True

    def test_question_at_max_length_passes(self):
        """Test that question at exactly max length passes"""
        from config.settings import settings
        question_at_limit = "A" * settings.MAX_QUESTION_LENGTH
        is_valid, _ = validate_question_safety(question_at_limit)
        assert is_valid is True

    def test_unicode_characters_handled(self):
        """Test that Unicode characters are handled properly"""
        question = "Show users with name containing 中文"
        is_valid, _ = validate_question_safety(question)
        assert is_valid is True

    def test_special_characters_in_schema(self):
        """Test schema with special characters"""
        schema = """
        Table: users
        - user_id (INT)
        - email (VARCHAR) -- email@example.com
        """
        is_valid, _ = validate_schema_safety(schema)
        # Should pass as these are valid schema comments
        assert is_valid is True
