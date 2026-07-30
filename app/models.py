from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime
)

from datetime import datetime

from .database import Base

class User(Base):

    __tablename__="users"


    id = Column(
        Integer,
        primary_key=True
    )


    email = Column(
        String,
        unique=True,
        nullable=False
    )


    balance = Column(
        Numeric(18,6),
        default=0
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

class Wallet(Base):

    __tablename__="wallets"


    id = Column(
        Integer,
        primary_key=True
    )


    user_id = Column(
        Integer,
        unique=True
    )


    address = Column(
        String,
        unique=True
    )


    encrypted_private_key = Column(
        String
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

class Transaction(Base):

    __tablename__="transactions"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tx_hash = Column(
        String,
        unique=True,
        nullable=False
    )


    client_request_id = Column(
        String,
        unique=True,
        nullable=True
    )


    sender = Column(
        String,
        nullable=False
    )


    receiver = Column(
        String,
        nullable=False
    )


    amount = Column(
        Numeric(18,6),
        nullable=False
    )

    asset = Column(
        String,
        default="USDT"
    )


    status = Column(
        String,
        default="PENDING"
    )


    confirmations = Column(
        Integer,
        default=0
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )