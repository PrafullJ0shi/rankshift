# Method

1. Normalize a metagraph into a stable snapshot (uid, scores, emission, stake, validator permit).
2. Diff two snapshots: entered and exited uids, permit flips, largest incentive, rank and emission moves, and groups with identical public scores.
3. Unit-test the diff against fixture snapshots, without a network.
4. Fetch live data with the official Bittensor Python SDK (`bittensor==11.3.7`) on the public testnet. The call is unsigned. No wallet and no stake are used. Mainnet is refused by default.
