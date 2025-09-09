from fastapi import (
    HTTPException,
    status,
    Request,
    Path,
    APIRouter,
)
import jwt

from app.dependencies import limiter
from app.config import settings
from app.models.schemas import CommentCreate
from app.models.database import execute_query, fetch_row, fetch_value, fetch_all

router = APIRouter()

@router.post("")
@limiter.limit("20 per minute")
async def add_comment(request: Request, comment: CommentCreate):
    """Добавление комментария к статье"""
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    
    try:
        payload = jwt.decode(access_token, settings.secret_key, algorithms=[settings.algorithm])
        email = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Недействительный токен")

    user = await fetch_row("SELECT id, username FROM users WHERE email = $1", email)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    article_exists = await fetch_value("SELECT 1 FROM articles WHERE id = $1", comment.article_id)
    if not article_exists:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    from app.models.database import db_pool
    conn = await db_pool.acquire()
    try:
        comment_record = await conn.fetchrow(
            """
            INSERT INTO comments (article_id, user_id, content)
            VALUES ($1, $2, $3)
            RETURNING id, created_at
            """,
            comment.article_id,
            user["id"],
            comment.content,
        )
    finally:
        await db_pool.release(conn)

    return {
        "id": comment_record["id"],
        "content": comment.content,
        "created_at": comment_record["created_at"].isoformat(),
        "username": user["username"],
    }

@router.get("/{article_id}")
@limiter.limit("30 per minute")
async def get_comments(request: Request, article_id: int = Path(..., gt=0)):
    """Получение комментариев для статьи"""
    comments = await fetch_all(
        """
        SELECT c.id, c.content, c.created_at, u.username 
        FROM comments c
        JOIN users u ON c.user_id = u.id
        WHERE c.article_id = $1
        ORDER BY c.created_at DESC
        """,
        article_id,
    )
    
    return [
        {
            "id": comment["id"],
            "content": comment["content"],
            "created_at": comment["created_at"].isoformat(),
            "username": comment["username"],
        }
        for comment in comments
    ]
    
@router.delete("/{comment_id}")
@limiter.limit("20 per minute")
async def delete_comment(
    request: Request,
    comment_id: int = Path(..., gt=0),
):
    """Удаление комментария"""
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    
    try:
        payload = jwt.decode(access_token, settings.secret_key, algorithms=[settings.algorithm])
        email = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Недействительный токен")

    user = await fetch_row("SELECT id FROM users WHERE email = $1", email)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    comment = await fetch_row(
        "SELECT user_id FROM comments WHERE id = $1", 
        comment_id
    )
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")
    
    if comment["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Нет прав для удаления")

    await execute_query("DELETE FROM comments WHERE id = $1", comment_id)
    
    return {"success": True, "message": "Комментарий удален"}