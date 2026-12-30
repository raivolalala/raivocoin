import asyncio
import json
import os
import urllib.request

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solana.rpc.async_api import AsyncClient

RPC_URL = "https://api.devnet.solana.com"

WALLET_PATH = "wallets/devnet-wallet.json"
MINT_PATH = "wallets/devnet-mint.json"

METADATA_PROGRAM_ID = Pubkey.from_string(
    "metaqbxxUerdq28cj1RbAWkYQm3ybzjb6a8bt518x1s"
)

SYSTEM_PROGRAM_ID = Pubkey.from_string(
    "11111111111111111111111111111111"
)

MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"

METADATA_URI = (
    "https://raw.githubusercontent.com/"
    "raivolalala/raivocoin/main/metadata.json"
)


def load_keypair(path):
    with open(path, "r") as f:
        return Keypair.from_bytes(bytes(json.load(f)))


async def main():
    if not os.path.exists(WALLET_PATH) or not os.path.exists(MINT_PATH):
        raise FileNotFoundError("Required wallet or mint keypair is missing.")

    wallet = load_keypair(WALLET_PATH)
    mint_keypair = load_keypair(MINT_PATH)
    mint = Pubkey.from_string(MINT_ADDRESS)

    if mint_keypair.pubkey() != mint:
        raise ValueError("Mint keypair does not match the configured mint.")

    metadata_seeds = [
        b"metadata",
        bytes(METADATA_PROGRAM_ID),
        bytes(mint),
    ]

    metadata_pda, _ = Pubkey.find_program_address(
        metadata_seeds,
        METADATA_PROGRAM_ID,
    )

    with urllib.request.urlopen(METADATA_URI, timeout=15) as response:
        metadata = json.loads(response.read().decode("utf-8"))

    if metadata["name"] != "Raivokoin":
        raise ValueError("Unexpected token name in metadata JSON.")

    if metadata["symbol"] != "RAIVOKOIN":
        raise ValueError("Unexpected token symbol in metadata JSON.")

    if len(metadata["name"].encode("utf-8")) > 32:
        raise ValueError("Token name exceeds Metaplex's 32-byte limit.")

    if len(metadata["symbol"].encode("utf-8")) > 10:
        raise ValueError("Token symbol exceeds Metaplex's 10-byte limit.")

    if len(METADATA_URI.encode("utf-8")) > 200:
        raise ValueError("Metadata URI exceeds Metaplex's 200-byte limit.")

    async with AsyncClient(RPC_URL) as client:
        account = await client.get_account_info(metadata_pda)

        if account.value is not None:
            print("Metadata account already exists.")
            print("Address:", metadata_pda)
            return

        rent = await client.get_minimum_balance_for_rent_exemption(607)

        print("Metadata preparation check")
        print("--------------------------")
        print("Network: Solana Devnet")
        print("Wallet:", wallet.pubkey())
        print("Mint:", mint)
        print("Metadata PDA:", metadata_pda)
        print("Name:", metadata["name"])
        print("Symbol:", metadata["symbol"])
        print("URI:", METADATA_URI)
        print("Metadata account size: 607 bytes")
        print("Estimated rent:", rent.value / 1_000_000_000, "SOL")
        print("Wallet balance:", (
            await client.get_balance(wallet.pubkey())
        ).value / 1_000_000_000, "SOL")
        print()
        print("Preparation complete. No transaction submitted.")


if __name__ == "__main__":
    asyncio.run(main())
