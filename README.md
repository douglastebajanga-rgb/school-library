# School Library Management System

School library management API built with **FastAPI** and **PostgreSQL**.

## Highlights
- **JWT authentication** with STUDENT / TEACHER roles
- **Per-copy inventory** — every physical copy is tracked by barcode
- **Borrow limits** enforced per member type (2 students / 5 teachers)
- **Database-level logic**: `fn_calculate_fine()`, `trg_loan_status`, `v_overdue_loans`, and full-text search via `tsvector` + GIN index

## Setup
1. Database: `createdb school_library`, then from `backend/` run `./run_sql.sh school_library`.
2. Environment: `cp .env.example .env` and set `DATABASE_URL`, `JWT_SECRET`, and `JWT_ALGORITHM`.
3. Python env: create `.venv`, install `requirements.txt`, and run `python -m uvicorn app.main:app --reload`.
4. Swagger UI: `http://localhost:8000/docs` (seed librarian: `carol@school.edu` / `password123`).
