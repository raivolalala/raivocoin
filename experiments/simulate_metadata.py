import asyncio

from solana.rpc.async_api import AsyncClient
from solders.message import Message
from solders.transaction import VersionedTransaction
from solders.pubkey import Pubkey

from build_metadata_instruction import (
    load_wallet,
    build_instruction,
    MINT_ADDRESS,
    METADATA_PROGRAM_ID,
)

RPC_URL = "https://api.devnet.solana.com"
WALLET_PATH = "wallets/devnet-wallet.json"


async def main():
    wallet = load_wallet(WALLET_PATH)
    mint = Pubkey.from_string(MINT_ADDRESS)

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

        transaction = VersionedTransaction(message, [wallet])

        # Simulation without signature verification.
        result = await client.simulate_transaction(
            transaction,
            sig_verify=False,
        )

        print("Metadata transaction simulation")
        print("--------------------------------")
        print("Mint:", mint)
        print("Metadata PDA:", metadata_pda)
        print("Simulation error:", result.value.err)
        print("Compute units consumed:", result.value.units_consumed)
        print()
        print("Program logs:")

        if result.value.logs:
            for log in result.value.logs:
                print(log)
        else:
            print("No logs returned.")

        print()
        print("Transaction submitted: No")


if __name__ == "__main__":
    asyncio.run(main())
