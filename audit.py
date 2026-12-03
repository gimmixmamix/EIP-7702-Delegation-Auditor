
#!/usr/bin/env python3

import argparse
import json
import os
import re
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

DESIGNATOR_PREFIX = "ef0100"

ADDRESS_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")

ROOT = Path(__file__).resolve().parent
CHAINS_FILE = ROOT / "chains.json"


def classify_code(code):
    """Identify EIP-7702 delegation designators."""

    if not isinstance(code, str) or not code.startswith("0x"):
        return "INVALID_RESPONSE", None

    body = code[2:].lower()

    if body == "" or body == "0":
        return "NO_CODE", None

    if (
        len(body) == 46
        and body.startswith(DESIGNATOR_PREFIX)
    ):
        target = "0x" + body[6:]
        return "DELEGATED", target

    return "ORDINARY_CODE", None


def rpc_get_code(rpc_url, address):
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "eth_getCode",
        "params": [address, "latest"]
    }

    response = requests.post(
        rpc_url,
        json=payload,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if "error" in data:
        raise RuntimeError(str(data["error"]))

    result = data.get("result")

    if not isinstance(result, str):
        raise RuntimeError("Invalid RPC response")

    return result


def load_chains():

    with open(
        CHAINS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def audit_address(address, chains):

    results = []

    for chain in chains:

        rpc_url = os.getenv(
            chain["rpc_env"],
            ""
        ).strip()

        result = {
            "network": chain["name"],
            "chain_id": chain["chain_id"],
            "wallet": address
        }

        if not rpc_url:

            result["status"] = "SKIPPED"
            result["detail"] = (
                chain["rpc_env"] +
                " is not configured"
            )

            results.append(result)
            continue

        try:

            code = rpc_get_code(
                rpc_url,
                address
            )

            status, target = classify_code(code)

            result["status"] = status
            result["delegation_target"] = target

            result["detail"] = (
                "Read-only eth_getCode result"
            )

        except (
            requests.RequestException,
            ValueError,
            RuntimeError
        ) as error:

            result["status"] = "RPC_ERROR"
            result["detail"] = str(error)

        results.append(result)

    return results


def main():

    parser = argparse.ArgumentParser(
        description="EIP-7702 Read-only Delegation Auditor"
    )

    parser.add_argument(
        "addresses",
        nargs="+",
        help="Public wallet address(es) only"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output JSON"
    )

    args = parser.parse_args()

    invalid = [
        address
        for address in args.addresses
        if not ADDRESS_RE.fullmatch(address)
    ]

    if invalid:
        parser.error(
            "Invalid public address: " +
            ", ".join(invalid)
        )

    load_dotenv()

    try:
        chains = load_chains()

    except Exception as error:

        print(
            "Configuration error:",
            error,
            file=sys.stderr
        )

        return 2

    results = []

    for address in args.addresses:

        results.extend(
            audit_address(address, chains)
        )

    if args.json:

        print(
            json.dumps(
                results,
                indent=2
            )
        )

    else:

        for item in results:

            print()
            print(
                f"[{item['network']} | "
                f"Chain {item['chain_id']}]"
            )

            print(
                "Wallet:",
                item["wallet"]
            )

            print(
                "Status:",
                item["status"]
            )

            if item.get("delegation_target"):

                print(
                    "Delegation target:",
                    item["delegation_target"]
                )

            print(
                "Details:",
                item.get("detail", "")
            )

        print()
        print("Read-only audit completed.")
        print("No transactions were signed or sent.")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
