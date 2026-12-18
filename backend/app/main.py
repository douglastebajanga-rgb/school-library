from fastapi import Depends, FastAPI
from app.auth import require_librarian
from app.db import fetch_all
from app.routes_auth import router as auth_router
from app.routes_books import router as books_router
from app.routes_loans import router as loans_router

app = FastAPI(title="School Library API", version="1.0.0")
app.include_router(auth_router)
app.include_router(books_router)
app.include_router(loans_router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "db_time": fetch_all("SELECT NOW() AS now")[0]["now"]}


@app.get("/reports/overdue", tags=["reports"])
def overdue(user=Depends(require_librarian)):
    return fetch_all("SELECT * FROM v_overdue_loans ORDER BY days_overdue DESC")
