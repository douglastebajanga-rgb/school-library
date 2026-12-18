from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from app.auth import create_token, hash_password, verify_password
from app.db import execute, fetch_all

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterIn(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    member_type: str
    class_name: str | None = None


@router.post("/register", status_code=201)
def register(data: RegisterIn):
    if data.member_type not in ("STUDENT", "TEACHER"):
        raise HTTPException(400, "member_type must be STUDENT or TEACHER")
    if data.member_type == "STUDENT" and not data.class_name:
        raise HTTPException(400, "class_name required for students")
    max_books = 5 if data.member_type == "TEACHER" else 2
    try:
        rows = execute(
            """INSERT INTO members (full_name, email, password_hash, member_type, class_name, max_books_allowed)
               VALUES (%s,%s,%s,%s,%s,%s) RETURNING member_id, email""",
            (
                data.full_name,
                data.email,
                hash_password(data.password),
                data.member_type,
                data.class_name,
                max_books,
            ),
        )
    except Exception as e:
        raise HTTPException(400, f"Registration failed: {e}")
    return rows[0]


@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    rows = fetch_all(
        "SELECT member_id, password_hash, member_type FROM members WHERE email=%s AND is_active=TRUE",
        (form.username,),
    )
    if not rows or not verify_password(form.password, rows[0]["password_hash"]):
        raise HTTPException(401, detail="Invalid credentials")
    token = create_token(rows[0]["member_id"], rows[0]["member_type"])
    return {"access_token": token, "token_type": "bearer"}
