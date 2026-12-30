import asyncio
import json

from solana.rpc.async_api import AsyncClient
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.message import Message
from solders.transaction import VersionedTransaction

from spl.token.instructions import (
    create_associated_token_account,
    get_associated_token_address,
)

RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"

MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"
RECIPIENT_ADDRESS = "2ujqAFqEkBLGos7N4ZqG6Kzab2v2jcfmtLYnmfKtBKgh"


def load_wallet(path):
    with open(path, "r") as f:
        return Keypair.from_bytes(bytes(json.load(f)))


async def main():
    wallet = load_wallet(WALLET_PATH)
    mint = Pubkey.from_string(MINT_ADDRESS)
    recipient = Pubkey.from_string(RECIPIENT_ADDRESS)

    recipient_ata = get_associated_token_address(
        recipient,
        mint,
    )

    async with AsyncClient(RPC_URL) as client:
        existing = await client.get_account_info(recipient_ata)

        print("Recipient token account preparation")
        print("------------------------------------")
        print("Network: Solana Devnet")
        print("Creator wallet:", wallet.pubkey())
        print("Recipient wallet:", recipient)
        print("Mint:", mint)
        print("Recipient ATA:", recipient_ata)

        if existing.value is not None:
            print("Recipient ATA already exists.")
            print("No transaction needed.")
            return

        rent = await client.get_minimum_balance_for_rent_exemption(165)
        print("Required account rent:", rent.value / 1_000_000_000, "SOL")

        instruction = create_associated_token_account(
            payer=wallet.pubkey(),
            owner=recipient,
            mint=mint,
        )

        blockhash_response = await client.get_latest_blockhash()
        message = Message.new_with_blockhash(
            [instruction],
            wallet.pubkey(),
            blockhash_response.value.blockhash,
        )

        transaction = VersionedTransaction(message, [wallet])

        print("ATA does not exist yet.")
        print("Transaction instructions:", len(message.instructions))
        print("Required signatures:", message.header.num_required_signatures)
        print("Serialized size:", len(bytes(transaction)), "bytes")
        print("Signed: Yes")
        print("Submitting to Devnet...")

        result = await client.send_raw_transaction(
            bytes(transaction)
        )

        print()
        print("Transaction submitted.")
        print("Signature:", result.value)
        print(
            "Explorer:",
            "https://explorer.solana.com/tx/"
            + str(result.value)
            + "?cluster=devnet"
        )

if __name__ == "__main__":
    asyncio.run(main())
