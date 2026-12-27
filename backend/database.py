from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DATABASE_URL = f"sqlite:///{BASE_DIR / 'twiggy_genie.db'}"

# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for database models
class Base(DeclarativeBase):
    pass


# Database connection dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    with engine.connect() as connection:
        print("Database connected successfully!")

    print("Database location:", BASE_DIR / "twiggy_genie.db")