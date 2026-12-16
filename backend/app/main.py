from typing import Optional
from fastapi import FastAPI, HTTPException, status
from psycopg2 import errors
from pydantic import BaseModel, Field
from app.db import execute, fetch_all

app = FastAPI(title="School Library API")


class BookCreate(BaseModel):
    isbn: Optional[str] = Field(default=None, max_length=20)
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=150)
    category: Optional[str] = Field(default=None, max_length=50)


class CopyCreate(BaseModel):
    barcode: str = Field(..., min_length=1, max_length=30)
    status: str = Field(default="AVAILABLE", pattern="^(AVAILABLE|LOANED|LOST|DAMAGED)$")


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
