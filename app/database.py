from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "mysql+pymysql://newuser:Saksham9927@localhost:3306/product"

engine = create_engine(
    DATABASE_URL,
    pool_size=20,        # number of persistent connections
    max_overflow=5,      # extra temporary connections
    pool_timeout=30,     # seconds to wait before failing
    pool_recycle=1800,   # recycle connections (MySQL timeout safe)
    echo=False
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


Base = declarative_base()
