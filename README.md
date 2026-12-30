# Raivokoin

An experimental fungible token created on **Solana Devnet** as a practical learning project.

The project explores Solana wallet management, SPL token creation, token metadata, associated token accounts, transaction construction, simulation, submission and verification — using Python rather than a modern Solana CLI.

**This token exists on Devnet and has no monetary value.**

## Project status

The experiment has successfully completed:

- Created a dedicated Devnet wallet and SPL token mint.
- Created an associated token account for the creator.
- Minted an initial supply of 1,000,000 RAIVOKOIN.
- Created and verified Metaplex token metadata.
- Hosted the metadata JSON and logo on GitHub.
- Created a token account for a second wallet.
- Transferred 100 RAIVOKOIN to a Phantom wallet.
- Verified the finalized transaction and both token balances.
- Confirmed that Phantom displays the token.

## Token details

| Property | Value |
|---|---|
| Name | Raivokoin |
| Symbol | RAIVOKOIN |
| Network | Solana Devnet |
| Token standard | SPL Token |
| Decimals | 9 |
| Initial minted supply | 1,000,000 |
| Creator balance (verified 30 Dec 2026) | 999,900 |
| Recipient balance (verified 30 Dec 2026) | 100 |
| Mint authority | Retained by creator wallet |
| Freeze authority | None |
| Metadata | Mutable |

### On-chain addresses

**Mint address**

`7Qb2qa7PjrGdY5VAimvEMcEAthxXkH6EibTTAi75AowP`

**Creator wallet**

`AiTHJVYLnd4R2YzMJSc2Mo3FbhnWGdxtXxuWvex5xZ7w`

**Creator associated token account**

`8QeLLCmarqoDuV5oULeRWb89C15Ncdw5yTLS3Cj2wrBS`

**Recipient Phantom wallet**

`2ujqAFqEkBLGos7N4ZqG6Kzab2v2jcfmtLYnmfKtBKgh`

**Recipient associated token account**

`EBQ6swKb6twGPEva1ABdqH7xdxLM9AcAdeqsoDWvpCwo`

## Metadata

Token metadata is registered through the Metaplex Token Metadata program.

- Metadata account (PDA): `CiLUcmyCmVLGakXQ8qZdcuKuPEcWCQ1z4dyBUA2HZr5W`
- Metaplex program: `metaqbxxUerdq28cj1RbAWkYQm3ybzjb6a8bt518x1s`
- Metadata JSON: [metadata.json](https://raw.githubusercontent.com/raivolalala/raivocoin/main/metadata.json)
- Token image: [logo.png](https://raw.githubusercontent.com/raivolalala/raivocoin/main/logo.png)

The metadata account stores a URI pointing to off-chain JSON. The image itself is hosted on GitHub, not stored directly on the Solana blockchain.

## Environment

The project was developed on an older ThinkPad X220.

| Component | Version / configuration |
|---|---|
| OS | Ubuntu 20.04.6 LTS |
| Python | 3.8.10 |
| solana-py | 0.30.2 |
| solders | 0.18.1 |
| Network | Solana Devnet |
| RPC endpoint | `https://api.devnet.solana.com` |

The Python libraries provide the Solana RPC client, keypair handling, transaction construction and signing.

The old locally installed Solana CLI was deliberately left untouched.

## Project structure

```text
Raivokoin/
├── experiments/
│   ├── build_metadata_instruction.py
│   ├── build_metadata_transaction.py
│   ├── check_balance.py
│   ├── check_devnet.py
│   ├── create_metadata.py
│   ├── create_mint.py
│   ├── create_recipient_account.py
│   ├── create_token_account.py
│   ├── create_wallet.py
│   ├── mint_tokens.py
│   ├── simulate_metadata.py
│   ├── submit_metadata.py
│   ├── transfer_tokens.py
│   ├── verify_metadata.py
│   ├── verify_mint.py
│   ├── verify_transfer.py
│   └── verify_wallet.py
├── wallets/             # Local private key files; never commit
├── .venv/               # Python virtual environment
├── .gitignore
├── logo.png
└── metadata.json
```

### Script responsibilities

| Area | Scripts |
|---|---|
| Wallets | `create_wallet.py`, `verify_wallet.py` |
| Connectivity | `check_devnet.py` |
| Mint creation | `create_mint.py`, `verify_mint.py` |
| Token accounts | `create_token_account.py`, `create_recipient_account.py` |
| Balances | `check_balance.py` |
| Minting | `mint_tokens.py` |
| Metadata instruction | `build_metadata_instruction.py` |
| Metadata transaction | `build_metadata_transaction.py`, `create_metadata.py` |
| Metadata simulation and submission | `simulate_metadata.py`, `submit_metadata.py` |
| Metadata verification | `verify_metadata.py` |
| Token transfer | `transfer_tokens.py`, `verify_transfer.py` |

The scripts are experimental tools developed incrementally. Some perform read-only checks, while others construct, sign or submit blockchain transactions.

## Python environment setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the tested library versions:

```bash
pip install -r requirements.txt
```

Check the installed versions:

```bash
pip show solana solders
```

## Security

Private keys are stored locally in the `wallets/` directory.

The repository deliberately excludes:

- `wallets/`
- JSON files other than `metadata.json`
- Python virtual environments
- Python cache files
- Environment files and secrets

The wallet files must never be committed, uploaded publicly or shared.

The scripts currently contain hardcoded Devnet addresses and configuration. Review each script before executing it. In particular, wallet creation, minting, account creation and transfer scripts can have lasting effects on-chain.

Never use these experimental scripts with Mainnet funds without a separate security review.

## Transaction history

The following transactions were finalized on Devnet.

| Operation | Transaction signature |
|---|---|
| Mint 1,000,000 tokens | `3fd8pUrHsrm4TqiD3VhUPRWtrGHpfzB5KfDaG293Mypbv92rM7jCTPg9HASTgJKNnjFAvUk6t4irBpng9pQNUoyq` |
| Create recipient token account | `3nGZ1pCENtwxxDBkNYbNrTkAW55Zu7tczBfPEAZQShQ8685YAPVniziTfJ3Jg2RaSN9fMSYs7Zg2oMkvUawLnUM1` |
| Transfer 100 tokens | `5REvaZeZY42kssehot7NyyEzKmTnFEYPKTnPLpPFVKSBcJQJpBof2aiAwLdMXXj8m5ZGCFv9YAhzCXfnkjB2PEBm` |
| Create Metaplex metadata | `3svu7A99MuHCWkDt6nVPGAbMj3dcBiw4VqdQMcod8RdFNBuEL3Qg9tXkfdw5kDB7r9ZJLNQVh6m26bE7soGscDDk` |

Transactions can be inspected using the [Solana Explorer](https://explorer.solana.com/?cluster=devnet).

## Learning objectives

This project is intended as a practical investigation into:

- Solana accounts, public keys and keypairs.
- SPL token mints and token accounts.
- Associated token accounts.
- Transaction instructions, messages and signatures.
- RPC communication using Python.
- Metaplex token metadata and program-derived addresses.
- Transaction simulation and confirmation.
- The distinction between on-chain data and off-chain metadata.
- Git-based version control and secret management.

The project is educational. It is not intended to create a tradeable cryptocurrency or financial product.
