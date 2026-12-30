import json
import os
from solders.keypair import Keypair

wallet_path = "wallets/devnet-wallet.json"

if os.path.exists(wallet_path):
    raise FileExistsError("Wallet already exists. Refusing to overwrite it.")

keypair = Keypair()

# Save the 64-byte Solana keypair in CLI-compatible JSON format.
fd = os.open(wallet_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)

with os.fdopen(fd, "w") as wallet_file:
    json.dump(list(bytes(keypair)), wallet_file)

print("Devnet wallet created.")
print("Public address:", keypair.pubkey())
print("Private key saved locally; not displayed.")
