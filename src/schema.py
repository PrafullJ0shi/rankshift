"""Normalize a metagraph into a stable snapshot dict."""

from __future__ import annotations

from typing import Any

SCORE_KEYS = ("rank", "trust", "consensus", "incentive", "dividends", "pruning_score")
STAKE_KEYS = ("emission", "alpha_stake", "tao_stake", "total_stake")


def _num(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"expected a number, got {value!r}") from exc


def _bool(value: Any) -> bool:
    return bool(value)


def normalize_neuron(raw: dict[str, Any]) -> dict[str, Any]:
    if "uid" not in raw:
        raise ValueError("neuron is missing uid")
    uid = int(raw["uid"])
    hotkey = raw.get("hotkey") or ""
    if not isinstance(hotkey, str) or not hotkey:
        raise ValueError(f"neuron {uid} is missing hotkey")
    row = {
        "uid": uid,
        "hotkey": hotkey,
        "coldkey": raw.get("coldkey") or "",
        "active": _bool(raw.get("active", True)),
        "validator_permit": _bool(raw.get("validator_permit", False)),
    }
    for key in SCORE_KEYS + STAKE_KEYS:
        row[key] = _num(raw.get(key, 0))
    for key in ("emission_rao", "alpha_stake_rao", "tao_stake_rao", "total_stake_rao"):
        if key in raw and raw[key] is not None:
            row[key] = int(raw[key])
    if raw.get("emission_unit"):
        row["emission_unit"] = str(raw["emission_unit"])
    return row


def normalize_snapshot(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("snapshot must be an object")
    network = raw.get("network") or "test"
    if network not in {"test", "finney", "devnet", "local"} and not str(network).startswith(("ws://", "wss://")):
        raise ValueError("unsupported network")
    neurons = [normalize_neuron(n) for n in raw.get("neurons") or []]
    neurons.sort(key=lambda n: n["uid"])
    uids = [n["uid"] for n in neurons]
    if len(uids) != len(set(uids)):
        raise ValueError("duplicate uid in snapshot")
    return {
        "network": network,
        "endpoint": raw.get("endpoint") or "",
        "netuid": int(raw["netuid"]),
        "block": int(raw.get("block") or 0),
        "fetched_at": raw.get("fetched_at") or "",
        "subnet": raw.get("subnet") or {},
        "neurons": neurons,
    }
