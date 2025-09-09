from fastapi import (
    HTTPException,
    status,
    Request,
    Response,
    APIRouter,
)
from fastapi.responses import JSONResponse
import jwt
from datetime import datetime, timedelta

from app.config import settings
from app.dependencies import limiter 
from app.models.schemas import UserCreate, UserLogin
from app.models.database import execute_query, fetch_row, fetch_value
from app.utils.security import (
    pwd_context,
    create_access_token,
    create_refresh_token,
    verify_password,
    get_password_hash
)

router = APIRouter()

@router.post("/signup", status_code = status.HTTP_201_CREATED)
@limiter.limit("5 per minute")
async def signup(request: Request, user: UserCreate, response: Response):
    """Регистрация нового пользователя"""

    if user.password != user.password1:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Пароли не совпадают"},
        )

    if await fetch_value("SELECT 1 FROM users WHERE email = $1", user.email):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Пользователь с таким email уже зарегистрирован"},
        )

    if await fetch_value("SELECT 1 FROM users WHERE username = $1", user.username):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Пользователь с таким именем уже зарегистрирован"},
        )

    hashed_password = get_password_hash(user.password)

    from app.models.database import db_pool
    conn = await db_pool.acquire()
    try:
        async with conn.transaction():
            user_id = await conn.fetchval(
                """
                INSERT INTO users (username, email, hashed_password)
                VALUES ($1, $2, $3)
                RETURNING id
                """,
                user.username,
                user.email,
                hashed_password,
            )

            access_token = create_access_token(data={"sub": user.email})
            refresh_token = create_refresh_token(data={"sub": user.email})

            await conn.execute(
                """
                INSERT INTO refresh_tokens (user_id, token, expires_at)
                VALUES ($1, $2, $3)
                """,
                user_id,
                refresh_token,
                datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
            )
    finally:
        await db_pool.release(conn)

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=settings.access_token_expire_minutes * 60,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=settings.refresh_token_expire_days * 24 * 3600,
    )

    return {"success": True, "message": "Успешная регистрация"}

@router.post("/login")
@limiter.limit("10 per minute")
async def login(request: Request, user: UserLogin, response: Response):
    """Аутентификация пользователя"""
    db_user = await fetch_row(
        "SELECT id, username, hashed_password FROM users WHERE email = $1", 
        user.email
    )
    
    if not db_user or not verify_password(user.password, db_user["hashed_password"]):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Неверные учетные данные"},
        )

    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})

    from app.models.database import db_pool
    conn = await db_pool.acquire()
    try:
        await conn.execute(
            """
            INSERT INTO refresh_tokens (user_id, token, expires_at)
            VALUES ($1, $2, $3)
            """,
            db_user["id"],
            refresh_token,
            datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
        )
    finally:
        await db_pool.release(conn)

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=settings.access_token_expire_minutes * 60,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=settings.refresh_token_expire_days * 24 * 3600,
    )

    return {"success": True, "message": "Успешная авторизация"}

@router.post("/refresh")
@limiter.limit("10 per minute")
async def refresh_token(request: Request, response: Response):
    """Обновление токенов доступа"""
    refresh_token_value = request.cookies.get("refresh_token")
    if not refresh_token_value:
        return {"message": False}

    try:
        payload = jwt.decode(refresh_token_value, settings.refresh_secret_key, algorithms=[settings.algorithm])
        email = payload.get("sub")
        
        token_record = await fetch_row(
            """
            SELECT user_id, expires_at 
            FROM refresh_tokens 
            WHERE token = $1
            """,
            refresh_token_value,
        )
        
        if not token_record or token_record["expires_at"] < datetime.utcnow():
            return {"message": False}
        
        new_access_token = create_access_token(data={"sub": email})
        new_refresh_token = create_refresh_token(data={"sub": email})
        
        await execute_query(
            """
            UPDATE refresh_tokens 
            SET token = $1, expires_at = $2
            WHERE token = $3
            """,
            new_refresh_token,
            datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days),
            refresh_token_value,
        )
        
        response.set_cookie(
            key="access_token",
            value=new_access_token,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=settings.access_token_expire_minutes * 60,
        )
        response.set_cookie(
            key="refresh_token",
            value=new_refresh_token,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=settings.refresh_token_expire_days * 24 * 3600,
        )
        
        return {"message": True}

    except jwt.ExpiredSignatureError:
        return {"message": False}
    except jwt.InvalidTokenError:
        return {"message": False}
    
@router.get("/me")
@limiter.limit("20 per minute")
async def get_current_user(request: Request):
    """Получение информации о текущем пользователе и количестве его статей"""
    access_token = request.cookies.get("access_token")
    if not access_token:
        return {"message": False}
    try:
        payload = jwt.decode(access_token, settings.secret_key, algorithms=[settings.algorithm])
        email = payload.get("sub")
        if not email:
            return {"message": False}
        user = await fetch_row(
            "SELECT id, username, email FROM users WHERE email = $1", 
            email
        )
        if not user:
            return {"message": False}
        article_count = await fetch_value(
            "SELECT COUNT(*) FROM articles WHERE author = $1",
            user["username"]
        )
        return {
            "message": True,
            "username": user["username"],
            "email": user["email"],
            "article_count": article_count
        }
    except jwt.PyJWTError:
        return {"message": False}
    
@router.get("/exit")
@limiter.limit("20 per minute")
async def user_wants_to_exit(request: Request, response: Response):
    """Выход из системы"""
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        try:
            payload = jwt.decode(refresh_token, settings.refresh_secret_key, algorithms=[settings.algorithm])
            email = payload.get("sub")
            
            if email:
                await execute_query(
                    """
                    DELETE FROM refresh_tokens 
                    WHERE user_id = (SELECT id FROM users WHERE email = $1)
                    """,
                    email,
                )
        except jwt.PyJWTError:
            pass

    response.delete_cookie("access_token", httponly=True, secure=False, samesite="Lax")
    response.delete_cookie("refresh_token", httponly=True, secure=False, samesite="Lax")

    return {"success": True, "message": "Вы вышли из аккаунта"}
