import os
import logging
import asyncio
import asyncpg
from asyncpg.pool import Pool
from typing import Optional
from contextlib import asynccontextmanager

from app.config import settings

logger = logging.getLogger(__name__)

db_pool: Optional[Pool] = None

@asynccontextmanager
async def lifespan(app):
    global db_pool
    
    try:
        db_pool = await asyncpg.create_pool(
            # dsn=settings.database_url,
            dsn=os.getenv("DATABASE_URL"),
            **settings.pool_config
        )
        logger.info(f"Пул подключений к БД создан с параметрами: {settings.pool_config}")
        
        await create_tables()
        yield
        
    except Exception as e:
        logger.error(f"Ошибка при создании пула подключений: {e}")
        raise
    finally:
        if db_pool:
            await db_pool.close()
            logger.info("Пул подключений к БД закрыт")
            
async def create_tables():
    """Создание таблиц при старте приложения"""
    async with db_pool.acquire() as conn:
        try:
            async with conn.transaction():
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        username VARCHAR(50) UNIQUE NOT NULL,
                        email VARCHAR(100) UNIQUE NOT NULL,
                        hashed_password TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS refresh_tokens (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                        token TEXT UNIQUE NOT NULL,
                        expires_at TIMESTAMP NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS articles (
                        id SERIAL PRIMARY KEY,
                        author VARCHAR(50) NOT NULL,
                        title VARCHAR(255) NOT NULL,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS comments (
                        id SERIAL PRIMARY KEY,
                        article_id INTEGER REFERENCES articles(id) ON DELETE CASCADE,
                        user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS article_images (
                        id SERIAL PRIMARY KEY,
                        article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
                        image_path TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_article_images_article_id 
                    ON article_images(article_id)
                """)
                
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)
                """)
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_refresh_tokens_token ON refresh_tokens(token)
                """)
                await conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_comments_article_id ON comments(article_id)
                """)
                
            logger.info("Таблицы и индексы созданы/проверены")
            
        except Exception as e:
            logger.error(f"Ошибка при создании таблиц: {e}")
            raise
        
async def get_db_connection():
    """Получение соединения с БД из пула"""
    if db_pool is None:
        raise HTTPException(
            status_code=503,
            detail="Пул подключений к БД не инициализирован"
        )
    
    try:
        return await asyncio.wait_for(db_pool.acquire(), timeout=5.0)
    except asyncio.TimeoutError:
        logger.error("Таймаут при получении соединения из пула")
        raise HTTPException(
            status_code=503,
            detail="Сервис временно перегружен, попробуйте позже"
        )
        
async def execute_query(query: str, *params):
    """Выполнить SQL запрос с параметрами"""
    conn = await get_db_connection()
    try:
        return await conn.execute(query, *params)
    finally:
        await db_pool.release(conn)

async def fetch_row(query: str, *params):
    """Получить одну строку из БД"""
    conn = await get_db_connection()
    try:
        return await conn.fetchrow(query, *params)
    finally:
        await db_pool.release(conn)

async def fetch_value(query: str, *params):
    """Получить одно значение из БД"""
    conn = await get_db_connection()
    try:
        return await conn.fetchval(query, *params)
    finally:
        await db_pool.release(conn)

async def fetch_all(query: str, *params):
    """Получить все строки из БД"""
    conn = await get_db_connection()
    try:
        return await conn.fetch(query, *params)
    finally:
        await db_pool.release(conn)