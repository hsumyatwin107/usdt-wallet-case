from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Wallet, Transaction
from app.schemas import TransferRequest

from app.services.blockchain import create_transaction


router = APIRouter(
    prefix="/api",
    tags=["Transfers"]
)


@router.post("/transfers")
def transfer(
    data: TransferRequest,
    db: Session = Depends(get_db)
):

    # Validate transfer amount
    if data.amount <= 0:

        raise HTTPException(
            status_code=400,
            detail="Amount must be greater than zero"
        )


    # Prevent sending to same user
    if data.from_user_id == data.to_user_id:

        raise HTTPException(
            status_code=400,
            detail="Cannot transfer to yourself"
        )


    # Prevent duplicate transfer requests
    existing_transaction = (
        db.query(Transaction)
        .filter(
            Transaction.client_request_id
            ==
            data.client_request_id
        )
        .first()
    )


    if existing_transaction:

        return {
            "message":
            "Transaction already processed",

            "tx_hash":
            existing_transaction.tx_hash,

            "status":
            existing_transaction.status
        }


    # Get sender
    sender = (
        db.query(User)
        .filter(
            User.id ==
            data.from_user_id
        )
        .first()
    )


    if not sender:

        raise HTTPException(
            status_code=404,
            detail="Sender not found"
        )


    # Get receiver
    receiver = (
        db.query(User)
        .filter(
            User.id ==
            data.to_user_id
        )
        .first()
    )


    if not receiver:

        raise HTTPException(
            status_code=404,
            detail="Receiver not found"
        )


    # Check balance
    if sender.balance < data.amount:

        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )


    # Get wallets
    sender_wallet = (
        db.query(Wallet)
        .filter(
            Wallet.user_id ==
            sender.id
        )
        .first()
    )


    receiver_wallet = (
        db.query(Wallet)
        .filter(
            Wallet.user_id ==
            receiver.id
        )
        .first()
    )


    if not sender_wallet or not receiver_wallet:

        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )


    # Create simulated blockchain transaction
    blockchain_tx = create_transaction(

        sender=
        sender_wallet.address,

        receiver=
        receiver_wallet.address,

        amount=
        data.amount
    )


    # Save blockchain transaction history
    transaction = Transaction(

        tx_hash=
        blockchain_tx["tx_hash"],

        client_request_id=
        data.client_request_id,

        sender=
        blockchain_tx["sender"],

        receiver=
        blockchain_tx["receiver"],

        amount=
        data.amount,

        asset=
        data.asset,

        status=
        blockchain_tx["status"],

        confirmations=
        blockchain_tx["confirmations"]

    )


    try:

        db.add(transaction)


        # Handle failed blockchain transaction
        if blockchain_tx["status"] == "FAILED":

            db.commit()

            raise HTTPException(
                status_code=400,
                detail="Blockchain transaction failed"
            )


        # Update balances only after confirmation
        if blockchain_tx["status"] == "CONFIRMED":

            sender.balance -= data.amount

            receiver.balance += data.amount


        db.commit()

        db.refresh(transaction)


    except HTTPException:

        raise


    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Transfer failed: {str(e)}"
        )


    return {

        "message":
        "Transfer completed",

        "tx_hash":
        transaction.tx_hash,

        "status":
        transaction.status,

        "from":
        sender.id,

        "to":
        receiver.id,

        "amount":
        transaction.amount,

        "asset":
        transaction.asset
    }