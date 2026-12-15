CREATE TABLE members (
    member_id         SERIAL PRIMARY KEY,
    full_name         VARCHAR(120) NOT NULL,
    email             VARCHAR(150) UNIQUE NOT NULL,
    password_hash     VARCHAR(255) NOT NULL,
    member_type       VARCHAR(10)  NOT NULL CHECK (member_type IN ('STUDENT','TEACHER')),
    class_name        VARCHAR(20),
    max_books_allowed INT NOT NULL DEFAULT 2,
    is_active         BOOLEAN NOT NULL DEFAULT TRUE,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT chk_student_has_class
        CHECK (member_type = 'TEACHER' OR class_name IS NOT NULL)
);

CREATE TABLE books (
    book_id     SERIAL PRIMARY KEY,
    isbn        VARCHAR(20) UNIQUE,
    title       VARCHAR(200) NOT NULL,
    author      VARCHAR(150) NOT NULL,
    category    VARCHAR(50),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE book_copies (
    copy_id     SERIAL PRIMARY KEY,
    book_id     INT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
    barcode     VARCHAR(30) UNIQUE NOT NULL,
    status      VARCHAR(15) NOT NULL DEFAULT 'AVAILABLE'
                CHECK (status IN ('AVAILABLE','LOANED','LOST','DAMAGED'))
);

CREATE TABLE loans (
    loan_id     SERIAL PRIMARY KEY,
    copy_id     INT NOT NULL REFERENCES book_copies(copy_id),
    member_id   INT NOT NULL REFERENCES members(member_id),
    borrowed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    due_at      TIMESTAMPTZ NOT NULL,
    returned_at TIMESTAMPTZ,
    CONSTRAINT chk_due_after_borrow CHECK (due_at > borrowed_at)
);

CREATE INDEX idx_loans_member ON loans(member_id);
CREATE INDEX idx_loans_active ON loans(copy_id) WHERE returned_at IS NULL;
