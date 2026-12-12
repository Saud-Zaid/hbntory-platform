from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer
from schemas import LoginRequest
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import engine
from models import User
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
import os
import jwt


router = APIRouter()

hasher = PasswordHash.recommended()
jwt_secret_key = os.environ["JWT_SECRET_KEY"]

bearer_scheme = HTTPBearer()

@router.post("/login")
def login(credentials: LoginRequest):
    with Session(engine) as session:
        statement = select(User).where(User.username == credentials.username)
        user = session.scalars(statement).first()
        if user is None:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        if not user.is_active:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        password_check = hasher.verify(credentials.password, user.password_hash)
        if not password_check:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        payload = {
            "sub": str(user.id),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
        }
        access_token = jwt.encode(payload, jwt_secret_key, algorithm="HS256")
        branch_name = user.branch.name if user.branch else None
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "branch_name": branch_name,
    }
def get_current_user(auth=Depends(bearer_scheme)):
    token = auth.credentials
    try:
        payload = jwt.decode(token, jwt_secret_key, algorithms=["HS256"], options={"require": ["sub", "exp"]})
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    with Session(engine) as session:
        user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user

def require_admin(current_user=Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code = 403, detail= "Can't Perform this Task.")
    return current_user

def require_user(current_user=Depends(get_current_user)):
    if current_user.role != "employee":
        raise HTTPException(status_code = 403, detail= "Can't Perform this Task.")
    return current_user