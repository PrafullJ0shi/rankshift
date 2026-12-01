#!/usr/bin/env python3
"""rankshift — compare two Bittensor metagraph snapshots."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# allow running from the repo root
sys.path.insert(0, str(Path(__file__).resolve().parent))

from diff import brief_markdown, diff_snapshots  # noqa: E402
from schema import normalize_snapshot  # noqa: E402


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path: str | None, data: dict | str) -> None:
    text = data if isinstance(data, str) else json.dumps(data, indent=2) + "\n"
    if not text.endswith("\n"):
        text += "\n"
    if path:
        Path(path).write_text(text, encoding="utf-8")
        if isinstance(data, dict) and "neurons" in data:
            sys.stdout.write(
                f"wrote {path}  network={data.get('network')} netuid={data.get('netuid')} "
                f"block={data.get('block')} neurons={len(data.get('neurons') or [])}\n"
            )
        else:
            sys.stdout.write(f"wrote {path}\n")
        return
    sys.stdout.write(text)


def cmd_fetch(args: argparse.Namespace) -> int:
    from fetch import fetch_snapshot

    raw = fetch_snapshot(network=args.network, netuid=args.netuid)
    snap = normalize_snapshot(raw)
    # keep fetch metadata
    snap["endpoint"] = raw.get("endpoint", "")
    snap["fetched_at"] = raw.get("fetched_at", "")
    snap["subnet"] = raw.get("subnet", {})
    snap["sdk"] = raw.get("sdk")
    dump(args.out, snap)
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    d = diff_snapshots(load(args.before), load(args.after), top=args.top)
    dump(args.out, d)
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    d = diff_snapshots(load(args.before), load(args.after), top=args.top)
    dump(args.out, brief_markdown(d))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Compare Bittensor metagraph snapshots (read-only).")
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("fetch", help="Fetch a testnet metagraph (no wallet, no stake)")
    f.add_argument("--network", default="test", help="Default: test (public testnet). Mainnet is refused.")
    f.add_argument("--netuid", type=int, default=1)
    f.add_argument("--out")
    f.set_defaults(func=cmd_fetch)

    d = sub.add_parser("diff", help="Write a JSON diff of two snapshots")
    d.add_argument("before")
    d.add_argument("after")
    d.add_argument("--top", type=int, default=8)
    d.add_argument("--out")
    d.set_defaults(func=cmd_diff)

    b = sub.add_parser("brief", help="Write a markdown brief of two snapshots")
    b.add_argument("before")
    b.add_argument("after")
    b.add_argument("--top", type=int, default=8)
    b.add_argument("--out")
    b.set_defaults(func=cmd_brief)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        sys.stderr.write(str(exc) + "\n")
        raise SystemExit(2)
