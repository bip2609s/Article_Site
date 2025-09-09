from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    password1: str

class UserLogin(BaseModel):
    email: str
    password: str

class WriteArticle(BaseModel):
    author: str
    title: str
    content: str

class ArticleResponse(BaseModel):
    id: int
    title: str
    content: str

class RecaptchaRequest(BaseModel):
    token: str

class CommentCreate(BaseModel):
    article_id: int
    content: str

class CommentResponse(BaseModel):
    id: int
    article_id: int
    user_id: int
    content: str
    created_at: datetime
    username: str

class CommentDeleteResponse(BaseModel):
    success: bool
    message: str