# USDT Wallet Case - FastAPI Blockchain Simulation

## Overview

This project implements a simple cryptocurrency wallet system that simulates USDT ERC-20 token transfers.

The purpose of this project is to demonstrate:

- Blockchain wallet creation
- Public key, private key and wallet address concepts
- ERC-20 token transfer flow
- Dry-run blockchain transaction simulation
- User balance management
- Transaction history tracking
- Backend API development
- Database modeling
- Security and error handling

The project does not use real money or mainnet blockchain networks.

Instead, a dry-run blockchain simulation is implemented where transactions behave like real blockchain transactions with:

- Transaction hash
- Sender address
- Receiver address
- Amount
- Token type
- Confirmation count
- Transaction status

---

# Technology Stack

## Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- Pytest

## Database

- PostgreSQL

## Blockchain Layer

Custom dry-run blockchain simulation.

The simulation models ERC-20 USDT transfer behavior without connecting to Ethereum or BSC networks.

---

# Project Architecture

```
Client
   |
   |
FastAPI Application
   |
   |
   |------ User Router
   |
   |------ Wallet Router
   |
   |------ Transfer Router
   |
   |------ Blockchain Service
   |
   |
PostgreSQL Database
```

---

# Features

## User Management

The system supports:

- Creating users
- Creating blockchain wallets
- Managing USDT balances
- Viewing transaction history


Example users:

```
User A
User B
```

---

# Wallet Creation

Each user receives a unique blockchain wallet.

A wallet contains:

```
Public Address
Private Key
```

Example:

```
Address:

0x8f23a4d8b91f.....


Private Key:

stored securely
```

The private key is never returned from any API endpoint.

---

# Blockchain Simulation

Because real blockchain usage was not required, a dry-run blockchain service was implemented.

A simulated transaction contains:

```
Transaction Hash
Sender Address
Receiver Address
Amount
Token
Status
Confirmations
Created Date
```

Example:

```json
{
    "tx_hash": "0xabc123",
    "sender": "0x111",
    "receiver": "0x222",
    "amount": "250",
    "asset": "USDT",
    "status": "CONFIRMED",
    "confirmations": 12
}
```

Transaction states:

```
PENDING
CONFIRMED
FAILED
```

---

# Database Design

## User Table

Stores user information.

Fields:

```
id
email
balance
created_at
updated_at
```

Example:

```
id: 1
email: user@test.com
balance: 1000 USDT
```

---

## Wallet Table

Stores blockchain wallet information.

Fields:

```
id
user_id
wallet_address
encrypted_private_key
created_at
```

Relationship:

```
One User
     |
     |
     One Wallet
```

---

## Transaction Table

Stores blockchain transaction history.

Fields:

```
id
tx_hash
client_request_id
sender
receiver
amount
asset
status
confirmations
created_at
```

---

# Application Flow

## 1. Create Users

Two users are created:

```
User A
User B
```

---

## 2. Create Wallets

Each user receives a unique wallet:

```
User A
 |
 Wallet A


User B
 |
 Wallet B
```

---

## 3. Deposit USDT

A dry-run deposit is executed:

```
1000 USDT
```

The transaction is stored.

After confirmation:

```
User A Balance = 1000 USDT
```

---

## 4. Transfer USDT

User A sends:

```
250 USDT
```

to User B.

Before transfer:

```
User A:
1000 USDT


User B:
0 USDT
```

After successful transfer:

```
User A:
750 USDT


User B:
250 USDT
```

---

# API Documentation

Swagger documentation is available:

```
http://127.0.0.1:8000/docs
```

---

# API Endpoints

## Create User

### POST

```
/api/users
```

Request:

```json
{
    "email": "user@test.com"
}
```

Response:

```json
{
    "id": 1,
    "email": "user@test.com"
}
```

---

# Create Wallet

### POST

```
/api/users/{user_id}/wallet
```

Example:

```
/api/users/1/wallet
```

Response:

```json
{
    "wallet_id": 1,
    "wallet_address": "0x123456789"
}
```

Private key is not returned.

---

# Deposit USDT

### POST

```
/api/wallets/{wallet_id}/deposit
```

Request:

```json
{
    "amount": "1000",
    "asset": "USDT"
}
```

Example result:

```json
{
    "tx_hash": "0xabc123",
    "status": "CONFIRMED"
}
```

---

# Transfer USDT

### POST

```
/api/transfers
```

Request:

```json
{
    "from_user_id":1,
    "to_user_id":2,
    "amount":"250",
    "asset":"USDT",
    "client_request_id":"transfer-001"
}
```

Successful result:

```json
{
    "message":"Transfer completed",
    "status":"CONFIRMED",
    "amount":"250",
    "asset":"USDT"
}
```

---

# Check Balance

### GET

```
/api/users/{user_id}/balance
```

Example response:

```json
{
    "balance":"750",
    "asset":"USDT"
}
```

---

# Transaction History

### GET

```
/api/users/{user_id}/transactions
```

Returns all transactions belonging to the user.

---

# Security Considerations

## Private Key Protection

Private keys are sensitive information.

Current implementation:

- Private keys are generated internally
- Private keys are never returned by APIs
- Private keys are never written to logs


Production systems should use:

- Hardware Security Modules (HSM)
- Cloud Key Management Services
- Encrypted key storage
- Multi-signature wallets

---

## Decimal Calculation

Cryptocurrency values require precise calculations.

Float values are not used.

The system uses:

```
Decimal
```

instead of:

```
float
```

to avoid precision errors.

Example:

Incorrect:

```
0.1 + 0.2 = 0.30000000000000004
```

Correct:

```
Decimal("0.1") + Decimal("0.2")
=
Decimal("0.3")
```

---

## Transaction Idempotency

The system prevents duplicate processing.

Deposit duplication is prevented using:

```
Transaction Hash
```

Transfer duplication is prevented using:

```
client_request_id
```

Example:

First request:

```
transfer-001
```

Second identical request:

```
transfer-001
```

Result:

```
Transaction already processed
```

Balance is not changed twice.

---

## Database Transaction Safety

Balance updates and transaction records are handled together.

Successful transaction:

```
Create Transaction
        |
Update Balances
        |
Commit Database
```

Failed transaction:

```
Create FAILED Transaction
        |
No Balance Change
```

---

# Validation Rules

The system prevents:

- Negative transfers
- Zero amount transfers
- Self transfers
- Insufficient balance transfers
- Duplicate transactions
- Missing wallets
- Invalid users

---

# Installation

Clone repository:

```bash
git clone <repository-url>
```

Go into project:

```bash
cd usdt_wallet_case
```

Create virtual environment:

```bash
python3 -m venv venv
```

Activate:

Mac/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Environment Configuration

Create:

```
.env
```

Example:

```
DATABASE_URL=postgresql://username:password@localhost/usdt_wallet
```

---

# Run Application

Start FastAPI server:

```bash
uvicorn main:app --reload
```

Application:

```
http://127.0.0.1:8000
```

Swagger:

```
http://127.0.0.1:8000/docs
```

---

# Running Tests

Run:

```bash
PYTHONPATH=. pytest
```

Current result:

```
10 passed
```

Test scenarios include:

- User creation
- Wallet creation
- Unique wallet addresses
- USDT deposit
- Duplicate deposit
- USDT transfer
- Duplicate transfer
- Insufficient balance transfer
- Invalid amount transfer
- Failed blockchain transaction
- Transaction history validation

---

# Future Improvements

For a production-level wallet system:

- Real Ethereum/BSC integration using Web3.py
- ERC-20 smart contract interaction
- Blockchain event listeners
- Background transaction confirmation workers
- JWT authentication
- Role-based access control
- Encrypted private key vault
- Redis transaction queue
- Multi-signature wallet support
- Rate limiting
- Audit logging

---

# Author

Hsu Myat Win

Computer Engineering

FastAPI Blockchain Wallet Case Study