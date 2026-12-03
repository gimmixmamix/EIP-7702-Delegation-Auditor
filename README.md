
# EIP-7702 Delegation Auditor

A read-only Python tool for inspecting EIP-7702 wallet delegations across multiple EVM networks.

## Features

- Detect EIP-7702 delegation designators.
- Extract delegated implementation addresses.
- Inspect multiple public wallet addresses.
- Check multiple EVM networks.
- Use configurable RPC endpoints.
- Generate JSON or terminal reports.
- No private keys or seed phrases required.
- No transaction signing or broadcasting.

## Supported Networks

| Network | Chain ID |
|---|---:|
| Ethereum | 1 |
| BNB Smart Chain | 56 |
| Optimism | 10 |
| Base | 8453 |
| Linea | 59144 |
| Scroll | 534352 |
| Ink | 57073 |

Arbitrum is intentionally excluded.

## Requirements

- Python 3.10+
- Trusted RPC endpoints
- Git (for repository development)

## Installation

### Windows

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure your RPC URLs inside `.env`.

## Usage

Check one public wallet address:

```powershell
python .\src\audit.py 0xYourPublicWalletAddress
```

Check multiple addresses:

```powershell
python .\src\audit.py 0xPublicAddressOne 0xPublicAddressTwo
```

Generate JSON output:

```powershell
python .\src\audit.py 0xYourPublicWalletAddress --json
```

## Delegation Detection

The scanner checks the account code using:

`eth_getCode`

It recognizes the EIP-7702 delegation designator:

`0xef0100`

The 20 bytes following this prefix identify the delegated implementation address.

## Security

This tool:

- Never requests private keys.
- Never requests seed phrases.
- Never signs transactions.
- Never submits transactions.
- Does not modify wallet permissions.
- Does not perform revocations.

Do not publish real RPC API tokens or `.env` files.

## Tests

Run:

```powershell
python -m unittest discover -s tests -v
```

## Disclaimer

This is a read-only research and auditing tool. A detected delegation does not automatically mean that it is malicious. Independently verify all results before taking action.

