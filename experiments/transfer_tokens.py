import asyncio
import json

from solana.rpc.async_api import AsyncClient
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.message import Message
from solders.transaction import VersionedTransaction

from spl.token.constants import TOKEN_PROGRAM_ID
from spl.token.instructions import (
    get_associated_token_address,
    transfer_checked,
    TransferCheckedParams,
)

RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"

MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"
RECIPIENT_ADDRESS = "2ujqAFqEkBLGos7N4ZqG6Kzab2v2jcfmtLYnmfKtBKgh"

AMOUNT = 100
DECIMALS = 9


def load_wallet(path):
    with open(path, "r") as f:
        return Keypair.from_bytes(bytes(json.load(f)))


async def main():
    wallet = load_wallet(WALLET_PATH)
    mint = Pubkey.from_string(MINT_ADDRESS)
    recipient = Pubkey.from_string(RECIPIENT_ADDRESS)

    source_ata = get_associated_token_address(
        wallet.pubkey(), mint
    )
    destination_ata = get_associated_token_address(
        recipient, mint
    )

    async with AsyncClient(RPC_URL) as client:
        source = await client.get_token_account_balance(source_ata)
        destination = await client.get_token_account_balance(destination_ata)

        amount_raw = AMOUNT * (10 ** DECIMALS)

        if int(source.value.amount) < amount_raw:
            raise ValueError("Insufficient token balance.")

        instruction = transfer_checked(
            TransferCheckedParams(
                program_id=TOKEN_PROGRAM_ID,
                source=source_ata,
                mint=mint,
                dest=destination_ata,
                owner=wallet.pubkey(),
                amount=amount_raw,
                decimals=DECIMALS,
            )
        )

        blockhash = await client.get_latest_blockhash()

        message = Message.new_with_blockhash(
            [instruction],
            wallet.pubkey(),
            blockhash.value.blockhash,
        )

        transaction = VersionedTransaction(message, [wallet])

        print("Raivokoin transfer preparation")
        print("--------------------------------")
        print("Network: Solana Devnet")
        print("Sender:", wallet.pubkey())
        print("Recipient:", recipient)
        print("Mint:", mint)
        print("Source ATA:", source_ata)
        print("Destination ATA:", destination_ata)
        print("Transfer amount:", AMOUNT, "RAIVOKOIN")
        print("Raw token amount:", amount_raw)
        print("Sender balance:", source.value.ui_amount)
        print("Recipient balance:", destination.value.ui_amount)
        print("Required signatures:", message.header.num_required_signatures)
        print("Serialized size:", len(bytes(transaction)), "bytes")
        print("Signed: Yes")
        print("Submitting to Devnet...")

        result = await client.send_raw_transaction(
            bytes(transaction)
        )

        print()
        print("Transfer submitted.")
        print("Signature:", result.value)
        print(
            "Explorer:",
            "https://explorer.solana.com/tx/"
            + str(result.value)
            + "?cluster=devnet"
        )

if __name__ == "__main__":
    asyncio.run(main())
