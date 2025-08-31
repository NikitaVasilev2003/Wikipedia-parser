from app import crud
from app.models import Article


def test_create_and_list_articles(db_session):
    a1 = crud.create_article(db_session, title="T1", url="U1", duration_seconds=0.1)
    a2 = crud.create_article(db_session, title="T2", url="U2", duration_seconds=0.2)

    assert a1.id is not None and a2.id is not None

    items = crud.list_articles(db_session)
    assert len(items) == 2
    assert items[0].id == a2.id  # ordered desc by id
    assert items[1].id == a1.id

    assert isinstance(items[0], Article)
