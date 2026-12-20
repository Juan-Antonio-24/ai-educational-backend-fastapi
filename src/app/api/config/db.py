from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from app.api.config.config import settings

# Database connection
engine = create_engine(
    url=settings.DATABASE_URL,
    echo=True,
    pool_pre_ping=True
)

# Database session
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    class_=Session
)

# Base class for ORM models
class Base(DeclarativeBase):
    pass

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()