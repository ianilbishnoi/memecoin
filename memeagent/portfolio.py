
import httpx
from solders.pubkey import Pubkey

RPC_URL = "https://api.mainnet-beta.solana.com"


def get_sol_balance(wallet_address):
    try:
        pubkey = Pubkey.from_string(wallet_address)

        response = httpx.post(
            RPC_URL,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "getBalance",
                "params": [str(pubkey)]
            },
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        if "error" in data:
            raise ValueError(data["error"])

        lamports = data["result"]["value"]
        sol_balance = lamports / 1_000_000_000

        return sol_balance

    except Exception as error:
        print(f"Wallet balance error: {error}")
        return None


def get_sol_price():
    try:
        response = httpx.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={
                "ids": "solana",
                "vs_currencies": "usd"
            },
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        return data["solana"]["usd"]

    except Exception as error:
        print(f"SOL price error: {error}")
        return None


def show_portfolio(wallet_address):
    balance = get_sol_balance(wallet_address)

    if balance is None:
        return

    price = get_sol_price()

    print("\nMEMEAGENT AI — WALLET PORTFOLIO")
    print("--------------------------------")
    print(f"SOL balance: {balance:.6f} SOL")

    if price is not None:
        usd_value = balance * price
        print(f"SOL price:   ${price:.2f}")
        print(f"Total value: ${usd_value:.2f}")
    else:
        print("USD value: unavailable")
