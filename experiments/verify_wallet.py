import json
from solders.keypair import Keypair

with open("wallets/devnet-wallet.json") as f:
    secret = bytes(json.load(f))

keypair = Keypair.from_bytes(secret)

print("Wallet successfully loaded.")
print("Derived public address:", keypair.pubkey())
