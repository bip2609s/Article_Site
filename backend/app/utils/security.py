from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_token(data: dict, expires_delta: timedelta, secret_key: str) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, secret_key, algorithm=settings.algorithm)

def create_access_token(data: dict) -> str:
    return create_token(data, timedelta(minutes=settings.access_token_expire_minutes), settings.secret_key)

def create_refresh_token(data: dict) -> str:
    return create_token(data, timedelta(days=settings.refresh_token_expire_days), settings.refresh_secret_key)

def verify_password(normal_password, hashed_pasword):
    return pwd_context.verify(normal_password, hashed_pasword)

def get_password_hash(password):
    return pwd_context.hash(password)
