from dataclasses import dataclass

@dataclass
class RiskDecision:
    allowed: bool
    reason: str

def check_buy(amount_sol: float, current_exposure_sol: float,
              daily_loss_sol: float, wallet_balance_sol: float,
              policy: dict) -> RiskDecision:
    """Local policy gate. All values are SOL; this is not a live signer."""
    if amount_sol <= 0:
        return RiskDecision(False, "Trade amount must be positive.")
    if amount_sol > policy["max_trade_sol"]:
        return RiskDecision(False, "Trade exceeds per-trade limit.")
    if current_exposure_sol + amount_sol > policy["max_allocation_sol"]:
        return RiskDecision(False, "Trade would exceed total allocation.")
    if daily_loss_sol >= policy["max_daily_loss_sol"]:
        return RiskDecision(False, "Daily loss limit reached.")
    if wallet_balance_sol - amount_sol < policy["min_sol_reserve"]:
        return RiskDecision(False, "Trade would breach minimum SOL reserve.")
    if not policy.get("live_trading_enabled", False):
        return RiskDecision(False, "Live trading is disabled; paper mode only.")
    return RiskDecision(True, "Policy checks passed.")
