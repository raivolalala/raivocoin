import asyncio
import base64
import struct

from solana.rpc.async_api import AsyncClient
from solders.pubkey import Pubkey

from build_metadata_instruction import (
    MINT_ADDRESS,
    METADATA_PROGRAM_ID,
)

RPC_URL = "https://api.devnet.solana.com"

EXPECTED_NAME = "Raivokoin"
EXPECTED_SYMBOL = "RAIVOKOIN"
EXPECTED_URI = (
    "https://raw.githubusercontent.com/"
    "raivolalala/raivocoin/main/metadata.json"
)


def read_string(data, offset):
    length = struct.unpack_from("<I", data, offset)[0]
    offset += 4

    value = data[offset:offset + length].decode("utf-8").rstrip("\x00")
    offset += length

    return value, offset


async def main():
    mint = Pubkey.from_string(MINT_ADDRESS)

    metadata_pda, _ = Pubkey.find_program_address(
        [
            b"metadata",
            bytes(METADATA_PROGRAM_ID),
            bytes(mint),
        ],
        METADATA_PROGRAM_ID,
    )

    async with AsyncClient(RPC_URL) as client:
        response = await client.get_account_info(metadata_pda)

    account = response.value

    if account is None:
        print("Metadata account not found.")
        return

    data = bytes(account.data)

    # Metadata account layout:
    # key (1 byte), update authority (32), mint (32), DataV2
    key = data[0]
    update_authority = Pubkey.from_bytes(data[1:33])
    stored_mint = Pubkey.from_bytes(data[33:65])

    offset = 65

    name, offset = read_string(data, offset)
    symbol, offset = read_string(data, offset)
    uri, offset = read_string(data, offset)

    seller_fee = struct.unpack_from("<H", data, offset)[0]
    offset += 2

    print("On-chain metadata verification")
    print("--------------------------------")
    print("Metadata PDA:", metadata_pda)
    print("Account owner:", account.owner)
    print("Account size:", len(data), "bytes")
    print("Metadata key:", key)
    print("Update authority:", update_authority)
    print("Stored mint:", stored_mint)
    print("Name:", name)
    print("Symbol:", symbol)
    print("URI:", uri)
    print("Seller fee:", seller_fee, "basis points")
    print()
    print("Checks:")
    print("Correct owner:", account.owner == METADATA_PROGRAM_ID)
    print("Correct mint:", stored_mint == mint)
    print("Correct name:", name == EXPECTED_NAME)
    print("Correct symbol:", symbol == EXPECTED_SYMBOL)
    print("Correct URI:", uri == EXPECTED_URI)


if __name__ == "__main__":
    asyncio.run(main())
