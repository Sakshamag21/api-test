from sqlalchemy import Column, Integer, String,Enum
from app.database import Base

class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    email = Column(String(255))
    password = Column(String(255),nullable=True)
    summarization_count= Column(Integer,default=0)
    password_status = Column(
            Enum("PENDING", "READY", name="password_status_enum"),
            default="PENDING",
            nullable=False
        )