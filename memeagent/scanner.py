"""Read-only Solana token discovery using the public DexScreener API."""
from __future__ import annotations

import time
from typing import Any
import httpx

BASE = "https://api.dexscreener.com"

class ScannerError(RuntimeError):
    pass

def _get(client: httpx.Client, path: str, params: dict | None = None) -> Any:
    response = client.get(f"{BASE}{path}", params=params)
    response.raise_for_status()
    return response.json()

def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value) if value is not None else default
    except (TypeError, ValueError):
        return default

def _first(mapping: dict, *keys: str, default=None):
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return default

def _risk_flags(pair: dict, min_liquidity_usd: float) -> list[str]:
    flags = []
    liquidity = _as_float((pair.get("liquidity") or {}).get("usd"))
    volume = _as_float((pair.get("volume") or {}).get("h24"))
    txns = pair.get("txns") or {}
    h1 = txns.get("h1") or {}
    buys = _as_float(h1.get("buys"))
    sells = _as_float(h1.get("sells"))
    if liquidity < min_liquidity_usd:
        flags.append("low liquidity")
    if volume <= 0:
        flags.append("no reported 24h volume")
    if buys + sells < 10:
        flags.append("very low recent activity")
    if sells == 0 and buys > 0:
        flags.append("no recent sells reported; verify sellability")
    if not pair.get("priceUsd"):
        flags.append("missing USD price")
    if not pair.get("pairCreatedAt"):
        flags.append("unknown pool age")
    return flags

def _score(pair: dict, flags: list[str]) -> int:
    """Transparent heuristic score, not a prediction or safety guarantee."""
    score = 50
    liquidity = _as_float((pair.get("liquidity") or {}).get("usd"))
    volume = _as_float((pair.get("volume") or {}).get("h24"))
    txns = pair.get("txns") or {}
    h1 = txns.get("h1") or {}
    h24 = txns.get("h24") or {}
    buys = _as_float(h1.get("buys"))
    sells = _as_float(h1.get("sells"))
    score += 15 if liquidity >= 25000 else (5 if liquidity >= 5000 else -20)
    score += 10 if volume >= 10000 else (0 if volume > 0 else -10)
    score += 10 if _as_float(h24.get("buys")) + _as_float(h24.get("sells")) >= 100 else -5
    if buys + sells and sells / (buys + sells) < 0.05:
        score -= 10
    score -= min(40, 12 * len(flags))
    return max(0, min(100, score))

def scan_solana(limit: int = 25, min_liquidity_usd: float = 5000) -> list[dict]:
    """
    Discover recent Solana token profiles and boosted tokens, then enrich
    with live pair data. Boosts are discovery hints only, never a quality signal.
    Read-only: no wallet, signer, swap, or launch code is called.
    """
    timeout = httpx.Timeout(12.0, connect=6.0)
    headers = {"User-Agent": "MEMEAGENT-AI/0.3 (read-only market scanner)"}
    with httpx.Client(timeout=timeout, headers=headers) as client:
        try:
            profiles = _get(client, "/token-profiles/latest/v1")
            boosts = _get(client, "/token-boosts/latest/v1")
        except (httpx.HTTPError, ValueError) as exc:
            raise ScannerError(f"DexScreener discovery request failed: {exc}") from exc

        addresses = []
        seen = set()
        for item in (profiles if isinstance(profiles, list) else []) + (boosts if isinstance(boosts, list) else []):
            if item.get("chainId") != "solana":
                continue
            address = item.get("tokenAddress")
            if address and address not in seen:
                seen.add(address)
                addresses.append(address)
            if len(addresses) >= min(max(limit, 1), 30):
                break

        if not addresses:
            return []

        try:
            pairs = _get(client, f"/tokens/v1/solana/{','.join(addresses)}")
        except (httpx.HTTPError, ValueError) as exc:
            raise ScannerError(f"DexScreener pair enrichment failed: {exc}") from exc

    best_by_token = {}
    for pair in pairs if isinstance(pairs, list) else []:
        if pair.get("chainId") != "solana":
            continue
        token = pair.get("baseToken") or {}
        address = token.get("address")
        if not address:
            continue
        current = best_by_token.get(address)
        liquidity = _as_float((pair.get("liquidity") or {}).get("usd"))
        if current is None or liquidity > _as_float((current.get("liquidity") or {}).get("usd")):
            best_by_token[address] = pair

    results = []
    for address, pair in best_by_token.items():
        flags = _risk_flags(pair, min_liquidity_usd)
        created_ms = _as_float(pair.get("pairCreatedAt"))
        age_hours = max(0.0, (time.time() * 1000 - created_ms) / 3_600_000) if created_ms else None
        results.append({
            "symbol": (pair.get("baseToken") or {}).get("symbol", "UNKNOWN"),
            "name": (pair.get("baseToken") or {}).get("name", "Unknown"),
            "address": address,
            "pair_address": pair.get("pairAddress"),
            "price_usd": _as_float(pair.get("priceUsd")),
            "liquidity_usd": _as_float((pair.get("liquidity") or {}).get("usd")),
            "volume_24h_usd": _as_float((pair.get("volume") or {}).get("h24")),
            "market_cap_usd": _as_float(_first(pair, "marketCap", "fdv", default=0)),
            "age_hours": round(age_hours, 1) if age_hours is not None else None,
            "buys_1h": int(_as_float(((pair.get("txns") or {}).get("h1") or {}).get("buys"))),
            "sells_1h": int(_as_float(((pair.get("txns") or {}).get("h1") or {}).get("sells"))),
            "dex": pair.get("dexId", "unknown"),
            "url": pair.get("url"),
            "risk_flags": flags,
            "research_score": _score(pair, flags),
            "assessment": "HIGHER RISK" if flags else "REVIEW",
        })
    results.sort(key=lambda item: (item["research_score"], item["liquidity_usd"]), reverse=True)
    return results[:limit]
