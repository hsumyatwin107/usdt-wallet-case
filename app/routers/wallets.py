from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Wallet

from app.services.blockchain import generate_wallet

from app.models import Transaction

from app.schemas import DepositRequest

from app.services.blockchain import create_transaction


wallet_router = APIRouter(
    prefix="/api/users",
    tags=["Wallet"]
)

deposit_router = APIRouter(
    prefix="/api",
    tags=["Deposit"]
)

@wallet_router.post("/{user_id}/wallet")
def create_wallet(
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


    existing=db.query(Wallet).filter(
        Wallet.user_id==user_id
    ).first()


    if existing:
        return {
            "message":
            "Wallet already exists",
            "address":
            existing.address
        }

    wallet_data=generate_wallet()

    wallet=Wallet(

        user_id=user_id,

        address=wallet_data["address"],

        encrypted_private_key=
        wallet_data["private_key"]

    )

    db.add(wallet)
    db.commit()
    db.refresh(wallet)

    return {

    "wallet_id":
    wallet.id,

    "wallet_address":
    wallet.address

    }

@deposit_router.post("/wallets/{wallet_id}/deposit")
def deposit_usdt(
    wallet_id:int,
    data:DepositRequest,
    db:Session=Depends(get_db)
):


    wallet=db.query(Wallet).filter(
        Wallet.id==wallet_id
    ).first()


    if not wallet:
        raise HTTPException(
            404,
            "Wallet not found"
        )


    if data.amount <= 0:

        raise HTTPException(
            400,
            "Invalid amount"
        )

    tx=create_transaction(

        sender="DRY_RUN",

        receiver=wallet.address,

        amount=data.amount

    )

    if tx["status"] == "FAILED":
        raise HTTPException(
        status_code=400,
        detail="Blockchain transaction failed"
    )

    # duplicate protection

    existing=db.query(Transaction).filter(
        Transaction.tx_hash==tx["tx_hash"]
    ).first()


    if existing:

        return {
            "message":
            "Already processed"
        }

    transaction=Transaction(

        tx_hash=tx["tx_hash"],

        sender=tx["sender"],

        receiver=tx["receiver"],

        amount=data.amount,

        asset=data.asset,

        status=tx["status"],

        confirmations=tx["confirmations"]

    )
    db.add(transaction)

    if tx["status"]=="CONFIRMED":

        user=db.query(User).filter(
            User.id==wallet.user_id
        ).first()


        user.balance += data.amount
    db.commit()
    return {

        "transaction_hash":
        tx["tx_hash"],

        "status":
        tx["status"]

    }