
import asyncio
import json

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction

from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Confirmed

from spl.token.constants import TOKEN_PROGRAM_ID
from spl.token.instructions import mint_to_checked, MintToCheckedParams


RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"

MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"
TOKEN_ACCOUNT = "8QeLLCmarqoDuV5oULeRWb89C15Ncdw5yTLS3Cj2wrBS"

DECIMALS = 9
AMOUNT = 1_000_000
BASE_UNITS = AMOUNT * (10 ** DECIMALS)


def load_wallet(path):
    with open(path) as f:
        return Keypair.from_bytes(bytes(json.load(f)))


async def main():
    wallet = load_wallet(WALLET_PATH)
    mint = Pubkey.from_string(MINT_ADDRESS)
    destination = Pubkey.from_string(TOKEN_ACCOUNT)

    async with AsyncClient(RPC_URL) as client:

        # Check current mint supply.
        supply_response = await client.get_token_supply(mint)
        supply = supply_response.value

        if supply.decimals != DECIMALS:
            raise ValueError("Unexpected mint decimals.")

        if int(supply.amount) != 0:
            raise ValueError(
                "Mint already has a supply. Refusing to mint again."
            )

        # Check destination account balance.
        balance_response = await client.get_token_account_balance(
            destination
        )

        if int(balance_response.value.amount) != 0:
            raise ValueError(
                "Destination account is not empty. Refusing to continue."
            )

        blockhash_response = await client.get_latest_blockhash(
            commitment=Confirmed
        )

        instruction = mint_to_checked(
            MintToCheckedParams(
                program_id=TOKEN_PROGRAM_ID,
                mint=mint,
                dest=destination,
                mint_authority=wallet.pubkey(),
                amount=BASE_UNITS,
                decimals=DECIMALS,
                signers=[],
            )
        )

        transaction = Transaction.new_signed_with_payer(
            [instruction],
            wallet.pubkey(),
            [wallet],
            blockhash_response.value.blockhash,
        )

        print("Network: Solana Devnet")
        print("Mint:", mint)
        print("Destination:", destination)
        print("Amount:", f"{AMOUNT:,} RAIVOKOIN")
        print("Base units:", f"{BASE_UNITS:,}")
        print("Decimals:", DECIMALS)
        print("Current supply:", supply.ui_amount)

        confirmation = input(
            "\nMint 1,000,000 RAIVOKOIN? Type YES: "
        )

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
            raise RuntimeError(
                f"Transaction failed: {status.value[0].err}"
            )

        # Verify the resulting supply and balance.
        new_supply = (await client.get_token_supply(mint)).value
        new_balance = (
            await client.get_token_account_balance(destination)
        ).value

        print("\nMinting confirmed!")
        print("Total supply:", new_supply.ui_amount)
        print("Wallet balance:", new_balance.ui_amount)


if __name__ == "__main__":
    asyncio.run(main())

