from dataclasses import dataclass
from enum import Enum

class AgentState(str, Enum):
    ACTIVE = "ACTIVE"
    LOW_FUNDS = "LOW_FUNDS"
    DEAD = "DEAD"

@dataclass
class SurvivalStatus:
    state: AgentState
    may_open_trade: bool
    may_close_position: bool
    message: str

def evaluate_survival(balance_usd: float, policy: dict) -> SurvivalStatus:
    """
    Evaluate the agent's capital survival state.

    At exactly zero (or below), enter terminal DEAD state:
    no new trades, no token launches, and no automated restart.
    At/below the operating reserve, stop opening trades but permit
    risk-reducing exits while funds and network fees remain available.
    """
    if balance_usd <= policy.get("zero_balance_usd", 0.0):
        return SurvivalStatus(
            AgentState.DEAD, False, False,
            "Balance is zero. Agent is permanently halted pending manual review."
        )

    reserve = policy.get("survival_reserve_usd", 1.0)
    if balance_usd <= reserve:
        return SurvivalStatus(
            AgentState.LOW_FUNDS, False, True,
            "Operating reserve reached. No new buys or launches; exits only."
        )

    return SurvivalStatus(
        AgentState.ACTIVE, True, True,
        "Capital is above the survival reserve."
    )
