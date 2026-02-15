from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import User
from app.schemas import UserCreate, UserUpdate, UserOut
from app.security import hash_password
from app.kafka_producer import send_password
from app.kafka_producer import send_user_create


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # 1️⃣ fast existence check
    exists = db.query(User.id).filter(User.email == user.email).first()
    if exists:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    # 2️⃣ send full payload to Kafka
    send_user_create(
        name=user.name,
        email=user.email,
        password=user.password
    )

    # 3️⃣ return immediately
    return {"status": "accepted"}


@router.get("/", response_model=list[UserOut])
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()

@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user_update.name is not None:
        user.name = user_update.name
    if user_update.email is not None:
        user.email = user_update.email
    if user_update.password is not None:
        user.password = hash_password(user_update.password)

    db.commit()
    db.refresh(user)
    return user

@router.put("/summarization/{user_id}")
def update_summarization_count(
    user_id:int,
    db:Session=Depends(get_db)
):
    user=db.query(User).filter(User.id==user_id).first()
    if not User:
        raise HTTPException(status_code=404, detail="User not Found")

    if user.summarization_count<5:
        user.summarization_count= user.summarization_count+1
    else:
        raise HTTPException(status_code=403, details="User have reached limit for summarization")
    
    db.commit()
    db.refresh(user)
    return {"result":True}