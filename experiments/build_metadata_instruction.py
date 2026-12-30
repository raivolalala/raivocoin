import json
import os
import struct

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.instruction import AccountMeta, Instruction

WALLET_PATH = "wallets/devnet-wallet.json"

MINT_ADDRESS = "7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP"

METADATA_PROGRAM_ID = Pubkey.from_string(
    "metaqbxxUerdq28cj1RbAWkYQm3ybzjb6a8bt518x1s"
)

SYSTEM_PROGRAM_ID = Pubkey.from_string(
    "11111111111111111111111111111111"
)

METADATA_URI = (
    "https://raw.githubusercontent.com/"
    "raivolalala/raivocoin/main/metadata.json"
)


def load_wallet(path):
    with open(path, "r") as f:
        return Keypair.from_bytes(bytes(json.load(f)))


def encode_string(value):
    encoded = value.encode("utf-8")
    return struct.pack("<I", len(encoded)) + encoded


def build_instruction(wallet, mint, metadata_pda):
    # CreateMetadataAccountV3 discriminator
    data = bytes([33])

    # DataV2
    data += encode_string("Raivokoin")
    data += encode_string("RAIVOKOIN")
    data += encode_string(METADATA_URI)
    data += struct.pack("<H", 0)  # Seller fee: 0 basis points

    data += bytes([0])  # Creators: None
    data += bytes([0])  # Collection: None
    data += bytes([0])  # Uses: None

    data += bytes([1])  # Is mutable: True
    data += bytes([0])  # Collection details: None

    accounts = [
        AccountMeta(metadata_pda, False, True),
        AccountMeta(mint, False, False),
        AccountMeta(wallet.pubkey(), True, False),
        AccountMeta(wallet.pubkey(), True, True),
        AccountMeta(wallet.pubkey(), True, False),
        AccountMeta(SYSTEM_PROGRAM_ID, False, False),
    ]

    return Instruction(METADATA_PROGRAM_ID, data, accounts)


def main():
    if not os.path.exists(WALLET_PATH):
        raise FileNotFoundError("Devnet wallet not found.")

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

    print("Metadata instruction constructed")
    print("---------------------------------")
    print("Program:", instruction.program_id)
    print("Metadata PDA:", metadata_pda)
    print("Mint:", mint)
    print("Authority / payer:", wallet.pubkey())
    print("Number of accounts:", len(instruction.accounts))
    print("Instruction data length:", len(instruction.data))
    print("Instruction data (hex):", bytes(instruction.data).hex())
    print()
    print("No transaction signed or submitted.")


if __name__ == "__main__":
    main()
