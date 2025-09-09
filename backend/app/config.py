import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    origins = [
        "http://localhost:8080",
        "http://localhost:3000",
    ]
    
    pool_config = {
        "min_size": 10,
        "max_size": 50,
        "max_inactive_connection_lifetime": 60,
        "max_queries": 50000,
        "command_timeout": 30,
        "timeout": 10,
    }
    
    secret_key = os.getenv("SECRET_KEY")
    refresh_secret_key = os.getenv("REFRESH_SECRET_KEY")
    recaptcha_secret_key = os.getenv("RECAPTCHA_SECRET_KEY")
    database_url = os.getenv("DB_URL")
    
    allowed_image_types = [
        "image/jpeg", 
        "image/png", 
        "image/gif", 
        "image/webp",
        "image/svg+xml"
    ]
    
    upload_dir = "static/uploads"
    
    algorithm = "HS256"
    access_token_expire_minutes = 30
    refresh_token_expire_days = 7
    
settings = Settings()
