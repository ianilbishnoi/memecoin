import argparse
from rich.console import Console
from rich.table import Table
from .config import load_risk
#from .scanner import demo_scan
from .paper import run_demo
from .wallet import create_wallet

console = Console()

def main():
    parser = argparse.ArgumentParser(prog="memeagent")
    parser.add_argument("command", nargs="?", choices=["scan", "paper", "wallet-new", "survival-demo"], default=None)
    args = parser.parse_args()
    risk = load_risk()

    if args.command == "survival-demo":
        from .survival_demo import main as survival_main
        survival_main()
        return

    if args.command == "wallet-new":
        path, pubkey = create_wallet()
        console.print(f"[green]New wallet created.[/green] Public address: {pubkey}")
        console.print(f"Private key file saved locally at: {path}")
        console.print("[bold red]Never share or upload that file. It is not encrypted.[/bold red]")
        return

    if args.command == "scan":
        from .scanner import scan_solana, ScannerError
        from .survival import evaluate_survival
        bankroll = risk.get("initial_bankroll_usd", 8.0)
        survival = evaluate_survival(bankroll, risk)
        console.print(f"Capital state: [bold]{survival.state.value}[/bold] — {survival.message}")
        try:
            items = scan_solana(limit=25)
        except ScannerError as exc:
            console.print(f"[red]Scanner error:[/red] {exc}")
            return
        table = Table(title="MEMEAGENT — Live Solana token research (read-only)")
        table.add_column("Token")
        table.add_column("Price USD", justify="right")
        table.add_column("Liquidity", justify="right")
        table.add_column("24h Volume", justify="right")
        table.add_column("Score", justify="right")
        table.add_column("Risk flags")
        for item in items:
            table.add_row(
                f"{item['symbol']} ({item['name'][:16]})",
                f"${item['price_usd']:.8f}",
                f"${item['liquidity_usd']:,.0f}",
                f"${item['volume_24h_usd']:,.0f}",
                str(item["research_score"]),
                ", ".join(item["risk_flags"]) or "Needs manual review"
            )
        console.print(table)
        console.print("[yellow]Research scores are heuristics, not buy signals. "
                      "No trades, wallet access, or token launches occur.[/yellow]")
        return

    if args.command == "paper":
        run_demo(risk)
        return

    console.print("[bold cyan]MEMEAGENT AI[/bold cyan] — Solana memecoin agent")
    console.print(f"Mode: [green]PAPER[/green] | Live trading: {risk['live_trading_enabled']}")
    console.print(f"Token launch: {risk['token_launch_enabled']}")
    console.print("Run `python -m memeagent scan` or `python -m memeagent paper`.")

if __name__ == "__main__":
    main()
