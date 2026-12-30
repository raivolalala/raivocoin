import asyncio

from solana.rpc.async_api import AsyncClient
from solders.message import Message
from solders.transaction import Transaction

from build_metadata_instruction import (
    load_wallet,
    build_instruction,
    MINT_ADDRESS,
)


RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"


async def main():
    wallet = load_wallet(WALLET_PATH)

    from solders.pubkey import Pubkey

    mint = Pubkey.from_string(MINT_ADDRESS)

    from build_metadata_instruction import METADATA_PROGRAM_ID

    metadata_pda, _ = Pubkey.find_program_address(
        [
            b"metadata",
            bytes(METADATA_PROGRAM_ID),
            bytes(mint),
        ],
        METADATA_PROGRAM_ID,
    )

    instruction = build_instruction(wallet, mint, metadata_pda)

    async with AsyncClient(RPC_URL) as client:
        response = await client.get_latest_blockhash()
        recent_blockhash = response.value.blockhash

    message = Message.new_with_blockhash(
        [instruction],
        wallet.pubkey(),
        recent_blockhash,
    )

    transaction = Transaction.new_unsigned(message)

    print("Unsigned transaction constructed")
    print("--------------------------------")
    print("Fee payer:", wallet.pubkey())
    print("Recent blockhash:", recent_blockhash)
    print("Instructions:", len(message.instructions))
    print("Required signatures:", message.header.num_required_signatures)
    print("Account keys:")

    for account in message.account_keys:
        print(" ", account)

    print()
    print("Transaction serialized size:", len(bytes(transaction)), "bytes")
    print("Signed: No")
    print("Submitted: No")


if __name__ == "__main__":
    asyncio.run(main())
