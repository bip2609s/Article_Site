from fastapi import (
    HTTPException,
    status,
    Path,
    Query,
    Request,
    APIRouter,
    UploadFile,
    File,
    Form,
)
from typing import Optional, List
import os
import jwt
import uuid
import logging

from app.dependencies import limiter
from app.models.schemas import WriteArticle
from app.models.database import (
    execute_query,
    fetch_row,
    fetch_value,
    fetch_all
)
from app.utils.security import verify_password
from app.utils.files import save_upload_file, delete_file
from app.config import settings

router = APIRouter()

@router.get("")
@limiter.limit("30 per minute")
async def search_articles(
    request: Request, 
    query: Optional[str] = Query(None, min_length=1, max_length=100),
    author: Optional[str] = Query(None, min_length=1, max_length=50),
    skip: int = 0,
    limit: int = 10,
):
    """Поиск статей по заголовку"""
    try:
        conditions = []
        params = []
        
        if query:
            conditions.append("a.title ILIKE ${}".format(len(params)+1))
            params.append(f"%{query}%")
            
        if author:
            conditions.append("a.author = ${}".format(len(params)+1))
            params.append(author)
            
        if not conditions:
            raise HTTPException(
                status_code=400, 
                detail="Требуется параметр query или author"
            )
            
        where_clause = " AND ".join(conditions)
        params.extend([skip, limit])

        results = await fetch_all(
            f"""
            SELECT 
                a.id, 
                a.author,
                a.title, 
                a.content,
                COALESCE(
                    (SELECT json_agg(json_build_object('id', ai.id, 'path', ai.image_path))
                    FROM article_images ai
                    WHERE ai.article_id = a.id
                    ),
                    '[]'::json
                ) AS images
            FROM articles a
            WHERE {where_clause}
            OFFSET ${len(params)-1} LIMIT ${len(params)}
            """,
            *params,
        )
        return [dict(record) for record in results]
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Ошибка поиска статей: {e}")
        raise HTTPException(status_code=500, detail="Ошибка выполнения запроса")

@router.get("/{article_id}")
@limiter.limit("30 per minute")
async def get_article(request: Request, article_id: int = Path(..., gt=0)):
    """Получение статьи по ID с изображениями"""
    article = await fetch_row(
        """
        SELECT 
            a.id,
            a.author, 
            a.title, 
            a.content,
            COALESCE(
                (SELECT json_agg(json_build_object('id', ai.id, 'path', ai.image_path))
                FROM article_images ai
                WHERE ai.article_id = a.id
                ),
                '[]'::json
            ) AS images
        FROM articles a
        WHERE a.id = $1
        """,
        article_id,
    )
    
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    return dict(article)

@router.delete("/{article_id}")
@limiter.limit("10 per minute")
async def delete_article(
    request: Request,
    article_id: int = Path(..., gt=0),
):
    """Удаление статьи"""
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    
    try:
        payload = jwt.decode(access_token, settings.secret_key, algorithms=[settings.algorithm])
        email = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Недействительный токен")

    user = await fetch_row("SELECT username FROM users WHERE email = $1", email)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    article = await fetch_row(
        "SELECT author FROM articles WHERE id = $1", 
        article_id
    )
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")
    
    if article["author"] != user["username"]:
        raise HTTPException(status_code=403, detail="Нет прав для удаления")

    images = await fetch_all(
        "SELECT image_path FROM article_images WHERE article_id = $1",
        article_id
    )
    
    await execute_query("DELETE FROM articles WHERE id = $1", article_id)
    
    for image in images:
        try:
            delete_file(image["image_path"])
        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.error(f"Ошибка удаления файла {file_path}: {e}")

    return {"success": True, "message": "Статья удалена"}

@router.get("/by-author/{author}")
@limiter.limit("30 per minute")
async def get_articles_by_author(
    request: Request,
    author: str = Path(..., min_length=1, max_length=50),
    skip: int = 0,
    limit: int = 10,
):
    """Получение статей по автору"""
    try:
        results = await fetch_all(
            """
            SELECT 
                a.id, 
                a.author,
                a.title, 
                a.content,
                COALESCE(
                    (SELECT json_agg(json_build_object('id', ai.id, 'path', ai.image_path))
                    FROM article_images ai
                    WHERE ai.article_id = a.id
                    ),
                    '[]'::json
                ) AS images
            FROM articles a
            WHERE a.author = $1
            ORDER BY a.created_at DESC
            OFFSET $2 LIMIT $3
            """,
            author,
            skip,
            limit,
        )
        return [dict(record) for record in results]
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Ошибка получения статей автора {author}: {e}")
        raise HTTPException(status_code=500, detail="Ошибка выполнения запроса")

@router.post("/addarticle")
@limiter.limit("10 per minute")
async def addarticle(
    request: Request,
    author: str = Form(...),
    title: str = Form(...),
    content: str = Form(...),
    images: list[UploadFile] = File([]),
):
    """Добавление новой статьи с изображениями"""
    logger = logging.getLogger(__name__)
    logger.info(f"Received addarticle request")
    logger.info(f"Author: {author}")
    logger.info(f"Title: {title}")
    logger.info(f"Content length: {len(content)}")
    logger.info(f"Images count: {len(images)}")
    
    for i, image in enumerate(images):
        logger.info(f"Image {i+1}: {image.filename}, size: {image.size}, type: {image.content_type}")
    
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    
    try:
        jwt.decode(access_token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Недействительный токен")

    errors = []
    saved_files = []
    from app.models.database import db_pool
    conn = await db_pool.acquire()
    
    try:
        async with conn.transaction():
            article_id = await conn.fetchval(
                "INSERT INTO articles (author, title, content) VALUES ($1, $2, $3) RETURNING id",
                author,
                title,
                content,
            )

            for image in images:
                try:
                    file_name, file_path = await save_upload_file(image)
                    saved_files.append(file_path)
                    
                    await conn.execute(
                        "INSERT INTO article_images (article_id, image_path) VALUES ($1, $2)",
                        article_id,
                        file_name,
                    )
                    
                except Exception as e:
                    errors.append(f"Ошибка сохранения файла: {image.filename}")
                    continue
                                
                
    except Exception as e:
        for file_path in saved_files:
            try:
                delete_file(file_name)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")
    
    finally:
        await db_pool.release(conn)

    response = {"success": True, "message": "Статья успешно добавлена"}
    if errors:
        response["warnings"] = errors
        
    return response
