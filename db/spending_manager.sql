DROP TABLE IF EXISTS budgets;
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS tags;
DROP TABLE IF EXISTS merchants;

CREATE TABLE merchants (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE CHECK (name <> ''),
    activated_merchant BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE CHECK (name <> ''),
    activated_tag BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE transactions (
    id SERIAL PRIMARY KEY,
    -- NUMERIC(10,2) holds up to 99,999,999.99; the old DECIMAL(6,2) stopped at 9,999.99.
    amount NUMERIC(10, 2) NOT NULL CHECK (amount >= 0),
    transaction_date DATE NOT NULL,
    merchant_id INT NOT NULL REFERENCES merchants(id),
    tag_id INT NOT NULL REFERENCES tags(id)
);

-- Postgres doesn't index foreign keys automatically; these support the
-- filter (WHERE tag_id / merchant_id) and sort/month (transaction_date) queries.
CREATE INDEX transactions_merchant_id_idx ON transactions (merchant_id);
CREATE INDEX transactions_tag_id_idx ON transactions (tag_id);
CREATE INDEX transactions_date_idx ON transactions (transaction_date);

-- One monthly limit per tag. Deleting a tag removes its budget.
CREATE TABLE budgets (
    tag_id INT PRIMARY KEY REFERENCES tags(id) ON DELETE CASCADE,
    monthly_limit NUMERIC(10, 2) NOT NULL CHECK (monthly_limit >= 0)
);
