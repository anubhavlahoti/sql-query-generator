# Testing & Quality Guide

Comprehensive testing and code quality documentation for the SQL Query Generator backend.

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Test Structure](#test-structure)
- [Running Tests](#running-tests)
- [Code Quality](#code-quality)
- [Coverage Reports](#coverage-reports)
- [CI/CD](#cicd)
- [Writing Tests](#writing-tests)

---

## 🚀 Quick Start

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
make test

# Run with coverage
make test-coverage

# View coverage report
open htmlcov/index.html
```

---

## 📁 Test Structure

```
backend/tests/
├── conftest.py              # Shared fixtures and configuration
├── unit/                    # Unit tests
│   ├── test_validators.py   # Validation logic tests
│   ├── test_perplexity_service.py  # Service layer tests
│   └── test_models.py       # Pydantic model tests
└── integration/             # Integration tests
    └── test_routes.py       # API endpoint tests
```

### Test Categories

**Unit Tests** (`tests/unit/`)
- Test individual functions and classes in isolation
- Use mocks for external dependencies
- Fast execution
- High coverage of business logic

**Integration Tests** (`tests/integration/`)
- Test API endpoints end-to-end
- Test interaction between components
- Use TestClient for FastAPI
- Verify request/response handling

---

## 🧪 Running Tests

### Using Make (Recommended)

```bash
# Run all tests
make test

# Run only unit tests
make test-unit

# Run only integration tests
make test-integration

# Run tests with coverage report
make test-coverage

# Run tests fast (no coverage)
make test-fast
```

### Using Pytest Directly

```bash
# Run all tests
pytest -v

# Run specific test file
pytest tests/unit/test_validators.py -v

# Run specific test class
pytest tests/unit/test_validators.py::TestSchemaValidation -v

# Run specific test
pytest tests/unit/test_validators.py::TestSchemaValidation::test_valid_schema_passes -v

# Run with coverage
pytest --cov=. --cov-report=html

# Run with detailed output
pytest -vv --tb=long

# Run in parallel (requires pytest-xdist)
pytest -n auto
```

### Test Options

```bash
# Show print statements
pytest -v -s

# Stop on first failure
pytest -v -x

# Run only failed tests from last run
pytest --lf

# Run tests matching pattern
pytest -k "validation" -v

# Show slowest tests
pytest --durations=10
```

---

## 🎨 Code Quality

### Linting with Flake8

```bash
# Run flake8
make lint

# Or directly
flake8 .

# Check specific file
flake8 api/routes.py
```

### Code Formatting with Black

```bash
# Check formatting
black --check .

# Format code
make format
# Or
black .

# Format specific file
black api/routes.py
```

### Import Sorting with isort

```bash
# Check imports
isort --check-only .

# Fix imports
isort .
```

### Type Checking with mypy

```bash
# Run type checking
make type-check
# Or
mypy .
```

### Run All Quality Checks

```bash
make quality
```

---

## 📊 Coverage Reports

### Generating Coverage Reports

```bash
# Generate HTML coverage report
pytest --cov=. --cov-report=html

# Generate terminal coverage report
pytest --cov=. --cov-report=term-missing

# Generate XML coverage (for CI)
pytest --cov=. --cov-report=xml
```

### Viewing Coverage

```bash
# Open HTML report in browser
open htmlcov/index.html
```

### Coverage Configuration

Coverage settings in `pytest.ini`:
- Minimum coverage: 70%
- Excluded files: tests/, venv/, main.py
- Report formats: HTML, terminal, XML

### Current Coverage Status

```
Total Coverage: ~70%+
- Validators: 95%+
- Models: 90%+
- Routes: 85%+
- Services: 75%+
```

---

## 🔄 CI/CD

### GitHub Actions

Automated testing runs on:
- Every push to `main` or `develop`
- Every pull request
- Multiple Python versions (3.9-3.13)

**Workflow includes:**
1. ✅ Install dependencies
2. ✅ Run linting (flake8)
3. ✅ Check formatting (black)
4. ✅ Check imports (isort)
5. ✅ Run tests with coverage
6. ✅ Upload coverage to Codecov
7. ✅ Security checks (bandit, safety)

### Workflow File

`.github/workflows/backend-tests.yml`

### Running Locally Like CI

```bash
# Run full CI pipeline locally
make install-dev
make lint
make test-coverage
```

---

## ✍️ Writing Tests

### Test Naming Convention

```python
# Test files: test_*.py
# Test classes: Test*
# Test functions: test_*

# Good examples:
def test_valid_schema_passes():
    ...

class TestSchemaValidation:
    def test_empty_schema_fails(self):
        ...
```

### Using Fixtures

```python
def test_generate_sql(sample_schema, sample_question):
    """Use fixtures for common test data"""
    result = generate_query(sample_schema, sample_question)
    assert result is not None
```

### Mocking External Services

```python
from unittest.mock import patch, Mock

@patch('services.perplexity_service.OpenAI')
def test_api_call(mock_openai):
    """Mock external API calls"""
    mock_openai.return_value.chat.completions.create.return_value = Mock(...)
    # Test code here
```

### Parametrized Tests

```python
@pytest.mark.parametrize("input,expected", [
    ("valid input", True),
    ("invalid input", False),
])
def test_validation(input, expected):
    result = validate(input)
    assert result == expected
```

### Testing API Endpoints

```python
def test_endpoint(test_client):
    """Use TestClient for API tests"""
    response = test_client.post("/api/generate-sql", json={
        "database_schema": "...",
        "question": "..."
    })
    assert response.status_code == 200
    assert "sql_query" in response.json()
```

### Test Organization

```python
class TestFeatureName:
    """Group related tests in classes"""

    def test_success_case(self):
        """Test successful operation"""
        pass

    def test_failure_case(self):
        """Test error handling"""
        pass

    def test_edge_case(self):
        """Test boundary conditions"""
        pass
```

---

## 🐛 Debugging Tests

### Verbose Output

```bash
# Show detailed test output
pytest -vv

# Show print statements
pytest -v -s

# Show full error traceback
pytest --tb=long
```

### Debugging with pdb

```python
def test_something():
    import pdb; pdb.set_trace()  # Breakpoint
    # Test code
```

### Running Single Test

```bash
# Run specific test for debugging
pytest tests/unit/test_validators.py::test_valid_schema_passes -vv -s
```

---

## 📈 Best Practices

### Test Coverage Goals

- ✅ Aim for 80%+ overall coverage
- ✅ 100% coverage for critical security functions
- ✅ 90%+ coverage for business logic
- ✅ Test both success and failure paths
- ✅ Test edge cases and boundary conditions

### What to Test

**Always Test:**
- ✅ Input validation
- ✅ Security checks
- ✅ Error handling
- ✅ Business logic
- ✅ API endpoints

**Don't Test:**
- ❌ Third-party libraries
- ❌ Framework internals
- ❌ Simple getters/setters (unless complex logic)

### Test Quality

- ✅ One assertion per test (when possible)
- ✅ Clear test names describing what is tested
- ✅ Arrange-Act-Assert pattern
- ✅ Independent tests (no dependencies)
- ✅ Fast execution
- ✅ Deterministic results

---

## 🔒 Security Testing

### Running Security Scans

```bash
# Install security tools
pip install bandit safety

# Run bandit (static analysis)
bandit -r . -ll

# Check for known vulnerabilities
safety check
```

### Security Test Coverage

- ✅ SQL injection prevention
- ✅ Input validation
- ✅ Dangerous pattern detection
- ✅ Schema safety checks
- ✅ API key protection

---

## 📚 Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Coverage.py](https://coverage.readthedocs.io/)
- [Black Code Formatter](https://black.readthedocs.io/)
- [Flake8 Guide](https://flake8.pycqa.org/)

---

## 🎯 Quick Reference

```bash
# Common commands
make test                    # Run all tests
make test-coverage          # Run tests with coverage
make lint                   # Check code quality
make format                 # Format code
make clean                  # Clean generated files

# Pytest commands
pytest -v                   # Verbose output
pytest --cov=.             # With coverage
pytest -x                   # Stop on first failure
pytest -k "pattern"         # Run matching tests
pytest --lf                 # Run last failed

# Quality checks
flake8 .                    # Lint code
black .                     # Format code
isort .                     # Sort imports
mypy .                      # Type check
```

---

**Happy Testing! 🚀**
