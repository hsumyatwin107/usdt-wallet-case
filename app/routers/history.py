from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db

from app.models import (
    User,
    Wallet,
    Transaction
)

router=APIRouter(
    prefix="/api/users",
    tags=["Transactions"]
)

@router.get("/{user_id}/transactions")
def history(
    user_id:int,
    db:Session=Depends(get_db)
):


    wallet=db.query(Wallet).filter(
        Wallet.user_id==user_id
    ).first()

    transactions=db.query(Transaction).filter(
        (Transaction.sender==wallet.address)
        |
        (Transaction.receiver==wallet.address)
    ).all()

    return transactions