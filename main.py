from fastapi import FastAPI
from app.database import Base,engine
from app.routers import users
from app.routers import wallets
from app.routers import transfers
from app.routers import balance
from app.routers import history

Base.metadata.create_all(
    bind=engine
)

app=FastAPI(
    title="USDT Wallet API"
)

app.include_router(
    users.router
)

app.include_router(
    wallets.wallet_router
)

app.include_router(
    wallets.deposit_router
)

app.include_router(
    transfers.router
)

app.include_router(
    balance.router
)

app.include_router(
    history.router
)
@app.get("/")
def home():

    return {
        "message":
        "USDT Wallet Running"
    }