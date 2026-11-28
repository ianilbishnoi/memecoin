def run_demo(policy: dict):
    balance = 0.30
    exposure = 0.0
    daily_loss = 0.0
    amount = 0.02
    print("PAPER TRADING DEMO — no real funds or transactions")
    print(f"Starting simulated balance: {balance:.4f} SOL")
    print(f"Proposed buy: {amount:.4f} SOL")
    if amount <= policy["max_trade_sol"] and amount <= balance - policy["min_sol_reserve"]:
        exposure += amount
        balance -= amount
        print("Simulated buy recorded.")
    else:
        print("Simulated buy rejected by local limits.")
    print(f"Simulated balance: {balance:.4f} SOL")
    print(f"Simulated exposure: {exposure:.4f} SOL")
    print("No market price, fees, slippage, or real execution is modeled.")
