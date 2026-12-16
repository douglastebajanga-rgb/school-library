from typing import Optional
import bcrypt
from fastapi import FastAPI, HTTPException, status
from psycopg2 import errors
from pydantic import BaseModel, Field
from app.db import execute, fetch_all, get_conn, release_conn

app = FastAPI(title="School Library API")


class BookCreate(BaseModel):
    isbn: Optional[str] = Field(default=None, max_length=20)
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=150)
    category: Optional[str] = Field(default=None, max_length=50)


class CopyCreate(BaseModel):
    barcode: str = Field(..., min_length=1, max_length=30)
    status: str = Field(default="AVAILABLE", pattern="^(AVAILABLE|LOANED|LOST|DAMAGED)$")


class MemberCreate(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=6, max_length=128)
    member_type: str = Field(..., pattern="^(STUDENT|TEACHER)$")
    class_name: Optional[str] = Field(default=None, max_length=20)
    max_books_allowed: int = Field(default=2, ge=1, le=20)


class LoanCreate(BaseModel):
    member_id: int = Field(..., ge=1)
    copy_id: int = Field(..., ge=1)
    due_days: int = Field(default=14, ge=1, le=90)


@app.get("/health")
def health():
    result = fetch_all("SELECT NOW() as now")
    return {"status": "ok", "db_time": result[0]["now"]}


@app.get("/books")
def list_books():
    return fetch_all(
        """
        SELECT
            b.book_id,
            b.isbn,
            b.title,
            b.author,
            b.category,
            b.created_at,
            COUNT(c.copy_id) AS total_copies,
            COUNT(c.copy_id) FILTER (WHERE c.status = 'AVAILABLE') AS available_copies
        FROM books b
        LEFT JOIN book_copies c ON c.book_id = b.book_id
        GROUP BY b.book_id
        ORDER BY b.title
        """
    )


@app.get("/books/{book_id}")
def get_book(book_id: int):
    rows = fetch_all(
        """
        SELECT
            b.book_id,
            b.isbn,
            b.title,
            b.author,
            b.category,
            b.created_at,
            COUNT(c.copy_id) AS total_copies,
            COUNT(c.copy_id) FILTER (WHERE c.status = 'AVAILABLE') AS available_copies
        FROM books b
        LEFT JOIN book_copies c ON c.book_id = b.book_id
        WHERE b.book_id = %s
        GROUP BY b.book_id
        """,
        (book_id,),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return rows[0]


@app.post("/books", status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
    try:
        rows = execute(
            """
            INSERT INTO books (isbn, title, author, category)
            VALUES (%s, %s, %s, %s)
            RETURNING book_id, isbn, title, author, category, created_at
            """,
            (book.isbn, book.title.strip(), book.author.strip(), book.category),
        )
        return rows[0]
    except errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with that ISBN already exists",
        )


@app.get("/books/{book_id}/copies")
def list_book_copies(book_id: int):
    books = fetch_all("SELECT book_id FROM books WHERE book_id = %s", (book_id,))
    if not books:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return fetch_all(
        """
        SELECT copy_id, book_id, barcode, status
        FROM book_copies
        WHERE book_id = %s
        ORDER BY copy_id
        """,
        (book_id,),
    )


@app.post("/books/{book_id}/copies", status_code=status.HTTP_201_CREATED)
def create_book_copy(book_id: int, copy: CopyCreate):
    books = fetch_all("SELECT book_id FROM books WHERE book_id = %s", (book_id,))
    if not books:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    try:
        rows = execute(
            """
            INSERT INTO book_copies (book_id, barcode, status)
            VALUES (%s, %s, %s)
            RETURNING copy_id, book_id, barcode, status
            """,
            (book_id, copy.barcode.strip(), copy.status),
        )
        return rows[0]
    except errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Barcode already exists",
        )


@app.get("/members")
def list_members():
    return fetch_all(
        """
        SELECT
            member_id,
            full_name,
            email,
            member_type,
            class_name,
            max_books_allowed,
            is_active,
            created_at
        FROM members
        ORDER BY member_id
        """
    )


@app.get("/members/{member_id}")
def get_member(member_id: int):
    rows = fetch_all(
        """
        SELECT
            member_id,
            full_name,
            email,
            member_type,
            class_name,
            max_books_allowed,
            is_active,
            created_at
        FROM members
        WHERE member_id = %s
        """,
        (member_id,),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
    return rows[0]


@app.post("/members", status_code=status.HTTP_201_CREATED)
def create_member(member: MemberCreate):
    if member.member_type == "STUDENT" and not (member.class_name and member.class_name.strip()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="class_name is required for STUDENT members",
        )
    password_hash = bcrypt.hashpw(
        member.password.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")
    try:
        rows = execute(
            """
            INSERT INTO members (
                full_name,
                email,
                password_hash,
                member_type,
                class_name,
                max_books_allowed
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING
                member_id,
                full_name,
                email,
                member_type,
                class_name,
                max_books_allowed,
                is_active,
                created_at
            """,
            (
                member.full_name.strip(),
                member.email.strip().lower(),
                password_hash,
                member.member_type,
                member.class_name.strip() if member.class_name else None,
                member.max_books_allowed,
            ),
        )
        return rows[0]
    except errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A member with that email already exists",
        )
    except errors.CheckViolation as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid member data: {exc.pgerror}",
        )


@app.get("/loans")
def list_loans(active_only: bool = False):
    where_clause = "WHERE l.returned_at IS NULL" if active_only else ""
    return fetch_all(
        f"""
        SELECT
            l.loan_id,
            l.member_id,
            m.full_name AS member_name,
            l.copy_id,
            c.barcode,
            b.title AS book_title,
            l.borrowed_at,
            l.due_at,
            l.returned_at
        FROM loans l
        JOIN members m ON m.member_id = l.member_id
        JOIN book_copies c ON c.copy_id = l.copy_id
        JOIN books b ON b.book_id = c.book_id
        {where_clause}
        ORDER BY l.loan_id DESC
        """
    )


@app.post("/loans", status_code=status.HTTP_201_CREATED)
def create_loan(payload: LoanCreate):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT member_id, max_books_allowed, is_active
                FROM members
                WHERE member_id = %s
                """,
                (payload.member_id,),
            )
            member = cur.fetchone()
            if not member:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
            _, max_allowed, is_active = member
            if not is_active:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Member account is inactive")

            cur.execute(
                """
                SELECT COUNT(*)
                FROM loans
                WHERE member_id = %s AND returned_at IS NULL
                """,
                (payload.member_id,),
            )
            active_count = cur.fetchone()[0]
            if active_count >= max_allowed:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Member has reached maximum active loans",
                )

            cur.execute(
                """
                SELECT copy_id, status
                FROM book_copies
                WHERE copy_id = %s
                FOR UPDATE
                """,
                (payload.copy_id,),
            )
            copy = cur.fetchone()
            if not copy:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Copy not found")
            _, copy_status = copy
            if copy_status != "AVAILABLE":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Copy is not available (status: {copy_status})",
                )

            cur.execute(
                """
                INSERT INTO loans (member_id, copy_id, due_at)
                VALUES (%s, %s, NOW() + (%s || ' days')::interval)
                RETURNING loan_id, member_id, copy_id, borrowed_at, due_at, returned_at
                """,
                (payload.member_id, payload.copy_id, payload.due_days),
            )
            loan_row = cur.fetchone()

            cur.execute(
                """
                UPDATE book_copies
                SET status = 'LOANED'
                WHERE copy_id = %s
                """,
                (payload.copy_id,),
            )
            conn.commit()
            return {
                "loan_id": loan_row[0],
                "member_id": loan_row[1],
                "copy_id": loan_row[2],
                "borrowed_at": loan_row[3],
                "due_at": loan_row[4],
                "returned_at": loan_row[5],
            }
    except HTTPException:
        conn.rollback()
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        release_conn(conn)


@app.post("/loans/{loan_id}/return")
def return_loan(loan_id: int):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT loan_id, copy_id, returned_at
                FROM loans
                WHERE loan_id = %s
                FOR UPDATE
                """,
                (loan_id,),
            )
            loan = cur.fetchone()
            if not loan:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")
            _, copy_id, returned_at = loan
            if returned_at is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Loan has already been returned",
                )

            cur.execute(
                """
                UPDATE loans
                SET returned_at = NOW()
                WHERE loan_id = %s
                RETURNING loan_id, member_id, copy_id, borrowed_at, due_at, returned_at
                """,
                (loan_id,),
            )
            updated_loan = cur.fetchone()

            cur.execute(
                """
                UPDATE book_copies
                SET status = 'AVAILABLE'
                WHERE copy_id = %s
                """,
                (copy_id,),
            )
            conn.commit()
            return {
                "loan_id": updated_loan[0],
                "member_id": updated_loan[1],
                "copy_id": updated_loan[2],
                "borrowed_at": updated_loan[3],
                "due_at": updated_loan[4],
                "returned_at": updated_loan[5],
            }
    except HTTPException:
        conn.rollback()
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        release_conn(conn)
