
import asyncio
import json
import os

from solders.keypair import Keypair
from solders.system_program import create_account, CreateAccountParams
from solders.transaction import Transaction

from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Confirmed

from spl.token.constants import MINT_LEN, TOKEN_PROGRAM_ID
from spl.token.instructions import initialize_mint, InitializeMintParams


RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"
MINT_PATH = "wallets/devnet-mint.json"

DECIMALS = 9


def load_wallet(path):
    with open(path) as f:
        return Keypair.from_bytes(bytes(json.load(f)))


def save_keypair(keypair, path):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(list(bytes(keypair)), f)


async def main():
    wallet = load_wallet(WALLET_PATH)

    if os.path.exists(MINT_PATH):
        mint = load_wallet(MINT_PATH)
        print("Reusing existing mint keypair.")
    else:
        mint = Keypair()
        save_keypair(mint, MINT_PATH)

    async with AsyncClient(RPC_URL) as client:
        rent = await client.get_minimum_balance_for_rent_exemption(MINT_LEN)
        blockhash_response = await client.get_latest_blockhash(
            commitment=Confirmed
        )

        create_mint_account = create_account(
            CreateAccountParams(
                from_pubkey=wallet.pubkey(),
                to_pubkey=mint.pubkey(),
                lamports=rent.value,
                space=MINT_LEN,
                owner=TOKEN_PROGRAM_ID,
            )
        )

        initialize_mint_account = initialize_mint(
            InitializeMintParams(
                decimals=DECIMALS,
                program_id=TOKEN_PROGRAM_ID,
                mint=mint.pubkey(),
                mint_authority=wallet.pubkey(),
                freeze_authority=None,
            )
        )

        transaction = Transaction.new_signed_with_payer(
            [create_mint_account, initialize_mint_account],
            wallet.pubkey(),
            [wallet, mint],
            blockhash_response.value.blockhash,
        )

        print("Network: Solana Devnet")
        print("Mint address:", mint.pubkey())
        print("Decimals:", DECIMALS)
        print("Mint authority:", wallet.pubkey())
        print("Freeze authority: None")
        print("Initial supply: 0")
        print("Rent-exempt deposit:", rent.value, "lamports")

        confirmation = input("\nSubmit this transaction? Type YES: ")

        if confirmation != "YES":
            print("Cancelled. No transaction submitted.")
            print("Mint keypair remains safely stored:", MINT_PATH)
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
            raise RuntimeError(
                f"Transaction failed: {status.value[0].err}"
            )

        print("\nMint account successfully created and initialized.")
        print("Mint address:", mint.pubkey())
        print("Mint keypair saved at:", MINT_PATH)


if __name__ == "__main__":
    asyncio.run(main())

