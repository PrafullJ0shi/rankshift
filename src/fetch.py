"""Live testnet fetch via the official Bittensor Python SDK. No wallet, no stake."""

from __future__ import annotations

from datetime import datetime, timezone

DEFAULT_NETWORK = "test"
DEFAULT_ENDPOINT = {
    "test": "wss://test.finney.opentensor.ai:443",
    "finney": "wss://entrypoint-finney.opentensor.ai:443",
    "devnet": "wss://dev.chain.opentensor.ai:443",
}


def _amount(value) -> float:
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    amount = getattr(value, "amount", None)
    if amount is not None:
        return float(amount)
    raise TypeError(f"cannot read a numeric amount from {type(value).__name__}")


def _rao(value) -> int:
    if value is None:
        return 0
    if isinstance(value, int):
        return value
    rao = getattr(value, "rao", None)
    if rao is not None:
        return int(rao)
    return 0


def _unit(value) -> str:
    if value is None:
        return ""
    unit = getattr(value, "unit", None) or getattr(value, "symbol", None)
    return "" if unit is None else str(unit)


def _neuron_from_sdk(n) -> dict:
    emission = getattr(n, "emission", None)
    alpha_stake = getattr(n, "alpha_stake", None)
    tao_stake = getattr(n, "tao_stake", None)
    total_stake = getattr(n, "total_stake", None)
    return {
        "uid": int(n.uid),
        "hotkey": str(getattr(n, "hotkey", "") or ""),
        "coldkey": str(getattr(n, "coldkey", "") or ""),
        "active": bool(getattr(n, "active", False)),
        "validator_permit": bool(getattr(n, "validator_permit", False)),
        "rank": float(getattr(n, "rank", 0) or 0),
        "trust": float(getattr(n, "trust", 0) or 0),
        "consensus": float(getattr(n, "consensus", 0) or 0),
        "incentive": float(getattr(n, "incentive", 0) or 0),
        "dividends": float(getattr(n, "dividends", 0) or 0),
        "pruning_score": float(getattr(n, "pruning_score", 0) or 0),
        "emission": _amount(emission),
        "emission_rao": _rao(emission),
        "emission_unit": _unit(emission),
        "alpha_stake": _amount(alpha_stake),
        "alpha_stake_rao": _rao(alpha_stake),
        "tao_stake": _amount(tao_stake),
        "tao_stake_rao": _rao(tao_stake),
        "total_stake": _amount(total_stake),
        "total_stake_rao": _rao(total_stake),
    }


def fetch_snapshot(network: str = DEFAULT_NETWORK, netuid: int = 1) -> dict:
    """Read a metagraph. Defaults to the public testnet. Does not sign anything."""
    if network == "finney":
        raise RuntimeError(
            "Mainnet reads are disabled by default in this project. "
            "Use --network test (the public testnet)."
        )
    try:
        import bittensor as bt
    except ImportError as exc:
        raise RuntimeError(
            "The official bittensor package is not installed. "
            "Run: python -m pip install -r requirements.txt"
        ) from exc

    endpoint = DEFAULT_ENDPOINT.get(network, network)
    sub = bt.Subtensor(network)
    try:
        mg = sub.subnets.metagraph(netuid=netuid)
        block = int(getattr(mg, "block", 0) or getattr(sub, "block", 0) or 0)
        neurons = [_neuron_from_sdk(n) for n in mg]
        subnet = {
            "name": str(getattr(mg, "name", "") or ""),
            "symbol": str(getattr(mg, "symbol", "") or ""),
            "tempo": getattr(mg, "tempo", None),
            "owner_hotkey": str(getattr(mg, "owner_hotkey", "") or ""),
            "num_uids": int(getattr(mg, "num_uids", len(neurons)) or len(neurons)),
        }
    finally:
        close = getattr(sub, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
    return {
        "network": network if network in DEFAULT_ENDPOINT else "custom",
        "endpoint": endpoint if network in DEFAULT_ENDPOINT else network,
        "netuid": int(netuid),
        "block": block,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "subnet": subnet,
        "neurons": neurons,
        "sdk": getattr(__import__("bittensor"), "__version__", "unknown"),
    }
