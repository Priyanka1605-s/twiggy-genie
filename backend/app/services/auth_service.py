
import jwt

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.utils.security import (
    hash_password,
    verify_password,
    decode_access_token
)


bearer_scheme = HTTPBearer(auto_error=False)


def get_user_by_email(db: Session, email: str):
    return db.scalar(
        select(User).where(
            User.email == email.strip().lower()
        )
    )


def create_user(db: Session, email: str, password: str, name: str):
    if get_user_by_email(db, email):
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        email=email.strip().lower(),
        password_hash=hash_password(password),
        name=name
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)

    if not user or not verify_password(
        password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user
