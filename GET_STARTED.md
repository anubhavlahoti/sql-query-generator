# 🚀 Get Started with SQL Query Generator

Welcome! This guide will get you up and running in **5 minutes**.

## What You're Building

A web application that converts natural language like:
> "Show me the top 5 users who spent the most money in the last 30 days"

Into SQL queries like:
```sql
SELECT u.username, u.email, SUM(o.total_amount) as total_spent
FROM users u
INNER JOIN orders o ON u.user_id = o.user_id
WHERE o.order_date >= NOW() - INTERVAL 30 DAY
GROUP BY u.user_id, u.username, u.email
ORDER BY total_spent DESC
LIMIT 5;
```

## Prerequisites (2 minutes)

1. **Get a Perplexity API Key**
   - Go to https://www.perplexity.ai/
   - Sign up and get your API key
   - Keep it handy for step 3

2. **Check Your System**
   ```bash
   python3 --version  # Should be 3.9+
   node --version     # Should be 18+
   ```

## Installation (3 minutes)

### Step 1: Setup Backend

```bash
# Navigate to backend
cd sql-query-generator/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
echo "PERPLEXITY_API_KEY=your-key-here" > .env
echo "HOST=0.0.0.0" >> .env
echo "PORT=8000" >> .env
echo "DEBUG=True" >> .env
echo "ALLOWED_ORIGINS=http://localhost:3000" >> .env

# Start backend
python main.py
```

✅ Backend running at http://localhost:8000

### Step 2: Setup Frontend

**Open a new terminal**

```bash
# Navigate to frontend
cd sql-query-generator/frontend

# Install dependencies
npm install

# Start frontend
npm run dev
```

✅ Frontend running at http://localhost:3000

## Your First Query (30 seconds)

1. Open http://localhost:3000
2. Click **"Load Example"** button
3. Enter question: `Show me all users with their order count`
4. Click **"Generate SQL Query"**
5. 🎉 See your SQL query!

## What Just Happened?

```
Your Question
     ↓
Frontend validates input
     ↓
Sends to Backend API
     ↓
Backend validates schema & question
     ↓
Checks for ambiguities
     ↓
Calls Perplexity AI
     ↓
Parses AI response
     ↓
Returns SQL query
     ↓
Frontend displays result
```

## Troubleshooting

### Backend won't start?

```bash
# Check if port 8000 is free
lsof -i :8000

# Try different port
# Edit .env: PORT=8001
```

### "API Disconnected" in frontend?

1. Check backend terminal - should show "Uvicorn running..."
2. Verify `.env` has `PERPLEXITY_API_KEY`
3. Check http://localhost:8000/api/health

### "Module not found" error?

```bash
# Ensure virtual environment is activated
which python  # Should show venv/bin/python

# Reinstall if needed
pip install -r requirements.txt
```

## Next Steps

📚 **Learn More:**
- Read `README.md` for complete documentation
- Check `ARCHITECTURE.md` for system design
- Review `PROJECT_SUMMARY.md` for overview

🧪 **Try These:**
- Ask: "Show recent orders" → See clarification system
- Test with your own database schema
- Explore API at http://localhost:8000/docs

🔧 **Customize:**
- Modify prompts in `backend/services/perplexity_service.py`
- Change UI in `frontend/src/components/`
- Add validation rules in `backend/utils/validators.py`

## Quick Reference

| Task | Command |
|------|---------|
| Start backend | `cd backend && python main.py` |
| Start frontend | `cd frontend && npm run dev` |
| View API docs | http://localhost:8000/docs |
| Check health | http://localhost:8000/api/health |
| View logs | Check backend terminal |

## File Structure Overview

```
sql-query-generator/
├── backend/              # Python FastAPI server
│   ├── api/             # HTTP endpoints
│   ├── services/        # Business logic + AI
│   ├── models/          # Data validation
│   ├── utils/           # Helpers
│   └── main.py          # Start here
│
├── frontend/            # React web app
│   └── src/
│       ├── components/  # UI components
│       ├── services/    # API calls
│       └── App.jsx      # Main app
│
└── Documentation
    ├── GET_STARTED.md   # ← You are here
    ├── README.md        # Full documentation
    ├── SETUP_GUIDE.md   # Detailed setup
    └── ARCHITECTURE.md  # System design
```

## Features You Can Try

### 1. Basic SQL Generation
Question: `List all users`
Expected: Simple SELECT query

### 2. Joins
Question: `Show users with their order totals`
Expected: JOIN between users and orders

### 3. Aggregations
Question: `Top 10 products by sales`
Expected: GROUP BY with ORDER BY

### 4. Clarification System
Question: `Show recent orders`
Expected: System asks for time period

### 5. Complex Queries
Question: `Users who made purchases in last 30 days but not in last 7 days`
Expected: Complex WHERE with date conditions

## Understanding the Code

### Backend Flow

**1. Request arrives** at `api/routes.py`
```python
@router.post("/generate-sql")
async def generate_sql(request: QueryRequest):
    # Validates input automatically (Pydantic)
```

**2. Service processes** in `services/perplexity_service.py`
```python
def generate_sql_query(schema, question, context):
    # Validates
    # Detects ambiguities
    # Calls Perplexity AI
    # Returns result
```

**3. Response sent** back through API

### Frontend Flow

**1. User inputs** in components
```jsx
<SchemaInput onChange={setSchema} />
<QuestionInput onSubmit={handleGenerate} />
```

**2. API call** via `services/api.js`
```javascript
const response = await generateSQL(request);
```

**3. Result displayed** in `ResultDisplay.jsx`

## Tips for Success

### Writing Good Questions

✅ **Good:**
- "Show top 5 users by order total in last 30 days"
- "List products with price greater than $100"
- "Count orders per user for active users"

❌ **Ambiguous:**
- "Show recent stuff" (What is recent?)
- "Top users" (Top by what? How many?)
- "Some orders" (Which orders?)

### Database Schema Format

✅ **Good:**
```
Table: users
- user_id (INT, PRIMARY KEY)
- name (VARCHAR)

Table: orders
- order_id (INT, PRIMARY KEY)
- user_id (INT, FOREIGN KEY -> users.user_id)
```

❌ **Bad:**
```
users table has id and name
orders has stuff
```

## Common Use Cases

### 1. Analytics Queries
"Show monthly sales trends for last 6 months"

### 2. Reporting
"Generate report of top customers by revenue"

### 3. Data Exploration
"Find users who haven't logged in for 90 days"

### 4. Performance Analysis
"Show products with low stock levels"

### 5. Business Intelligence
"Compare this month's sales to last month"

## Development Tips

### Hot Reload

- **Backend**: Changes auto-reload when `DEBUG=True`
- **Frontend**: Vite updates instantly

### Debugging

```bash
# Backend logs show:
INFO | Calling Perplexity API
INFO | SQL query generated successfully

# Frontend console (F12) shows:
API Request: POST /api/generate-sql
API Response: 200
```

### Making Changes

**Want to modify the AI prompt?**
→ Edit `backend/services/perplexity_service.py` → `_build_system_prompt()`

**Want to change validation rules?**
→ Edit `backend/utils/validators.py`

**Want to modify UI?**
→ Edit files in `frontend/src/components/`

## Performance

Expected timings:
- Input validation: <10ms
- Ambiguity detection: <50ms
- AI response: 2-5 seconds
- Total: 2-6 seconds

## Security Notes

This application includes:
- ✅ Input validation
- ✅ SQL injection prevention
- ✅ API key protection
- ✅ CORS security
- ✅ Request timeouts

For production, also add:
- Rate limiting
- User authentication
- Audit logging
- HTTPS

## Getting Help

1. **Check the docs**: README.md, SETUP_GUIDE.md
2. **API explorer**: http://localhost:8000/docs
3. **Check logs**: Backend terminal shows detailed info
4. **Browser console**: F12 for frontend errors

## What's Next?

Now that you're up and running:

1. ✅ Test with your own database schemas
2. ✅ Try complex queries
3. ✅ Explore the clarification system
4. ✅ Review the code to understand architecture
5. ✅ Read ARCHITECTURE.md for design details

---

**Ready to build something awesome! 🚀**

Questions? Check the comprehensive guides:
- `README.md` - Full documentation
- `SETUP_GUIDE.md` - Detailed setup
- `ARCHITECTURE.md` - System design
- `PROJECT_SUMMARY.md` - Overview
