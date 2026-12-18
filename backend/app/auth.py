import os
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.db import fetch_all

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_token(member_id: int, role: str) -> str:
    payload = {
        "sub": str(member_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=8),
    }
    secret = os.getenv("JWT_SECRET", "change_this_in_production")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    return jwt.encode(payload, secret, algorithm=algorithm)


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        secret = os.getenv("JWT_SECRET", "change_this_in_production")
        algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        payload = jwt.decode(token, secret, algorithms=[algorithm])
        member_id = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")
    rows = fetch_all(
        "SELECT member_id, full_name, member_type FROM members WHERE member_id=%s AND is_active=TRUE",
        (member_id,),
    )
    if not rows:
        raise HTTPException(status_code=401, detail="Member not found")
    return rows[0]


def require_librarian(user: dict = Depends(get_current_user)):
    if user["member_type"] != "TEACHER":
        raise HTTPException(status_code=403, detail="Librarian access required")
    return user
