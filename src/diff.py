"""Compare two normalized snapshots. Observations only — not an accusation."""

from __future__ import annotations

from collections import defaultdict

from schema import SCORE_KEYS, normalize_snapshot

PLACE = 8  # score rounding for "identical" groups


def _index(snapshot: dict) -> dict[int, dict]:
    return {n["uid"]: n for n in snapshot["neurons"]}


def identical_groups(neurons: list[dict], keys: tuple[str, ...] = ("incentive", "rank", "trust")) -> list[dict]:
    buckets: dict[tuple, list[int]] = defaultdict(list)
    for n in neurons:
        sig = tuple(round(float(n[k]), PLACE) for k in keys)
        if all(v == 0.0 for v in sig):
            continue  # a pile of zeros is not an interesting observation
        buckets[sig].append(n["uid"])
    groups = []
    for sig, uids in buckets.items():
        if len(uids) >= 2:
            groups.append({
                "keys": list(keys),
                "values": {k: sig[i] for i, k in enumerate(keys)},
                "uids": sorted(uids),
                "count": len(uids),
            })
    groups.sort(key=lambda g: (-g["count"], g["uids"]))
    return groups


def diff_snapshots(before_raw: dict, after_raw: dict, top: int = 8) -> dict:
    before = normalize_snapshot(before_raw)
    after = normalize_snapshot(after_raw)
    if before["netuid"] != after["netuid"]:
        raise ValueError("snapshots are from different netuids")
    if before["network"] != after["network"]:
        raise ValueError("snapshots are from different networks")
    a = _index(before)
    b = _index(after)
    entered = sorted(set(b) - set(a))
    exited = sorted(set(a) - set(b))
    stayed = sorted(set(a) & set(b))

    permit_gained = [uid for uid in stayed if (not a[uid]["validator_permit"]) and b[uid]["validator_permit"]]
    permit_lost = [uid for uid in stayed if a[uid]["validator_permit"] and (not b[uid]["validator_permit"])]

    movers = []
    for uid in stayed:
        rec = {
            "uid": uid,
            "hotkey": b[uid]["hotkey"],
            "incentive_delta": b[uid]["incentive"] - a[uid]["incentive"],
            "rank_delta": b[uid]["rank"] - a[uid]["rank"],
            "trust_delta": b[uid]["trust"] - a[uid]["trust"],
            "consensus_delta": b[uid]["consensus"] - a[uid]["consensus"],
            "incentive_after": b[uid]["incentive"],
            "rank_after": b[uid]["rank"],
            "emission_delta": b[uid]["emission"] - a[uid]["emission"],
            "emission_after": b[uid]["emission"],
            "emission_rao_delta": int(b[uid].get("emission_rao") or 0) - int(a[uid].get("emission_rao") or 0),
        }
        movers.append(rec)
    by_incentive = sorted(movers, key=lambda r: abs(r["incentive_delta"]), reverse=True)[:top]
    by_rank = sorted(movers, key=lambda r: abs(r["rank_delta"]), reverse=True)[:top]
    by_emission = sorted(movers, key=lambda r: abs(r["emission_rao_delta"] or r["emission_delta"]), reverse=True)[:top]

    return {
        "network": after["network"],
        "netuid": after["netuid"],
        "before_block": before["block"],
        "after_block": after["block"],
        "before_fetched_at": before["fetched_at"],
        "after_fetched_at": after["fetched_at"],
        "counts": {
            "before": len(a),
            "after": len(b),
            "entered": len(entered),
            "exited": len(exited),
            "validators_after": sum(1 for n in after["neurons"] if n["validator_permit"]),
        },
        "entered_uids": entered,
        "exited_uids": exited,
        "permit_gained": permit_gained,
        "permit_lost": permit_lost,
        "top_incentive_movers": by_incentive,
        "top_rank_movers": by_rank,
        "top_emission_movers": by_emission,
        "identical_score_groups": identical_groups(after["neurons"]),
        "note": (
            "Identical public scores are an observation from the published metagraph. "
            "They are not proof of weight-copying, collusion, or any other offence."
        ),
    }


def brief_markdown(diff: dict) -> str:
    c = diff["counts"]
    lines = [
        f"# rankshift brief — netuid {diff['netuid']} ({diff['network']})",
        "",
        f"Blocks {diff['before_block']} → {diff['after_block']}.",
        f"Neurons {c['before']} → {c['after']} "
        f"({c['entered']} entered, {c['exited']} exited). "
        f"Validators after: {c['validators_after']}.",
        "",
        "## Permit changes",
        f"- gained: {diff['permit_gained'] or 'none'}",
        f"- lost: {diff['permit_lost'] or 'none'}",
        "",
        "## Largest incentive moves",
    ]
    if not diff["top_incentive_movers"]:
        lines.append("- none")
    for row in diff["top_incentive_movers"]:
        lines.append(
            f"- uid {row['uid']}: incentive {row['incentive_delta']:+.6f} "
            f"(now {row['incentive_after']:.6f})"
        )
    lines += ["", "## Largest rank moves"]
    if not diff["top_rank_movers"]:
        lines.append("- none")
    for row in diff["top_rank_movers"]:
        lines.append(
            f"- uid {row['uid']}: rank {row['rank_delta']:+.6f} "
            f"(now {row['rank_after']:.6f})"
        )
    lines += ["", "## Largest emission moves"]
    if not diff.get("top_emission_movers"):
        lines.append("- none")
    for row in diff.get("top_emission_movers") or []:
        lines.append(
            f"- uid {row['uid']}: emission {row['emission_delta']:+.6f} "
            f"(now {row['emission_after']:.6f})"
        )
    lines += ["", "## Identical public-score groups", "", diff["note"], ""]
    if not diff["identical_score_groups"]:
        lines.append("- none at 8 decimal places, ignoring all-zero rows")
    for g in diff["identical_score_groups"]:
        lines.append(
            f"- {g['count']} uids {g['uids']} share {g['values']}"
        )
    lines.append("")
    return "\n".join(lines)
