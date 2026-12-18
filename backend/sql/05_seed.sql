-- Password for all seed users is "password123" (bcrypt hash)
INSERT INTO members (full_name, email, password_hash, member_type, class_name, max_books_allowed) VALUES
('Alice Student', 'alice@school.edu', '$2b$12$HuSOns1Luyk10FljQvIYQedtHQ0A5X4xOPZ5vbNmXfre42u3tVLAO', 'STUDENT', '10A', 2),
('Bob Student',   'bob@school.edu',   '$2b$12$HuSOns1Luyk10FljQvIYQedtHQ0A5X4xOPZ5vbNmXfre42u3tVLAO', 'STUDENT', '10B', 2),
('Ms. Carol',     'carol@school.edu', '$2b$12$HuSOns1Luyk10FljQvIYQedtHQ0A5X4xOPZ5vbNmXfre42u3tVLAO', 'TEACHER', NULL, 5);

INSERT INTO books (isbn, title, author, category) VALUES
('978-0439708180', 'Harry Potter and the Sorcerer''s Stone', 'J.K. Rowling', 'Fantasy'),
('978-0061120084', 'To Kill a Mockingbird', 'Harper Lee', 'Classic'),
('978-0141439518', 'Pride and Prejudice', 'Jane Austen', 'Classic');

INSERT INTO book_copies (book_id, barcode, status) VALUES
(1, 'BC-HP-001', 'AVAILABLE'),
(1, 'BC-HP-002', 'AVAILABLE'),
(2, 'BC-TK-001', 'AVAILABLE'),
(3, 'BC-PP-001', 'AVAILABLE');
