from unittest.mock import patch


def create_user(client, email):

    response = client.post(
        "/api/users",
        json={
            "email": email
        }
    )

    return response.json()


def create_wallet(client, user_id):

    response = client.post(
        f"/api/users/{user_id}/wallet"
    )

    return response.json()


# Test creating two users
def test_create_users(client):

    user1 = create_user(
        client,
        "user1@test.com"
    )

    user2 = create_user(
        client,
        "user2@test.com"
    )

    assert user1["email"] == "user1@test.com"
    assert user2["email"] == "user2@test.com"


# Test generating unique wallet addresses
def test_wallet_creation(client):

    user1 = create_user(
        client,
        "wallet1@test.com"
    )

    user2 = create_user(
        client,
        "wallet2@test.com"
    )

    wallet1 = create_wallet(
        client,
        user1["id"]
    )

    wallet2 = create_wallet(
        client,
        user2["id"]
    )

    assert wallet1["wallet_address"] != wallet2["wallet_address"]


# Test depositing 1000 USDT to user wallet
def test_deposit_1000_usdt(client):

    user = create_user(
        client,
        "deposit@test.com"
    )

    wallet = create_wallet(
        client,
        user["id"]
    )

    response = client.post(
        f"/api/wallets/{wallet['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    assert response.status_code == 200

    balance = client.get(
        f"/api/users/{user['id']}/balance"
    )

    assert float(
        balance.json()["balance"]
    ) == 1000


# Test transferring 250 USDT from user A to user B
def test_transfer_250_usdt(client):

    user_a = create_user(
        client,
        "sender@test.com"
    )

    user_b = create_user(
        client,
        "receiver@test.com"
    )

    wallet_a = create_wallet(
        client,
        user_a["id"]
    )

    create_wallet(
        client,
        user_b["id"]
    )

    client.post(
        f"/api/wallets/{wallet_a['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    response = client.post(
        "/api/transfers",
        json={
            "from_user_id": user_a["id"],
            "to_user_id": user_b["id"],
            "amount": "250",
            "asset": "USDT",
            "client_request_id": "transfer-001"
        }
    )

    assert response.status_code == 200

    balance_a = client.get(
        f"/api/users/{user_a['id']}/balance"
    )

    balance_b = client.get(
        f"/api/users/{user_b['id']}/balance"
    )

    assert float(balance_a.json()["balance"]) == 750
    assert float(balance_b.json()["balance"]) == 250


# Test rejecting transfer with insufficient balance
def test_insufficient_balance(client):

    user_a = create_user(
        client,
        "poor@test.com"
    )

    user_b = create_user(
        client,
        "target@test.com"
    )

    create_wallet(
        client,
        user_a["id"]
    )

    create_wallet(
        client,
        user_b["id"]
    )

    response = client.post(
        "/api/transfers",
        json={
            "from_user_id": user_a["id"],
            "to_user_id": user_b["id"],
            "amount": "500",
            "asset": "USDT",
            "client_request_id": "insufficient-001"
        }
    )

    assert response.status_code == 400


# Test processing the same deposit transaction twice
def test_duplicate_deposit(client):

    user = create_user(
        client,
        "duplicate@test.com"
    )

    wallet = create_wallet(
        client,
        user["id"]
    )

    client.post(
        f"/api/wallets/{wallet['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    client.post(
        f"/api/wallets/{wallet['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    balance = client.get(
        f"/api/users/{user['id']}/balance"
    )

    assert float(
        balance.json()["balance"]
    ) == 1000


# Test resubmitting the same transfer request
def test_duplicate_transfer(client):

    user_a = create_user(
        client,
        "duplicate_a@test.com"
    )

    user_b = create_user(
        client,
        "duplicate_b@test.com"
    )

    wallet_a = create_wallet(
        client,
        user_a["id"]
    )

    create_wallet(
        client,
        user_b["id"]
    )

    client.post(
        f"/api/wallets/{wallet_a['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    payload = {
        "from_user_id": user_a["id"],
        "to_user_id": user_b["id"],
        "amount": "250",
        "asset": "USDT",
        "client_request_id": "same-transfer"
    }

    client.post(
        "/api/transfers",
        json=payload
    )

    response = client.post(
        "/api/transfers",
        json=payload
    )

    assert response.json()["message"] == (
        "Transaction already processed"
    )


# Test rejecting negative or zero amount transfers
def test_negative_or_zero_transfer(client):

    user_a = create_user(
        client,
        "negative_a@test.com"
    )

    user_b = create_user(
        client,
        "negative_b@test.com"
    )

    create_wallet(
        client,
        user_a["id"]
    )

    create_wallet(
        client,
        user_b["id"]
    )

    zero_response = client.post(
        "/api/transfers",
        json={
            "from_user_id": user_a["id"],
            "to_user_id": user_b["id"],
            "amount": "0",
            "asset": "USDT",
            "client_request_id": "zero-transfer"
        }
    )

    assert zero_response.status_code == 400

    negative_response = client.post(
        "/api/transfers",
        json={
            "from_user_id": user_a["id"],
            "to_user_id": user_b["id"],
            "amount": "-50",
            "asset": "USDT",
            "client_request_id": "negative-transfer"
        }
    )

    assert negative_response.status_code == 400


# Test failed blockchain transaction does not update balance
def test_failed_blockchain_transaction(client):

    user_a = create_user(
        client,
        "fail_a@test.com"
    )

    user_b = create_user(
        client,
        "fail_b@test.com"
    )

    wallet_a = create_wallet(
        client,
        user_a["id"]
    )

    wallet_b = create_wallet(
        client,
        user_b["id"]
    )

    client.post(
        f"/api/wallets/{wallet_a['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    with patch(
        "app.routers.transfers.create_transaction"
    ) as mock:

        mock.return_value = {
            "tx_hash": "failed_tx",
            "sender": wallet_a["wallet_address"],
            "receiver": wallet_b["wallet_address"],
            "amount": "250",
            "status": "FAILED",
            "confirmations": 0
        }

        response = client.post(
            "/api/transfers",
            json={
                "from_user_id": user_a["id"],
                "to_user_id": user_b["id"],
                "amount": "250",
                "asset": "USDT",
                "client_request_id": "failed-transfer"
            }
        )

    assert response.status_code == 400


# Test verifying transaction history records
def test_transaction_history(client):

    user = create_user(
        client,
        "history@test.com"
    )

    wallet = create_wallet(
        client,
        user["id"]
    )

    client.post(
        f"/api/wallets/{wallet['wallet_id']}/deposit",
        json={
            "amount": "1000",
            "asset": "USDT"
        }
    )

    response = client.get(
        f"/api/users/{user['id']}/transactions"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1