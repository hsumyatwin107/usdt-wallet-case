from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

from app.schemas import UserCreate

router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)

@router.post("")
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db)
):

    user = User(
        email=data.email
    )


    db.add(user)
    db.commit()
    db.refresh(user)


    return {
        "id": user.id,
        "email": user.email,
        "balance": user.balance
    }