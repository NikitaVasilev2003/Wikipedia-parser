from sqlalchemy.orm import Session

from .models import Article


def create_article(
    db: Session, *, title: str, url: str, duration_seconds: float
) -> Article:
    article = Article(title=title, url=url, duration_seconds=duration_seconds)
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


def list_articles(db: Session) -> list[Article]:
    return db.query(Article).order_by(Article.id.desc()).all()
