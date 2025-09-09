from fastapi import (
    HTTPException,
    Request,
    APIRouter,
)
from fastapi.responses import JSONResponse
import httpx
import logging

from app.dependencies import limiter
from app.models.schemas import RecaptchaRequest
from app.config import settings

router = APIRouter()

@router.post("/verify-recaptcha")
@limiter.limit("5 per second")
async def verify_recaptcha(request: Request, recaptcha: RecaptchaRequest):
    """Прокси для Google reCAPTCHA API"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                "https://www.google.com/recaptcha/api/siteverify",
                data={
                    "secret": settings.recaptcha_secret_key,
                    "response": recaptcha.token
                }
            )
            result = response.json()
            
            if not result.get("success"):
                logger = logging.getLogger(__name__)
                logger.warning(f"reCAPTCHA проверка не пройдена: {result.get('error-codes', [])}")
                raise HTTPException(
                    status_code=400, 
                    detail="reCAPTCHA проверка не пройдена"
                )
            
            return JSONResponse(content={"success": True})
            
    except (httpx.TimeoutException, httpx.ConnectError) as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Ошибка подключения к reCAPTCHA: {e}")
        raise HTTPException(
            status_code=503,
            detail="Сервис проверки reCAPTCHA недоступен"
        )