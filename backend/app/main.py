import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.config import settings
from app.dependencies import limiter
from app.middleware import db_errors_middleware
from app.models.database import lifespan
from app.routers import auth_router, articles_router, comments_router, recaptcha_router


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(lifespan=lifespan, max_request_size=100 * 1024 * 1024)

app.state.limiter = limiter

app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

app.middleware("http")(db_errors_middleware)

app.include_router(auth_router, prefix = "/api", tags = ["auth"])
app.include_router(articles_router, prefix = "/api/articles", tags = ["articles"])
app.include_router(comments_router, prefix = "/api/comments", tags = ["comments"])
app.include_router(recaptcha_router, prefix = "/api", tags = ["recaptcha"])

if __name__ == "__main__":
    uvicorn_config = {
        "app": "app.main:app",
        "host": "0.0.0.0",
        "port": 8000,
        "reload": True,
        "workers": 4,
        "timeout_keep_alive": 30,
        "limit_concurrency": 100,
        "backlog": 1000,
        "log_level": "info"
    }
    
    logger.info(f"Запуск сервера с конфигурацией: {uvicorn_config}")
    uvicorn.run(**uvicorn_config)