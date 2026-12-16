from fastapi import FastAPI
from app.db import fetch_all

app = FastAPI(title="School Library API")


@app.get("/health")
def health():
    result = fetch_all("SELECT NOW() as now")
    return {"status": "ok", "db_time": result[0]["now"]}


@app.get("/books")
def list_books():
    return fetch_all("SELECT * FROM books ORDER BY title")
