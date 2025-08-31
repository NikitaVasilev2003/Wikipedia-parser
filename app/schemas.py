from pydantic import BaseModel, AnyHttpUrl, Field
from typing import List
from datetime import datetime


class ArticleCreate(BaseModel):
    url: AnyHttpUrl


class ArticleOut(BaseModel):
    id: int
    title: str
    url: str
    duration_seconds: float
    created_at: datetime

    class Config:
        from_attributes = True


class BatchIn(BaseModel):
    urls: List[AnyHttpUrl] = Field(default_factory=list)


class BatchOut(BaseModel):
    results: List[ArticleOut] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
