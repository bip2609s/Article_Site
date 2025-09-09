import os
import uuid
import logging
from fastapi import UploadFile, HTTPException

from app.config import settings

def allowed_file_type(file_type):
    return file_type in settings.allowed_image_types

async def save_upload_file(upload_file: UploadFile, upload_dir: str = settings.upload_dir):
    if not allowed_file_type(upload_file.content_type):
        raise HTTPException(
            status_code=400,
            detail="Недопустимый тип файла"
        )
        
    if upload_file.size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Файл слишком большой"
        )
        
    await upload_file.seek(0)
    
    os.makedirs(upload_dir, exist_ok=True)
    
    file_ext = os.path.splitext(upload_file.filename)[1]
    file_name = f"{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(upload_dir, file_name)
    
    contents = await upload_file.read()
    with open(file_path, "wb") as f:
        f.write(contents)
    return file_name, file_path

def delete_file(file_name: str, upload_dir = settings.upload_dir):
    file_path = os.path.join(upload_dir, file_name)
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error("Ошибка удаления файла")
        