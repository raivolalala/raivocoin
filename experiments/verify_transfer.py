import asyncio

from solana.rpc.async_api import AsyncClient
from solders.signature import Signature
from solders.pubkey import Pubkey
from spl.token.instructions import get_associated_token_address

RPC_URL = "https://api.devnet.solana.com"

MINT = Pubkey.from_string(
    "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"
)

SENDER = Pubkey.from_string(
    "AiTHJVYLnd4R2YzMJSc2Mo3FbhnWGdxtXxuWvex5xZ7w"
)

RECIPIENT = Pubkey.from_string(
    "2ujqAFqEkBLGos7N4ZqG6Kzab2v2jcfmtLYnmfKtBKgh"
)

SIGNATURE = (
    "5REvaZeZY42kssehot7NyyEzKmTnFEYPKTnPLpPFVKSBcJQJpBof2aiAwLdMXXj8m5ZGCFv9YAhzCXfnkjB2PEBm"
)


async def main():
    source_ata = get_associated_token_address(SENDER, MINT)
    destination_ata = get_associated_token_address(RECIPIENT, MINT)

    async with AsyncClient(RPC_URL) as client:
        status = await client.get_signature_statuses(
            [Signature.from_string(SIGNATURE)],
            search_transaction_history=True,
        )
        confirmation = status.value[0]

        print("Transfer verification")
        print("---------------------")

        if confirmation is None:
            print("Transaction status: Not found yet")
            return

        print("Confirmation status:", confirmation.confirmation_status)
        print("Transaction error:", confirmation.err)

        source = await client.get_token_account_balance(source_ata)
        destination = await client.get_token_account_balance(destination_ata)

        print("Sender balance:", source.value.ui_amount)
        print("Recipient balance:", destination.value.ui_amount)


if __name__ == "__main__":
    asyncio.run(main())
