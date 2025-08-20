import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

DB_HOST = os.getenv("DB_HOST", "pgbouncer-service.exam-app-ms.svc.cluster.local")
DB_PORT = os.getenv("DB_PORT", "6432")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgrespassword")

DB_NAME_RW = os.getenv("DB_NAME_RW", "exam_db_master")   # PgBouncer alias → master
DB_NAME_RO = os.getenv("DB_NAME_RO", "exam_db_replica")  # PgBouncer alias → replica

def _url(dbname: str) -> str:
    return f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{dbname}"

# Use NullPool so PgBouncer owns pooling
engine_rw = create_engine(_url(DB_NAME_RW), poolclass=NullPool, pool_pre_ping=True)
engine_ro = create_engine(_url(DB_NAME_RO), poolclass=NullPool, pool_pre_ping=True)

SessionRW = sessionmaker(autocommit=False, autoflush=False, bind=engine_rw)
SessionRO = sessionmaker(autocommit=False, autoflush=False, bind=engine_ro)

def get_db_rw():
    db = SessionRW()
    try:
        yield db
    finally:
        db.close()

def get_db_ro():
    db = SessionRO()
    try:
        yield db
    finally:
        db.close()

def ping_rw() -> bool:
    with engine_rw.connect() as c:
        c.execute(text("SELECT 1"))
    return True

def ping_ro() -> bool:
    with engine_ro.connect() as c:
        c.execute(text("SELECT 1"))
    return True

