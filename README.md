# SQL Query Generator

A production-ready web application that converts natural language questions into SQL queries using Perplexity AI. Built following software engineering best practices with proper architecture, security, and error handling.

## 🎯 Features

- **Natural Language to SQL**: Convert plain English questions into optimized SQL queries
- **Intelligent Clarifications**: AI asks clarification questions when ambiguities are detected
- **Schema Validation**: Comprehensive input validation and security checks
- **Real-time Generation**: Fast query generation with Perplexity AI
- **Modern UI**: Clean, responsive interface built with React
- **Production Ready**: Structured logging, error handling, and monitoring

## 🏗️ Architecture

Following layered architecture and SOLID principles:

```
sql-query-generator/
├── backend/
│   ├── api/              # Controller layer - HTTP endpoints
│   ├── services/         # Business logic layer
│   ├── models/           # Data models (Pydantic)
│   ├── utils/            # Utilities (logging, validation)
│   ├── config/           # Configuration management
│   └── main.py           # Application entry point
└── frontend/
    ├── src/
    │   ├── components/   # React components
    │   ├── services/     # API communication layer
    │   └── styles/       # CSS styles
    └── public/           # Static assets
```

### Key Design Principles Applied

1. **Separation of Concerns**: Clear separation between layers (API, Service, Models)
2. **Single Responsibility**: Each module has one clear purpose
3. **Dependency Injection**: Services are injected, not hardcoded
4. **Input Validation**: All inputs validated at multiple levels
5. **Structured Logging**: Observability with structured logs
6. **Error Handling**: Comprehensive error handling with proper error codes

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- Perplexity API key

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your PERPLEXITY_API_KEY
   ```

5. **Run the server:**
   ```bash
   python main.py
   ```

   Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run development server:**
   ```bash
   npm run dev
   ```

   Frontend will be available at `http://localhost:3000`

## 📖 Usage Guide

### 1. Enter Database Schema

Provide your database schema in the following format:

```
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
```

### 2. Ask a Question

Enter your question in natural language:

```
Show me the top 5 users who spent the most money in the last 30 days
```

### 3. Handle Clarifications (if needed)

If the AI detects ambiguities, it will ask clarification questions:
- Time period specifications
- Sort order preferences
- Aggregation requirements

Answer all required questions and submit.

### 4. Get Your SQL Query

The system will generate an optimized SQL query with:
- Proper JOIN syntax
- WHERE clauses
- Aggregations and sorting
- Comments for complex logic
- Explanation of the query

## 🔒 Security Features

Following security & compliance best practices:

- **Input Validation**: All inputs validated for type, length, and safety
- **SQL Injection Prevention**: Pattern detection for dangerous SQL
- **Secrets Management**: API keys in environment variables
- **CORS Protection**: Configurable allowed origins
- **Request Timeouts**: Prevents long-running requests
- **Error Sanitization**: No sensitive data in error messages

## 🛠️ API Documentation

### Health Check
```
GET /api/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "perplexity_available": true
}
```

### Generate SQL
```
POST /api/generate-sql
```

Request:
```json
{
  "database_schema": "Table: users...",
  "question": "Show top users...",
  "context": null
}
```

Response (Success):
```json
{
  "response_type": "sql_query",
  "sql_query": "SELECT ...",
  "explanation": "This query...",
  "confidence_score": 0.95
}
```

Response (Clarification):
```json
{
  "response_type": "clarification",
  "message": "Need clarifications",
  "clarifications": [
    {
      "question_id": "q1",
      "question_text": "Which time period?",
      "options": ["Last 30 days", "Last 90 days"],
      "is_required": true
    }
  ]
}
```

## 🧪 Testing

### Manual Testing

1. **Test with example schema**: Click "Load Example" button
2. **Test clarifications**: Ask ambiguous questions like "Show recent orders"
3. **Test error handling**: Provide invalid schema or empty inputs
4. **Test SQL generation**: Ask specific, clear questions

### API Testing

Use the interactive API docs at `http://localhost:8000/docs`

## 📊 Monitoring & Observability

### Structured Logging

All logs follow structured format:
```
2024-10-22 18:00:00 | INFO | service | Message | {"key": "value"}
```

### Key Metrics to Monitor

- API response times
- Error rates by type
- Clarification request frequency
- SQL generation success rate

## 🔧 Configuration

### Backend Configuration (.env)

```bash
# Perplexity AI
PERPLEXITY_API_KEY=your_key_here

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### Model Configuration

Edit `backend/config/settings.py`:
- `PERPLEXITY_MODEL`: Model to use (default: llama-3.1-sonar-large-128k-online)
- `MAX_TOKENS`: Maximum response tokens
- `TEMPERATURE`: Generation temperature (0.0-1.0)

## 🚢 Deployment

### Backend Deployment

```bash
# Using uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Using gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### Frontend Deployment

```bash
# Build for production
npm run build

# Preview build
npm run preview

# Serve with nginx, Vercel, or Netlify
```

### Environment Variables for Production

- Set `DEBUG=False`
- Use proper CORS origins
- Enable HTTPS
- Set up monitoring and alerting
- Use secrets management (AWS Secrets Manager, etc.)

## 🤝 Contributing

This project follows coding best practices from:
`/Coding Best Practise/Coding Best Practise.md`

Key principles:
- Architecture thinking before coding
- Layered architecture pattern
- SOLID principles
- Comprehensive error handling
- Structured logging
- Security-first approach

## 📝 License

MIT License

## 🆘 Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify PERPLEXITY_API_KEY is set
- Check Python version (3.9+)

### Frontend won't connect to backend
- Verify backend is running
- Check CORS settings in backend
- Verify API_BASE_URL in frontend

### API returns errors
- Check API key validity
- Check Perplexity API status
- Review backend logs for details

### Clarifications not working
- Ensure you answer all required questions
- Check network tab for request/response
- Verify backend is processing context correctly

## 📧 Support

For issues or questions:
1. Check the troubleshooting guide
2. Review API documentation at `/docs`
3. Check backend logs for error details
4. Verify configuration settings
