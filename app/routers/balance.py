from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

router=APIRouter(
    prefix="/api/users",
    tags=["Balance"]
)

@router.get("/{user_id}/balance")
def get_balance(
    user_id:int,
    db:Session=Depends(get_db)
):

    user=db.query(User).filter(
        User.id==user_id
    ).first()


    if not user:

        raise HTTPException(
            404,
            "User not found"
        )


    return {

        "user_id":
        user.id,

        "balance":
        user.balance,

        "asset":
        "USDT"

    }