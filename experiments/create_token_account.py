import asyncio
import json

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction

from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Confirmed

from spl.token.instructions import (
    create_associated_token_account,
    get_associated_token_address,
)


RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"

MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"


def load_wallet(path):
    with open(path) as f:
        return Keypair.from_bytes(bytes(json.load(f)))


async def main():
    wallet = load_wallet(WALLET_PATH)
    mint = Pubkey.from_string(MINT_ADDRESS)

    ata = get_associated_token_address(wallet.pubkey(), mint)

    async with AsyncClient(RPC_URL) as client:
        existing = await client.get_account_info(ata)

        if existing.value is not None:
            print("Token account already exists.")
            print("Address:", ata)
            return

        blockhash_response = await client.get_latest_blockhash(
            commitment=Confirmed
        )

        instruction = create_associated_token_account(
            payer=wallet.pubkey(),
            owner=wallet.pubkey(),
            mint=mint,
        )

        transaction = Transaction.new_signed_with_payer(
            [instruction],
            wallet.pubkey(),
            [wallet],
            blockhash_response.value.blockhash,
        )

        print("Network: Solana Devnet")
        print("Mint:", mint)
        print("Wallet:", wallet.pubkey())
        print("Associated token account:", ata)

        confirmation = input("\nCreate this token account? Type YES: ")

        if confirmation != "YES":
            print("Cancelled. No transaction submitted.")
            return

        result = await client.send_raw_transaction(bytes(transaction))
        signature = result.value

        print("\nTransaction submitted.")
        print("Signature:", signature)
        print("Waiting for confirmation...")

        status = await client.confirm_transaction(
            signature,
            commitment=Confirmed,
            last_valid_block_height=(
                blockhash_response.value.last_valid_block_height
            ),
        )

        if status.value[0].err is not None:
            raise RuntimeError(f"Transaction failed: {status.value[0].err}")

        print("\nAssociated token account created.")
        print("Address:", ata)


if __name__ == "__main__":
    asyncio.run(main())
