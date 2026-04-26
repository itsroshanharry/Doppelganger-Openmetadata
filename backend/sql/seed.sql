-- Create schemas
CREATE SCHEMA IF NOT EXISTS production;
CREATE SCHEMA IF NOT EXISTS sandbox;

-- Seed PII table in production
CREATE TABLE IF NOT EXISTS production.users_financial_data (
    user_id     SERIAL PRIMARY KEY,
    full_name   VARCHAR(100),
    email       VARCHAR(150),
    phone       VARCHAR(20),
    age         INTEGER,
    country     VARCHAR(50),
    account_balance DECIMAL(12, 2),
    credit_score    INTEGER,
    created_at  TIMESTAMP DEFAULT NOW()
);

-- Insert 50 rows of fake prod data
INSERT INTO production.users_financial_data
    (full_name, email, phone, age, country, account_balance, credit_score)
SELECT
    'User_' || gs,
    'user' || gs || '@acme.com',
    '+91-' || (9000000000 + gs)::TEXT,
    18 + (gs % 50),
    CASE WHEN gs % 3 = 0 THEN 'IN' WHEN gs % 3 = 1 THEN 'US' ELSE 'GB' END,
    ROUND((RANDOM() * 50000)::NUMERIC, 2),
    550 + (gs % 300)
FROM generate_series(1, 50) AS gs;
