# rankshift

A read-only monitoring tool for [Bittensor](https://www.bittensor.com/) subnets. Fetch two metagraph snapshots, then see who entered or left, whose incentive, rank or emission moved, which validator permits flipped, and which uids share identical public scores.

This is a **Track 2 (Developer Tools & Infrastructure)** entry for the [2026 Bittensor Global Hackathon](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon). It is not a Track 1 subnet and it does not spend TAO.

![rankshift](docs/assets/banner-light.png)

**Demo:** https://prafullj0shi.github.io/rankshift/
**Pitch:** [docs/PITCH.md](docs/PITCH.md)

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt   # pins bittensor==11.3.7
python -m unittest tests/test_diff.py
python src/rankshift.py brief fixtures/before.json fixtures/after.json
python src/rankshift.py fetch --network test --netuid 1 --out snapshot.json
```

`python -m unittest tests/test_diff.py` reports 3 passed, 0 failed.

`fetch` talks to the public testnet (`wss://test.finney.opentensor.ai:443`). The call is unsigned. Mainnet is refused by default. If a later command or faucet asks for a wallet deposit, a card, or a stake, stop.

## Live evidence (1 December 2026, 2:24 PM IST)

A fetch of testnet netuid 1 (apex) at block 8564415 returned 256 neurons and 129 validator permits. Every published incentive, rank, trust and consensus value was 0. Emission was non-zero for all 256 neurons. That is the chain data, not a display error. See [docs/data/live-summary.json](docs/data/live-summary.json).

Identical public scores in a diff are an observation, not proof of weight-copying or collusion.

This project was built with AI-assisted coding. Every figure in this README comes from a script in the repository and can be re-run.

## Licence

MIT. See [LICENSE](LICENSE).
