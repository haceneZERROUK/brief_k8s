import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# ✅ Utilise les bonnes variables d'environnement
DB_USER = os.getenv("DB_USER", "root")           # ← Changé
DB_PASS = os.getenv("DB_PASSWORD", "mysql")      # ← Changé
DB_NAME = os.getenv("DB_NAME", "briefk8s")       # ← Changé
DB_HOST = os.getenv("DB_HOST", "mysql-service")  # ← Changé
DB_PORT = os.getenv("DB_PORT", "3306")           # ← Changé


DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
