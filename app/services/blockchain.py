import uuid


def generate_wallet():

    return {

        "address":
        "0x" + uuid.uuid4().hex[:40],

        "private_key":
        uuid.uuid4().hex
    }

def create_transaction(
        sender,
        receiver,
        amount
):

    return {

        "tx_hash":
        "0x" + uuid.uuid4().hex,

        "sender":
        sender,

        "receiver":
        receiver,

        "amount":
        amount,

        "status":
        "CONFIRMED",

        "confirmations":
        12
    }