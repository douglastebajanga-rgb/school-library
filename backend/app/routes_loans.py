from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.auth import get_current_user, require_librarian
from app.db import execute, fetch_all

router = APIRouter(prefix="/loans", tags=["loans"])


class BorrowIn(BaseModel):
    member_id: int
    copy_id: int
    days: int = 14


@router.post("/borrow", status_code=201)
def borrow(data: BorrowIn, user=Depends(require_librarian)):
    member = fetch_all(
        "SELECT max_books_allowed, is_active FROM members WHERE member_id=%s",
        (data.member_id,),
    )
    if not member:
        raise HTTPException(404, "Member not found")
    if not member[0]["is_active"]:
        raise HTTPException(400, "Member is inactive")
    active = fetch_all(
        "SELECT COUNT(*) AS c FROM loans WHERE member_id=%s AND returned_at IS NULL",
        (data.member_id,),
    )[0]["c"]
    if active >= member[0]["max_books_allowed"]:
        raise HTTPException(400, f"Borrow limit reached ({member[0]['max_books_allowed']})")
    copy = fetch_all("SELECT status FROM book_copies WHERE copy_id=%s", (data.copy_id,))
    if not copy:
        raise HTTPException(404, "Copy not found")
    if copy[0]["status"] != "AVAILABLE":
        raise HTTPException(400, f"Copy is {copy[0]['status']}")
    due = datetime.now(timezone.utc) + timedelta(days=data.days)
    rows = execute(
        "INSERT INTO loans (copy_id, member_id, due_at) VALUES (%s,%s,%s) RETURNING loan_id, due_at",
        (data.copy_id, data.member_id, due),
    )
    return {"loan_id": rows[0]["loan_id"], "due_at": rows[0]["due_at"]}


@router.put("/{loan_id}/return")
def return_loan(loan_id: int, user=Depends(require_librarian)):
    loan = fetch_all("SELECT returned_at FROM loans WHERE loan_id=%s", (loan_id,))
    if not loan:
        raise HTTPException(404, "Loan not found")
    if loan[0]["returned_at"] is not None:
        raise HTTPException(400, "Already returned")
    execute("UPDATE loans SET returned_at=NOW() WHERE loan_id=%s", (loan_id,))
    fine = fetch_all("SELECT fn_calculate_fine(%s) AS f", (loan_id,))[0]["f"]
    return {"loan_id": loan_id, "fine": float(fine) if fine else 0}


@router.get("/my")
def my_loans(user=Depends(get_current_user)):
    return fetch_all(
        """SELECT l.loan_id, b.title, bc.barcode, l.borrowed_at, l.due_at, l.returned_at
           FROM loans l
           JOIN book_copies bc ON bc.copy_id = l.copy_id
           JOIN books b ON b.book_id = bc.book_id
           WHERE l.member_id=%s ORDER BY l.borrowed_at DESC""",
        (user["member_id"],),
    )
