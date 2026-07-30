from pydantic import BaseModel, EmailStr
from decimal import Decimal

class UserCreate(BaseModel):
    email: EmailStr

class DepositRequest(BaseModel):

    amount: Decimal
    asset: str = "USDT"

class TransferRequest(BaseModel):

    from_user_id: int
    to_user_id: int
    amount: Decimal
    asset: str = "USDT"
    client_request_id: str

class BalanceResponse(BaseModel):

    user_id: int
    balance: Decimal
    asset: str

class TransactionResponse(BaseModel):

    tx_hash: str
    sender: str
    receiver: str
    amount: Decimal
    asset: str
    status: str
    confirmations: int