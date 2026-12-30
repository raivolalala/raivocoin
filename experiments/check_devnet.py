import urllib.request
import json

RPC_URL = "https://api.devnet.solana.com"

payload = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "getSlot"
}

request = urllib.request.Request(
    RPC_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read().decode("utf-8"))

print("Devnet response:", result)
