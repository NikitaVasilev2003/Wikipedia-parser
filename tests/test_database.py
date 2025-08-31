from sqlalchemy import text, create_engine
from sqlalchemy.orm import sessionmaker

import app.database as dbmod
from app.models import Article


def test_init_db_creates_tables(tmp_path, monkeypatch):
    # Use file-based SQLite to persist across engine instances
    url = f"sqlite+pysqlite:///{tmp_path/'test.db'}"
    engine = create_engine(url, future=True, connect_args={"check_same_thread": False})

    # Inject engine and session factory into module
    monkeypatch.setattr(dbmod, "engine", engine, raising=True)
    monkeypatch.setattr(
        dbmod,
        "SessionLocal",
        sessionmaker(bind=engine, autoflush=False, autocommit=False),
        raising=True,
    )

    # Call init_db to create tables
    dbmod.init_db()

    with engine.connect() as conn:
        # Verify table exists by attempting simple insert/select via ORM session
        Session = sessionmaker(bind=engine)
        s = Session()
        try:
            a = Article(title="T", url="U", duration_seconds=0.1)
            s.add(a)
            s.commit()
            count = s.query(Article).count()
            assert count == 1
        finally:
            s.close()


def test_get_db_yields_session(monkeypatch):
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        future=True,
        connect_args={"check_same_thread": False},
    )
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    monkeypatch.setattr(dbmod, "SessionLocal", Session, raising=True)

    gen = dbmod.get_db()
    s = next(gen)
    assert s is not None
    # Close generator
    try:
        next(gen)
    except StopIteration:
        pass
