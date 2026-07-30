import uuid
import hashlib


# Generate a simulated blockchain wallet
def generate_wallet():

    private_key = uuid.uuid4().hex

    address = (
        "0x"
        + hashlib.sha256(
            private_key.encode()
        ).hexdigest()[:40]
    )

    return {

        "address": address,

        "private_key": private_key
    }


# Create a simulated blockchain transaction
def create_transaction(
        sender,
        receiver,
        amount
):

    transaction_data = (
        f"{sender}-{receiver}-{amount}"
    )


    tx_hash = (
        "0x"
        + hashlib.sha256(
            transaction_data.encode()
        ).hexdigest()
    )


    return {

        "tx_hash": tx_hash,

        "sender": sender,

        "receiver": receiver,

        "amount": amount,

        "status": "CONFIRMED",

        "confirmations": 12
    }