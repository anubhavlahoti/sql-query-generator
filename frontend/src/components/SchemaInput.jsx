/**
 * Schema Input Component
 * Handles database schema input with validation
 */

import React from 'react';

const EXAMPLE_SCHEMA = `Table: users
- user_id (INT, PRIMARY KEY)
- username (VARCHAR)
- email (VARCHAR)
- created_at (TIMESTAMP)

Table: orders
- order_id (INT, PRIMARY KEY)
- user_id (INT, FOREIGN KEY -> users.user_id)
- total_amount (DECIMAL)
- order_date (TIMESTAMP)`;

const SchemaInput = ({ schema, onChange }) => {
  const handleLoadExample = () => {
    onChange(EXAMPLE_SCHEMA);
  };

  return (
    <div className="card">
      <h2>
        Database Schema
        <button
          type="button"
          className="btn btn-outline"
          onClick={handleLoadExample}
        >
          Load Example
        </button>
      </h2>

      <div className="form-group">
        <label className="form-label">
          Enter your database schema structure
        </label>
        <textarea
          className="form-textarea"
          value={schema}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Table: users&#10;- user_id (INT, PRIMARY KEY)&#10;- username (VARCHAR)&#10;- email (VARCHAR)"
          style={{ minHeight: '300px' }}
        />
        <span className="form-hint">
          Define your tables, columns, and relationships
        </span>
      </div>
    </div>
  );
};

export default SchemaInput;
