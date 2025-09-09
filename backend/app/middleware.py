import logging
from fastapi import Request
from fastapi.responses import JSONResponse
import asyncpg


async def db_errors_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except (asyncpg.PostgresConnectionError, asyncpg.ConnectionDoesNotExistError) as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Ошибка подключения к БД: {e}")
        return JSONResponse(
            status_code=503,
            content={"message": "Сервис временно недоступен, попробуйте позже"},
        )
    except asyncpg.PostgresError as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Ошибка базы данных: {e}")
        return JSONResponse(
            status_code=500,
            content={"message": "Ошибка обработки запроса"},
        )
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Непредвиденная ошибка: {e}")
        return JSONResponse(
            status_code=500,
            content={"message": "Внутренняя ошибка сервера"},
        )