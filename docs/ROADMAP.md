# Roadmap

- Take a later testnet snapshot of the same netuid and commit a live-to-live diff once emission or membership actually moves.
- Optional: read validator weights (`sub.read("weights", ...)`) as a second, clearly labelled view. Do not treat identical scores as proof of weight-copying.
- Do not add a registration, staking, or mainnet-write path. If a tool or faucet asks for a deposit, a card, or a stake, stop.
