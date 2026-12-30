import json
import urllib.request

RPC_URL = "https://api.devnet.solana.com"
WALLET = "AiTHJVYLnd4R2YzMJSc2Mo3FbhnWGdxtXxuWvex5xZ7w"

payload = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "getBalance",
    "params": [WALLET]
}

request = urllib.request.Request(
    RPC_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read().decode("utf-8"))

lamports = result["result"]["value"]
sol = lamports / 1_000_000_000

print("Wallet:", WALLET)
print("Balance:", sol, "SOL")
