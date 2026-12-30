import asyncio

from solana.rpc.async_api import AsyncClient
from solders.pubkey import Pubkey

RPC_URL = "https://api.devnet.solana.com"
MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"


async def main():
    mint = Pubkey.from_string(MINT_ADDRESS)

    async with AsyncClient(RPC_URL) as client:
        response = await client.get_token_supply(mint)

    supply = response.value

    print("Mint:", MINT_ADDRESS)
    print("Supply:", supply.ui_amount)
    print("Decimals:", supply.decimals)


if __name__ == "__main__":
    asyncio.run(main())
