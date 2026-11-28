from .config import load_risk
from .survival import evaluate_survival

def main():
    policy = load_risk()
    for balance in (8.0, 0.75, 0.0):
        status = evaluate_survival(balance, policy)
        print(f"${balance:.2f}: {status.state.value} | "
              f"open_trade={status.may_open_trade} | "
              f"close_position={status.may_close_position}")
        print(status.message)

if __name__ == "__main__":
    main()
