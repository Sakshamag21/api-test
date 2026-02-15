from pydantic import BaseModel

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class UserUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    password: str | None = None

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    password_status: str
    summarization_count: int

    class Config:
        from_attributes = True
