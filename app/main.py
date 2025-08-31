from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Query, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Union
import asyncio
import json
from datetime import datetime


class DateTimeEncoder(json.JSONEncoder):
    """Кастомный JSON encoder для datetime объектов"""

    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)


from .database import get_db, init_db
from . import crud
from .schemas import ArticleOut, BatchIn, BatchOut
from .wiki import fetch_title, fetch_title_async
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Wikipedia Parser API", lifespan=lifespan)


@app.get("/parse", response_model=ArticleOut)
def parse_single(
    url: str = Query(..., description="Wikipedia URL"), db: Session = Depends(get_db)
):
    try:
        title, duration = fetch_title(url)
    except Exception as e:  # requests errors, etc.
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {e}")

    article = crud.create_article(
        db, title=title or "", url=url, duration_seconds=duration
    )
    return article


@app.post("/parse-batch", response_model=BatchOut)
async def parse_batch(payload: BatchIn, db: Session = Depends(get_db)):
    async def process(url: str) -> tuple[Union[ArticleOut, None], Union[str, None]]:
        try:
            title, duration = await fetch_title_async(url)
            article = crud.create_article(
                db, title=title or "", url=url, duration_seconds=duration
            )
            return article, None
        except Exception as e:
            return None, f"{url}: {e}"

    processed = await asyncio.gather(*(process(str(url)) for url in payload.urls))

    results = [p[0] for p in processed if p[0] is not None]
    errors = [p[1] for p in processed if p[1] is not None]

    return BatchOut(results=results, errors=errors)


@app.get("/articles", response_model=List[ArticleOut])
def list_all(db: Session = Depends(get_db)):
    return crud.list_articles(db)


@app.get("/parse/download")
def parse_single_download(
    url: str = Query(..., description="Wikipedia URL"), db: Session = Depends(get_db)
):
    """Скачать результат парсинга одной статьи в JSON файле"""
    try:
        title, duration = fetch_title(url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {e}")

    article = crud.create_article(
        db, title=title or "", url=url, duration_seconds=duration
    )

    # Создаем JSON для скачивания
    filename = f"article_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    def generate_json():
        # Конвертируем SQLAlchemy модель в словарь
        article_dict = {
            "id": article.id,
            "title": article.title,
            "url": article.url,
            "duration_seconds": article.duration_seconds,
            "created_at": article.created_at,
        }
        yield json.dumps(
            article_dict, ensure_ascii=False, indent=2, cls=DateTimeEncoder
        )

    return StreamingResponse(
        generate_json(),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.post("/parse-batch/download")
async def parse_batch_download(payload: BatchIn, db: Session = Depends(get_db)):
    """Скачать результаты пакетного парсинга в JSON файле"""

    async def process(url: str) -> tuple[Union[ArticleOut, None], Union[str, None]]:
        try:
            title, duration = await fetch_title_async(url)
            article = crud.create_article(
                db, title=title or "", url=url, duration_seconds=duration
            )
            return article, None
        except Exception as e:
            return None, f"{url}: {e}"

    processed = await asyncio.gather(*(process(str(url)) for url in payload.urls))

    results = [p[0] for p in processed if p[0] is not None]
    errors = [p[1] for p in processed if p[1] is not None]

    batch_result = BatchOut(results=results, errors=errors)

    # Создаем JSON для скачивания
    filename = f"batch_articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    def generate_json():
        # Конвертируем BatchOut в словарь
        batch_dict = {
            "results": [
                {
                    "id": article.id,
                    "title": article.title,
                    "url": article.url,
                    "duration_seconds": article.duration_seconds,
                    "created_at": article.created_at,
                }
                for article in batch_result.results
            ],
            "errors": batch_result.errors,
        }
        yield json.dumps(batch_dict, ensure_ascii=False, indent=2, cls=DateTimeEncoder)

    return StreamingResponse(
        generate_json(),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.get("/articles/download")
def list_all_download(db: Session = Depends(get_db)):
    """Скачать все статьи из базы в JSON файле"""
    articles = crud.list_articles(db)

    # Создаем JSON для скачивания
    filename = f"all_articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    def generate_json():
        # Конвертируем SQLAlchemy модели в список словарей
        articles_list = [
            {
                "id": article.id,
                "title": article.title,
                "url": article.url,
                "duration_seconds": article.duration_seconds,
                "created_at": article.created_at,
            }
            for article in articles
        ]
        yield json.dumps(
            articles_list, ensure_ascii=False, indent=2, cls=DateTimeEncoder
        )

    return StreamingResponse(
        generate_json(),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
