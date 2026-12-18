from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.auth import require_librarian
from app.db import execute, fetch_all

router = APIRouter(prefix="/books", tags=["books"])


class BookIn(BaseModel):
    isbn: str | None = None
    title: str
    author: str
    category: str | None = None
    copies: int = 1


@router.get("")
def list_books():
    return fetch_all("SELECT * FROM books ORDER BY title")


@router.get("/search")
def search_books(q: str):
    return fetch_all(
        """SELECT book_id, title, author FROM books
           WHERE search_vector @@ plainto_tsquery('english', %s)
           ORDER BY title""",
        (q,),
    )


@router.post("", status_code=201)
def add_book(data: BookIn, user=Depends(require_librarian)):
    rows = execute(
        """INSERT INTO books (isbn, title, author, category)
           VALUES (%s,%s,%s,%s) RETURNING book_id""",
        (data.isbn, data.title, data.author, data.category),
    )
    book_id = rows[0]["book_id"]
    for i in range(data.copies):
        barcode = f"BC-{book_id}-{i+1:03d}"
        execute(
            "INSERT INTO book_copies (book_id, barcode) VALUES (%s, %s)",
            (book_id, barcode),
        )
    return {"book_id": book_id, "copies_created": data.copies}


@router.get("/{book_id}/copies")
def list_copies(book_id: int):
    return fetch_all(
        "SELECT copy_id, barcode, status FROM book_copies WHERE book_id=%s ORDER BY copy_id",
        (book_id,),
    )
