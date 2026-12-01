# rankshift — short pitch

**Track:** Developer Tools & Infrastructure (Track 2)
**One line:** A read-only brief of how a Bittensor subnet's public metagraph changed between two blocks.

## The problem

Subnet owners, miners and validators spend a lot of time asking the same questions after an epoch: who entered or left, whose emission moved, who gained a validator permit, and whether a cluster of uids now share the same public scores. The official SDK and `btcli` can print a metagraph, but they do not produce a small, repeatable diff or a brief that can be checked into a repository.

## What it does

rankshift fetches a testnet metagraph with the official SDK, stores a snapshot, and diffs it against an earlier one. The brief lists membership changes, permit flips, the largest incentive, rank and emission moves, and identical public-score groups. Those groups are labelled as observations, not as proof of weight-copying.

## Who it is for

Developers and operators who already work on a subnet and need a compact, automatable health brief. Installation is `pip install -r requirements.txt`. There is no wallet, no stake, and no write path.

## Go-to-market

Start as a free CLI and a static dashboard for testnet. Later, a hosted read-only feed for teams who want scheduled briefs. It should stay compatible with the official SDK rather than inventing a private API. It should not become a staking or trading product.

## What we are not claiming

This is not a new subnet (Track 1) and it does not call existing inference subnets as a product (Track 3). A live testnet snapshot on 1 December 2026 showed incentive, rank, trust and consensus all at 0 on netuid 1, while emission and stake were populated. The tool reports that honestly.
