# School Library Management System

Intermediate-level library management API built with **FastAPI** and **PostgreSQL**[cite: 1].

## Highlights
- **JWT authentication** with STUDENT / TEACHER roles[cite: 1]
- **Per-copy inventory** — every physical copy is tracked by barcode[cite: 1]
- **Borrow limits** enforced per member type (2 students / 5 teachers)[cite: 1]
- **Database-level logic**: `fn_calculate_fine()`, `trg_loan_status`, `v_overdue_loans`, and full-text search via `tsvector` + GIN index[cite: 1]

## Setup
1. Database: `createdb school_library`, then from `backend/` run `./run_sql.sh school_library`[cite: 1].
2. Environment: `cp .env.example .env` and set `DATABASE_URL`, `JWT_SECRET`, and `JWT_ALGORITHM`[cite: 1].
3. Python env: create `.venv`, install `requirements.txt`, and run `python -m uvicorn app.main:app --reload`[cite: 1].
4. Swagger UI: `http://localhost:8000/docs` (seed librarian: `carol@school.edu` / `password123`)[cite: 1].
