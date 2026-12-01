<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="rankshift: compare Bittensor metagraph snapshots" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-24325A"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-24325A">
  <img alt="bittensor SDK 11.3.7" src="https://img.shields.io/badge/bittensor%20SDK-11.3.7-24325A">
  <img alt="Tests: 3 passed" src="https://img.shields.io/badge/tests-3%20passed-24325A">
  <a href="docs/data/live-summary.json"><img alt="Live testnet: 256 neurons" src="https://img.shields.io/badge/live%20testnet-256%20neurons-24325A"></a>
</p>

# rankshift: a Bittensor subnet metagraph monitor that shows what changed between snapshots

**rankshift** is a read-only monitoring tool for [Bittensor](https://bittensor.com) subnets.
It fetches two metagraph snapshots of a subnet and reports what changed: which miners and
validators (uids) entered or left, whose incentive, rank or emission moved most, which
validator permits flipped, and which uids share identical public scores. Python CLI using the
official Bittensor SDK, plus a web page. It needs no wallet and never spends TAO.

**Live demo:** [prafullj0shi.github.io/rankshift](https://prafullj0shi.github.io/rankshift/) ·
**Pitch:** [docs/PITCH.md](docs/PITCH.md)

![The rankshift page: a diff between two subnet snapshots](docs/assets/demo.png)

## What it does

- `fetch` reads a subnet's metagraph from the public testnet and saves a normalized snapshot
  (uid, incentive, rank, trust, consensus, emission, stake, validator permit).
- `diff` writes a JSON diff of two snapshots.
- `brief` writes a Markdown brief: entered and exited uids, permit changes, largest incentive,
  rank and emission moves, and groups with identical public scores.

## Why it matters

Subnet owners, validators and miners watch the metagraph to spot new registrations, lost
permits and sudden incentive shifts. A plain diff between two blocks answers "what changed
since I last looked" without a dashboard or a wallet.

## Status

Version 0.1.0. What is true today ([full results](docs/RESULTS.md)):

- The diff tests report **3 passed, 0 failed**, on fixture snapshots and without a network.
- A live fetch of testnet netuid 1 on 1 December 2026 at 2:24 PM IST (block 8564415) returned
  **256 neurons and 129 validator permits**. Every published incentive, rank, trust and
  consensus value was 0, and emission was non-zero for all 256. That is the chain data, not a
  display error ([docs/data/live-summary.json](docs/data/live-summary.json)).
- No wallet was created and no TAO was spent.

## Quick start (Windows)

You need [Python 3.10+](https://www.python.org/downloads/) and [Git](https://git-scm.com). In
PowerShell:

```powershell
git clone https://github.com/PrafullJ0shi/rankshift
cd rankshift
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/rankshift.py brief fixtures/before.json fixtures/after.json
```

On macOS and Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`. The `brief` and
`diff` commands on fixtures work without the SDK installed; `fetch` needs it.

## Usage

```powershell
python src/rankshift.py fetch --network test --netuid 1 --out before.json
# later
python src/rankshift.py fetch --network test --netuid 1 --out after.json
python src/rankshift.py brief before.json after.json
python src/rankshift.py diff before.json after.json
```

Start of the brief for the bundled fixtures:

```text
# rankshift brief — netuid 1 (test)

Blocks 100 → 200.
Neurons 4 → 5 (2 entered, 1 exited). Validators after: 2.

## Permit changes
- gained: [2]
- lost: none
```

`fetch` connects to `wss://test.finney.opentensor.ai:443` with an unsigned read. Mainnet is
refused by default.

## How it works

```mermaid
flowchart LR
  C["Bittensor testnet<br/>metagraph(netuid)"] -->|"bittensor SDK, unsigned"| F["fetch.py<br/>normalized snapshot"]
  F --> A["snapshot A"]
  F --> B["snapshot B"]
  A --> D["diff.py"]
  B --> D
  D --> J["JSON diff"]
  D --> M["Markdown brief"]
```

Snapshots share one schema (`src/schema.py`), so the diff is pure Python and is tested on
fixtures. Details: [docs/METHOD.md](docs/METHOD.md).

## Tests

```powershell
python -m unittest tests/test_diff.py
```

Result on 1 December 2026: 3 passed, 0 failed. `pytest -q` runs the same tests.

## Project structure

```text
src/rankshift.py   CLI: fetch, diff, brief
src/fetch.py       Bittensor SDK read
src/diff.py        snapshot comparison
src/schema.py      snapshot format
fixtures/          two small snapshots for tests
docs/data/         live testnet snapshot and summary
docs/              web page, method, results, pitch, roadmap
tests/test_diff.py diff tests
```

## Documentation

[Pitch](docs/PITCH.md) · [Method](docs/METHOD.md) · [Results](docs/RESULTS.md) ·
[Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md) · [Design notes](DESIGN.md)

## Roadmap

- Take a later snapshot of the same testnet subnet and commit a live-to-live diff once
  membership or emission moves.
- Read validator weights as a second, clearly labelled view.
- No registration, staking or mainnet-write path will be added.

## Limits

- Only one live snapshot so far; the committed diff is between fixtures.
- On that testnet subnet the published scores were all 0, so incentive and rank moves will be
  empty there until scores are set.
- Identical public scores are an observation, not proof of weight-copying or collusion.
- Small emission values are printed to six decimals and can show as 0.000000.

## Credits

Chain data read with the official Bittensor Python SDK. Fonts: Gabarito and Atkinson
Hyperlegible (SIL Open Font License). This project was built with AI-assisted coding. Every
figure in this README comes from a script or snapshot in this repository and can be re-run.

## Licence

MIT. See [LICENSE](LICENSE).
