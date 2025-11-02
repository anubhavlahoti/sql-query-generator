/**
 * Result Display Component
 * Displays SQL query results or clarification requests
 */

import React, { useState } from 'react';

const ResultDisplay = ({ result, onClarificationSubmit }) => {
  const [clarificationAnswers, setClarificationAnswers] = useState({});
  const [copiedText, setCopiedText] = useState(false);

  if (!result) {
    return null;
  }

  const handleCopy = () => {
    if (result.response_type === 'sql_query' && result.sql_query) {
      navigator.clipboard.writeText(result.sql_query);
      setCopiedText(true);
      setTimeout(() => setCopiedText(false), 2000);
    }
  };

  const handleClarificationAnswer = (questionId, answer) => {
    setClarificationAnswers((prev) => ({
      ...prev,
      [questionId]: answer,
    }));
  };

  const handleSubmitClarifications = () => {
    const context = {
      clarifications: Object.entries(clarificationAnswers).map(([id, answer]) => ({
        question_id: id,
        answer: answer,
      })),
    };
    onClarificationSubmit(context);
  };

  // Error Response
  if (result.response_type === 'error') {
    return (
      <div className="card result-container">
        <div className="alert alert-error">
          <h3>⚠️ Error</h3>
          <p>{result.error_message}</p>
          {result.error_code && (
            <small className="mt-1" style={{ display: 'block' }}>
              Error Code: {result.error_code}
            </small>
          )}
        </div>
      </div>
    );
  }

  // Clarification Request
  if (result.response_type === 'clarification') {
    return (
      <div className="card result-container">
        <div className="alert alert-warning">
          <h3>💭 Clarification Needed</h3>
          <p>{result.message}</p>
        </div>

        <div className="clarifications">
          {result.clarifications.map((clarification) => (
            <div key={clarification.question_id} className="clarification-item">
              <h4>
                {clarification.question_text}
                {clarification.is_required && (
                  <span style={{ color: 'var(--error-color)' }}> *</span>
                )}
              </h4>

              {clarification.options && clarification.options.length > 0 ? (
                <div className="options">
                  {clarification.options.map((option, idx) => (
                    <button
                      key={idx}
                      className={`option-button ${
                        clarificationAnswers[clarification.question_id] === option
                          ? 'selected'
                          : ''
                      }`}
                      onClick={() =>
                        handleClarificationAnswer(clarification.question_id, option)
                      }
                    >
                      {option}
                    </button>
                  ))}
                </div>
              ) : (
                <input
                  type="text"
                  className="form-input"
                  placeholder="Enter your answer..."
                  value={clarificationAnswers[clarification.question_id] || ''}
                  onChange={(e) =>
                    handleClarificationAnswer(
                      clarification.question_id,
                      e.target.value
                    )
                  }
                  style={{ marginTop: '0.5rem' }}
                />
              )}
            </div>
          ))}
        </div>

        <button
          className="btn btn-primary"
          onClick={handleSubmitClarifications}
          disabled={
            result.clarifications.filter((c) => c.is_required).length >
            Object.keys(clarificationAnswers).length
          }
          style={{ marginTop: '1rem', width: '100%' }}
        >
          Submit Clarifications
        </button>
      </div>
    );
  }

  // SQL Query Result
  if (result.response_type === 'sql_query') {
    return (
      <div className="card result-container">
        <div className="alert alert-success">
          <h3>✓ SQL Query Generated Successfully</h3>
          {result.confidence_score && (
            <small>
              Confidence Score: {(result.confidence_score * 100).toFixed(0)}%
            </small>
          )}
        </div>

        <div style={{ position: 'relative' }}>
          <div className="sql-output">
            <button
              className="copy-button"
              onClick={handleCopy}
              title="Copy to clipboard"
            >
              {copiedText ? '✓ Copied!' : 'Copy'}
            </button>
            <pre>{result.sql_query}</pre>
          </div>
        </div>

        {result.explanation && (
          <div className="explanation">
            <h3>Explanation</h3>
            <p>{result.explanation}</p>
          </div>
        )}
      </div>
    );
  }

  return null;
};

export default ResultDisplay;
