# rankshift — design

## What it is

rankshift is a read-only monitoring tool for Bittensor subnets. It takes two metagraph snapshots and reports who entered or left, whose incentive or rank moved, which validator permits flipped, and which neurons share identical public scores. It does not set weights, register neurons, or move TAO.

This is a Track 2 (Developer Tools & Infrastructure) entry for the 2026 Bittensor Global Hackathon. It is not a Track 1 subnet.

## Colour and type

- Paper `#F6F2EA`, ink `#1A1916`, muted `#5E5A52`, line `#D9D3C7`.
- One accent: `#24325A`, with a darker companion `#9AA7C7` on the dark banner only.
- Display: Gabarito. Body: Atkinson Hyperlegible. IBM Plex Mono only for commands.
- No gradients, no glows, no emoji.

## Honesty

- Diffs and briefs are unit-tested against fixture snapshots, without a network.
- A live fetch uses the official Bittensor Python SDK against the public **testnet** (`wss://test.finney.opentensor.ai:443`). Reads are unsigned and do not require a wallet or stake.
- This project will not call a wallet, will not register a subnet or a neuron, and will not spend TAO. Mainnet is not the default. If a tool or faucet asks for a deposit, a card, or a stake, stop.
- Identical public scores are reported as an observation, not as proof of weight-copying or collusion.
