/**
 * Main App Component
 * Orchestrates the SQL query generation flow
 */

import React, { useState, useEffect } from 'react';
import SchemaInput from './components/SchemaInput';
import QuestionInput from './components/QuestionInput';
import ResultDisplay from './components/ResultDisplay';
import { generateSQL, checkHealth } from './services/api';
import './styles/App.css';

function App() {
  const [schema, setSchema] = useState('');
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [context, setContext] = useState(null);
  const [healthStatus, setHealthStatus] = useState(null);

  // Check API health on mount
  useEffect(() => {
    const checkAPIHealth = async () => {
      try {
        const health = await checkHealth();
        setHealthStatus(health);
      } catch (error) {
        console.error('Health check failed:', error);
        setHealthStatus({ status: 'unhealthy' });
      }
    };

    checkAPIHealth();
  }, []);

  const handleGenerateSQL = async () => {
    if (!schema.trim() || !question.trim()) {
      setResult({
        response_type: 'error',
        error_message: 'Please provide both database schema and question',
        error_code: 'MISSING_INPUT',
      });
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const requestData = {
        database_schema: schema,
        question: question,
        context: context,
      };

      const response = await generateSQL(requestData);
      setResult(response);

      // Reset context after successful query generation
      if (response.response_type === 'sql_query') {
        setContext(null);
      }
    } catch (error) {
      setResult({
        response_type: 'error',
        error_message: error.message || 'Failed to generate SQL query',
        error_code: 'REQUEST_FAILED',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleClarificationSubmit = (clarificationContext) => {
    setContext(clarificationContext);
    // Automatically trigger a new request with clarifications
    setTimeout(() => {
      handleGenerateSQL();
    }, 100);
  };

  return (
    <div className="app">
      {/* Navigation */}
      <nav className="nav">
        <div className="nav-brand">
          <div className="nav-logo-icon">S</div>
          <span className="nav-logo">SQL Query Generator</span>
        </div>
        <div className="nav-actions">
          <a href="#" className="nav-link">Docs</a>
          <a href="#" className="nav-link">API</a>
          <button className="nav-button">Get Started</button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero">
        <h1>Transform Natural Language into SQL Queries</h1>
        <p>
          Powerful AI-powered tool that converts your questions into optimized SQL queries.
          Built for product managers and teams who need SQL without the complexity.
        </p>
        {healthStatus && (
          <div className={`status-badge ${healthStatus.status === 'healthy' ? 'healthy' : ''}`}>
            <span className="status-dot"></span>
            {healthStatus.status === 'healthy' ? 'API Connected' : 'API Disconnected'}
          </div>
        )}
      </section>

      {/* Main Content */}
      <main className="main">
        <div className="container">
          <SchemaInput schema={schema} onChange={setSchema} />
          <QuestionInput
            question={question}
            onChange={setQuestion}
            onSubmit={handleGenerateSQL}
            loading={loading}
          />
        </div>

        <ResultDisplay result={result} onClarificationSubmit={handleClarificationSubmit} />
      </main>

      {/* Footer */}
      <footer className="footer">
        <p>Built with Perplexity AI • Following Enterprise Best Practices</p>
      </footer>
    </div>
  );
}

export default App;
