CREATE TABLE IF NOT EXISTS books (
    book_id     SERIAL PRIMARY KEY,
    isbn        VARCHAR(20) UNIQUE,
    title       VARCHAR(255) NOT NULL,
    author      VARCHAR(255) NOT NULL,
    category    VARCHAR(50),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS book_copies (
    copy_id     SERIAL PRIMARY KEY,
    book_id     INT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
    barcode     VARCHAR(30) UNIQUE NOT NULL,
    status      VARCHAR(15) NOT NULL DEFAULT 'AVAILABLE'
                CHECK (status IN ('AVAILABLE', 'LOANED', 'LOST', 'DAMAGED'))
);

CREATE TABLE IF NOT EXISTS members (
    member_id   SERIAL PRIMARY KEY,
    member_code VARCHAR(50) NOT NULL UNIQUE,
    full_name   VARCHAR(150) NOT NULL,
    member_type VARCHAR(20) NOT NULL DEFAULT 'student',
    status      VARCHAR(20) NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id     SERIAL PRIMARY KEY,
    copy_id     INT NOT NULL REFERENCES book_copies(copy_id),
    member_id   INT NOT NULL REFERENCES members(member_id),
    borrowed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    due_at      TIMESTAMPTZ NOT NULL,
    returned_at TIMESTAMPTZ,
    CONSTRAINT chk_due_after_borrow CHECK (due_at > borrowed_at)
);

CREATE TABLE IF NOT EXISTS fines (
    fine_id     SERIAL PRIMARY KEY,
    loan_id     INT NOT NULL UNIQUE REFERENCES loans(loan_id),
    amount      NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    paid        BOOLEAN NOT NULL DEFAULT FALSE,
    paid_at     TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_loans_member ON loans(member_id);
CREATE INDEX IF NOT EXISTS idx_loans_active ON loans(copy_id) WHERE returned_at IS NULL;
