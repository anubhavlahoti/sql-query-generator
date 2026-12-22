# Setup Guide

Complete setup instructions for the SQL Query Generator application.

## Prerequisites

Before starting, ensure you have:

- ✅ Python 3.9 or higher
- ✅ Node.js 18 or higher
- ✅ npm or yarn package manager
- ✅ Perplexity API key ([Get one here](https://www.perplexity.ai/))

## Step-by-Step Setup

### 1. Clone or Navigate to Project

```bash
cd sql-query-generator
```

### 2. Backend Setup

#### 2.1 Navigate to Backend Directory

```bash
cd backend
```

#### 2.2 Create Python Virtual Environment

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

#### 2.3 Install Python Dependencies

```bash
pip install -r requirements.txt
```

Expected output:
```
Successfully installed fastapi-0.104.1 uvicorn-0.24.0 pydantic-2.5.0 ...
```

#### 2.4 Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` in your text editor:
   ```bash
   nano .env  # or use your preferred editor
   ```

3. Add your Perplexity API key:
   ```bash
   PERPLEXITY_API_KEY=pplx-your-actual-api-key-here
   HOST=0.0.0.0
   PORT=8000
   DEBUG=True
   ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
   ```

4. Save and close the file

#### 2.5 Verify Backend Setup

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ **Backend is now running!**

Open http://localhost:8000/docs to see the API documentation.

### 3. Frontend Setup

Open a **new terminal window** (keep backend running).

#### 3.1 Navigate to Frontend Directory

```bash
cd sql-query-generator/frontend
```

#### 3.2 Install Node Dependencies

```bash
npm install
```

Expected output:
```
added 200 packages in 15s
```

#### 3.3 Start Development Server

```bash
npm run dev
```

You should see:
```
  VITE v5.0.0  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

✅ **Frontend is now running!**

Open http://localhost:3000 in your browser.

## Verification Checklist

After setup, verify everything works:

### Backend Verification

1. **Health Check:**
   ```bash
   curl http://localhost:8000/api/health
   ```

   Expected response:
   ```json
   {
     "status": "healthy",
     "version": "1.0.0",
     "perplexity_available": true
   }
   ```

2. **API Documentation:**
   - Visit http://localhost:8000/docs
   - You should see interactive API documentation

### Frontend Verification

1. **Application Loads:**
   - Visit http://localhost:3000
   - You should see "SQL Query Generator" header
   - Two input panels should be visible

2. **Health Status:**
   - Top right should show "API Connected" with green dot

3. **Load Example:**
   - Click "Load Example" button
   - Schema should populate with example data

## Testing the Application

### Quick Test

1. **Load Example Schema:**
   - Click "Load Example" button in the Schema section

2. **Enter a Question:**
   ```
   Show me the top 5 users by total order amount
   ```

3. **Generate Query:**
   - Click "Generate SQL Query" button
   - Wait for response (3-5 seconds)
   - SQL query should appear below

### Test Clarification Flow

1. **Ask an Ambiguous Question:**
   ```
   Show me recent orders
   ```

2. **Answer Clarifications:**
   - System will ask about time period
   - Select an option or enter answer
   - Click "Submit Clarifications"

3. **Get Final Query:**
   - SQL query will be generated based on your clarifications

## Writing Good Questions

Specific questions give better SQL. Vague ones trigger the clarification step.

| Clear | Ambiguous |
|-------|-----------|
| Show top 5 users by order total in last 30 days | Top users (by what? how many?) |
| List products with price greater than $100 | Some orders (which ones?) |
| Count orders per user for active users | Show recent stuff (what is recent?) |

Describe your schema one table at a time, with keys marked:

```
Table: users
- user_id (INT, PRIMARY KEY)
- name (VARCHAR)

Table: orders
- order_id (INT, PRIMARY KEY)
- user_id (INT, FOREIGN KEY -> users.user_id)
```

## Customizing

| To change | Edit |
|-----------|------|
| AI prompt | `backend/services/perplexity_service.py` |
| Validation rules | `backend/utils/validators.py` |
| UI | `frontend/src/components/` |

## Common Setup Issues

### Backend Issues

#### Port 8000 Already in Use

**Solution:**
```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process or use different port
# Edit .env: PORT=8001
```

#### Perplexity API Key Error

**Error:** `PERPLEXITY_API_KEY is required`

**Solution:**
- Verify `.env` file exists in `backend/` directory
- Check API key is correctly set without quotes
- Restart the backend server

#### Module Not Found Error

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Frontend Issues

#### Port 3000 Already in Use

**Solution:**
```bash
# Vite will automatically try port 3001
# Or kill the process using port 3000
```

#### Cannot Connect to Backend

**Error:** API requests failing, "API Disconnected" status

**Solution:**
1. Verify backend is running on port 8000
2. Check CORS settings in `backend/.env`
3. Check browser console for errors
4. Verify no firewall blocking localhost

#### npm install Fails

**Solution:**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

## Development Workflow

### Starting Both Servers

**Terminal 1 (Backend):**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

### Stopping Servers

- **Backend:** Press `Ctrl+C` in backend terminal
- **Frontend:** Press `Ctrl+C` in frontend terminal

### Making Changes

**Backend Changes:**
- Code changes auto-reload if `DEBUG=True`
- No restart needed for most changes

**Frontend Changes:**
- Vite hot-reload active
- Changes appear immediately in browser

## Environment Variables Reference

### Backend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| PERPLEXITY_API_KEY | Perplexity AI API key | - | ✅ Yes |
| HOST | Server host | 0.0.0.0 | No |
| PORT | Server port | 8000 | No |
| DEBUG | Debug mode | False | No |
| ALLOWED_ORIGINS | CORS allowed origins | localhost:3000 | No |

## Next Steps

After successful setup:

1. **Read the README.md** for detailed usage instructions
2. **Review ARCHITECTURE.md** to understand the system design
3. **Explore the API docs** at http://localhost:8000/docs
4. **Try different queries** to test the system
5. **Review the code** to understand implementation

## Getting Help

If you encounter issues:

1. **Check logs:** Backend terminal shows detailed logs
2. **Browser console:** Check for frontend errors (F12)
3. **API docs:** Test endpoints at http://localhost:8000/docs
4. **Health check:** Verify backend is healthy
5. **Review this guide:** Check common issues section

## Production Deployment

For production deployment, see the **Deployment** section in README.md.

Key changes for production:
- Set `DEBUG=False`
- Use production WSGI server
- Enable HTTPS
- Set up proper CORS origins
- Use secrets manager for API keys
- Enable monitoring and logging
