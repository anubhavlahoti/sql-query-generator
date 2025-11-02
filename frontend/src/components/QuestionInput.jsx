/**
 * Question Input Component
 * Handles natural language question input
 */

import React from 'react';

const QuestionInput = ({ question, onChange, onSubmit, loading }) => {
  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit();
  };

  return (
    <div className="card">
      <h2>Your Question</h2>

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">
            Ask a question in natural language
          </label>
          <textarea
            className="form-textarea"
            value={question}
            onChange={(e) => onChange(e.target.value)}
            placeholder="e.g., Show me the top 5 users by total order amount in the last 30 days"
            style={{ minHeight: '150px' }}
            disabled={loading}
          />
          <span className="form-hint">
            Be as specific as possible for better results
          </span>
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          disabled={loading || !question.trim()}
          style={{ width: '100%' }}
        >
          {loading ? (
            <>
              <span className="spinner"></span>
              Generating SQL...
            </>
          ) : (
            'Generate SQL Query'
          )}
        </button>
      </form>
    </div>
  );
};

export default QuestionInput;
