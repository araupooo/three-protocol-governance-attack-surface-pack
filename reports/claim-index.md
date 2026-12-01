# Claim-to-Evidence Index

Every substantive claim in this pack, linked to the script that
computes it, the unedited output that records it, and the source it
rests on (primary or secondary, as labelled in the last column).

Labels:
- **MEASURED** -- read live from a primary source by the pack builder on
  1 Dec 2026 (on-chain read, pinned repo file, or official docs page).
- **SECONDARY-MEASURED** -- an independent party's published on-chain
  read, named source and dated.
- **SIMULATED** -- model output computed from pinned inputs under stated
  assumptions (spot-price costs exclude slippage, borrow cost, market
  impact, gas, bribes).
- **HISTORICAL** -- a dated past value, kept as precedent only.
- **UNTESTABLE** -- could not be verified; stated as an open question,
  never as fact.

Spot prices pinned: AAVE $97.87, COMP $18.47, ARB $0.117882 (CoinGecko,
1 Dec 2026 17:26 UTC). All costs are tokens x pinned price.

## Aave

| ID | Claim | Label | Script / scenario | Output | Source (primary / secondary) |
|---|---|---|---|---|---|
| C1 | Snapshot author gate: 80,000 AAVE proposition power or approved-author list | MEASURED | `censorship_aave` | `outputs/simulation.log`, `outputs/cost_table.txt` | Aave docs, "Offchain Voting (Snapshot)" (fetched 1 Dec 2026) |
| C2 | Snapshot threshold 320,000 AAVE; 1-day delay, 3-day vote | MEASURED | `censorship_aave` | `outputs/simulation.log` | Aave docs, "Offchain Voting (Snapshot)" |
| C3 | Level 1 quorum 320,000 participating, winner >=320,000, +80,000 differential | MEASURED | `quorum_aave` | `outputs/simulation.log` | Aave docs, "Onchain Voting"; differential per ARFC framework (governance.aave.com/t/18642) |
| C4 | L1: 1-day delay, 3-day vote, 1-day timelock, 7-day grace; L2: 10-day vote, 7-day timelock | MEASURED | `censorship_aave`, `amendment_aave` | `outputs/simulation.log` | Aave docs, "Onchain Voting" / "Long Executor" |
| C5 | Protocol Emergency Guardian 4-of-7, can pause markets; Governance Emergency Guardian 5-of-9, can cancel proposals; signer lists published | MEASURED | `emergency_aave` | `outputs/simulation.log` | Aave docs, "Guardians" (fetched 1 Dec 2026) |
| C6 | GHO Stewards: caps +100%/update, rates +/-500 bps/update, 1-day timelock, GHO Risk Council 2-of-3 (`0x8513e6F37dBc52De87b166980Fa3F50639694B60`) | MEASURED | `emergency_aave` | `outputs/simulation.log` | Aave docs, "Stewards" / "GHO Stewards" |
| C7 | Risk Steward: LTV/LT/LB +/-0.5% per update, 72h delay; Freezing Steward can freeze, cannot unfreeze | MEASURED | `emergency_aave` | `outputs/simulation.log` | Aave docs, "Stewards" / "Risk Stewards" |
| C8 | Snapshot space administered by Finance Committee SAFE `0x22740deBa78d5a0c24C58C740e3715ec29de1bFa`; controller `0x9F8F33e0e22F747617654A50305e61AA9811070C` held by Aave Labs (contingency) | MEASURED | `censorship_aave` | `outputs/results.json` (pinned_evidence.aave) | Aave docs, "Offchain Voting (Snapshot)" |
| C9 | Governance contract `0x9AEE0B04504CeF83A65AC3f0e838D0593BCb2BC7`; ExecutorLvl1 `0x5300A1a15135EA4dc7aD5a167152C01EFc9b192A`; ExecutorLvl2 `0x17Dd33Ed0e3dD2a80E37489B8A63063161BE6957` | MEASURED | `model/parameters.py` | `outputs/results.json` (protocols.aave.contracts) | `aave/aave-governance-v3` @ `4fa33075`, `deployments/gov/mainnet/eth.json` |
| C10 | Current Level 2 quorum/differential: NOT stated in docs | UNTESTABLE | `amendment_aave` (value None) | `outputs/simulation.log` | Aave docs (absence verified 1 Dec 2026) |
| C11 | 2022 Level 2 precedent: 3,200,000 AAVE quorum (proposal 106) | HISTORICAL | `amendment_aave` | `outputs/simulation.log` | Aave governance forum (bgdlabs, 2022) |
| C12 | On-chain proposal-creation threshold: NOT stated in docs | UNTESTABLE | `censorship_aave` (value None) | `outputs/simulation.log` | Aave docs (absence verified 1 Dec 2026) |
| C13 | Median 126 wallets/vote; median Nakamoto coefficient 2 (950 Snapshot votes) | SECONDARY-MEASURED | `quorum_aave` | `outputs/results.json` (quorum_aave preconditions) | hudaa.dev/participation-gap |
| C14 | Signer independence behind nested SAFEs is not publicly verifiable | UNTESTABLE | `emergency_aave` | `outputs/simulation.log` | Aave docs ("Guardians" note on nested SAFEs) |
| C15 | Authoring a Snapshot vote costs 80,000 AAVE = $7,829,600.00; reaching quorum costs 320,000 AAVE = $31,318,400.00 | SIMULATED | `censorship_aave`, `quorum_aave` | `outputs/cost_table.txt` | Computed from C1/C3 x pinned prices |

## Compound

| ID | Claim | Label | Script / scenario | Output | Source (primary / secondary) |
|---|---|---|---|---|---|
| C16 | Live governor is CompoundGovernor proxy `0x309a862bbc1a00e45506cb8a802d1ff10004c8c0` | MEASURED | `model/parameters.py` | `outputs/results.json` (protocols.compound.contracts) | `admin()` on Timelock `0x6d90...3925`, read live 1 Dec 2026 via rpc.mevblocker.io + ethereum.publicnode.com (both agreed) |
| C17 | Historic GovernorBravo `0xc0Da02939E1441F497fd74F78cE7Decb17B66529`; Timelock `0x6d903f6003cca6255D85CcA4D3B5E5146dC33925` | MEASURED | `model/parameters.py` | `outputs/results.json` (protocols.compound.contracts) | Official `compound-protocol` `networks/mainnet.json` |
| C18 | Threshold 25,000 COMP; quorum 400,000 for-votes; 2-day review; 3-day vote; 2-day timelock; 14-day grace; max 10 actions; autonomous proposal 100 COMP | SECONDARY-MEASURED (per-parameter provenance — see note below the Compound table) | `censorship_compound`, `quorum_compound`, `amendment_compound` | `outputs/simulation.log`, `outputs/results.json` (scenario preconditions) | Vitrine on-chain reads at block 26,358,191; Compound docs (URL returns 404 as of 1 Dec 2026 — cited as dead, not as a live source) |
| C19 | ProposalCount 623, quorum 400,000, threshold 25,000 on the live governor | SECONDARY-MEASURED | `quorum_compound` | `outputs/results.json` (pinned_evidence.compound.proposal_count_at_block_26358191); `outputs/simulation.log` ("ProposalCount == 623" check) | Vitrine report, block 26,358,191 (6 Nov 2026). Fresh live re-read FAILED in this session (RPC 403s) -- see CITATIONS.md |
| C20 | dCOMP delegate controls 1,820,545 COMP in voting power (18.2%, 4.55x quorum, $33,625,466.15 spot-price equivalent for votes, not verified holdings; the wrapper holds 1,820,531 COMP) | SECONDARY-MEASURED | `quorum_compound` | `outputs/simulation.log`, `outputs/cost_table.txt` | Vitrine vote logs (Oct-Nov 2026) |
| C21 | Proposals 612/613/619 passed with >1M votes against each and were cancelled by the 5-of-9 guardian; 619 cancelled 31 Oct 2026 15:47 UTC before its 2 Nov Timelock ETA; 618 cancelled pre-vote | SECONDARY-MEASURED | `censorship_compound`, `amendment_compound` | `outputs/results.json` (pinned_evidence.compound + quorum_compound/amendment_compound preconditions); `outputs/simulation.log` | Vitrine vote logs + guardian cancellation notice |
| C22 | Community Multisig `0xbbf3f142` (address prefix as recorded; full address not in this pack) is 5-of-9, proposal-guardian expiry 1,898,467,200 (28 Feb 2030) | SECONDARY-MEASURED | `emergency_compound` | `outputs/results.json` (emergency_compound preconditions); `outputs/simulation.log` | Vitrine, block 26,358,191 |
| C23 | 29 Oct 2026 pause: supply paused 15-16.5h on all six Ethereum Comets; repayments blocked; 6 accounts absorbed, ~$192,000 | SECONDARY-MEASURED | `emergency_compound` | `outputs/results.json` (emergency_compound preconditions); `outputs/simulation.log` | Vitrine report; Gauntlet forum post |
| C24 | Proposal 289 passed 682,191 vs 633,636 (51.9%), moving 499,000 COMP to a vault the DAO could not recall; rescinded by agreement 30 Jul 2024 | SECONDARY-MEASURED | `quorum_compound` | `outputs/results.json` (pinned_evidence.compound.prop_289_* + quorum_compound preconditions); `outputs/simulation.log` | Compound forum record + press coverage |
| C25 | Oct 2025 CompoundGovernor upgrade added proposer whitelist + guardian-expiry handling; Certora finding I-01 (guardian can add one proposer more than intended) | SECONDARY-MEASURED | `amendment_compound` | `outputs/results.json` (pinned_evidence.compound.proposer_whitelist_added + certora_finding_i01, and amendment_compound preconditions); `CITATIONS.md` (Certora entry) | Certora "Compound Governor" audit report (Jan 2026) |
| C26 | Proposing costs 25,000 COMP = $461,750.00; quorum costs 400,000 COMP = $7,388,000.00 | SIMULATED | `censorship_compound`, `quorum_compound` | `outputs/cost_table.txt` | Computed from C18 x pinned prices |

### C18 provenance note (per parameter)

The Compound docs URL returns 404, so no C18 parameter is labelled
MEASURED from the docs. The live governor address (C16) is the only
Compound value read live by this pack.

| Parameter | Value | Provenance |
|---|---|---|
| proposal_threshold | 25,000 COMP | SECONDARY-MEASURED (Vitrine, block 26,358,191) |
| quorum | 400,000 for-votes | SECONDARY-MEASURED (Vitrine, block 26,358,191) |
| voting_delay (review) | 2 days | SECONDARY (Compound docs as recorded in the research foundation; docs URL now 404; not re-read live) |
| voting_period | 3 days | SECONDARY (same as voting_delay) |
| timelock_delay | 172,800 s (2 days) | SECONDARY-MEASURED (Vitrine read delay() = 172,800) |
| grace_period | 14 days | SECONDARY (Compound docs as recorded in the research foundation; docs URL now 404; not re-read live) |
| max_actions | 10 | SECONDARY (Bravo-era docs value; UNVERIFIED on the current OZ-based governor, which has no documented on-chain max-actions cap) |
| autonomous_proposal_lock | 100 COMP | SECONDARY (Compound docs as recorded in the research foundation; docs URL now 404; not re-read live on the current governor) |
| late_quorum_extension | — (None) | UNTESTABLE (not verified on the current OZ-based governor; the historic docs/repo do not establish its extension set) |

## Arbitrum

| ID | Claim | Label | Script / scenario | Output | Source (primary / secondary) |
|---|---|---|---|---|---|
| C27 | Temperature check: 7 days, submitter needs >=500,000 votable ARB; on-chain submission needs >=1,000,000 delegated ARB; 3-day pre-vote delay | MEASURED | `censorship_arbitrum` | `outputs/results.json` (censorship_arbitrum preconditions) | Amended Constitution (fetched 1 Dec 2026) |
| C28 | Voting period >=14 days; +2-day extension if quorum reached in final 2 days | MEASURED | `censorship_arbitrum` | `outputs/results.json` (censorship_arbitrum preconditions + quorum_arbitrum preconditions) | Amended Constitution |
| C29 | Core quorum 50% of delegated (For and/or Abstain), clamped [150M, 450M] ARB; Treasury quorum 40%, clamped [100M, 300M] ARB | MEASURED | `quorum_arbitrum` | `outputs/simulation.log` | Amended Constitution |
| C30 | Constitutional AIP >=42 days end-to-end; non-constitutional >=27 days; L2 timelock 8d (constitutional) / 3d (treasury); L1 timelock 3d | MEASURED | `censorship_arbitrum`, `amendment_arbitrum` | `outputs/simulation.log` | Amended Constitution |
| C31 | Security Council: 12 members; Emergency Actions 9-of-12 with no delay; Non-Emergency Actions 9-of-12 with >=18-day delay; transparency report required after emergency actions; DAO can curtail/eliminate it by Constitutional AIP | MEASURED | `emergency_arbitrum` | `outputs/results.json` (emergency_arbitrum preconditions + pinned_evidence.arbitrum) | Amended Constitution |
| C32 | Core Governor `0xf07DeD9dC292157749B6Fd268E37DF6EA38395B9`; Core Timelock `0x34d45e99f7D8c45ed05B5cA72D54bbD1fb3F98f0`; Treasury Governor `0x789fC99093B09aD01C34DC7251D0C89ce743e5a4`; L2 UpgradeExecutor `0xCF57572261c7c2BCF21ffD220ea7d1a27D40A827`; L1 Timelock `0xE6841D92B0C345144506576eC13ECf5103aC7f49` | MEASURED | `model/parameters.py` | `outputs/results.json` (protocols.arbitrum.contracts) | `ArbitrumFoundation/governance` @ `fed9e482`, `files/mainnet/deployedContracts.json` |
| C33 | Delegated supply ~320-360M ARB (only ~3.2-3.6% of total supply delegated) | SECONDARY-MEASURED | `quorum_arbitrum` | `outputs/results.json` (quorum_arbitrum preconditions); `outputs/simulation.log` | daodigest (2026); needs on-chain re-read |
| C34 | Quorum clamp behaviour: 200M delegated -> 150M floor binds; 1,000M delegated -> 450M cap binds | SIMULATED | `quorum_arbitrum` (`arb_quorum`) | `outputs/simulation.log` | Computed from C29 (Constitution formula) |
| C35 | Core quorum floor costs 150,000,000 ARB = $17,682,300.00; quorum at 320M delegated costs $18,861,120.00 | SIMULATED | `quorum_arbitrum`, `amendment_arbitrum` | `outputs/cost_table.txt` | Computed from C29/C33 x pinned price |
| C36 | Security Council can schedule into the Core Timelock with 7-of-12; retains CANCELLER_ROLE on the L1 Timelock; can rewrite the treasury via UpgradeExecutor | SECONDARY (needs re-verification) | `emergency_arbitrum` (flagged, not asserted) | `CITATIONS.md` (secondary audit entry); flagged in `emergency_arbitrum` evidence_status — no model output asserts this | Independent source-code audit (claude.ai artifact, Apr 2026) — no URL or artifact archived in this pack |
| C37 | Three emergency actions between April and October 2026, including 2 Oct 2026 | SECONDARY | `emergency_arbitrum` | `CITATIONS.md` (secondary reports entry); flagged in `emergency_arbitrum` evidence_status — no model output asserts this | Secondary reports (coindaro, cryptocoinshow); Constitution-required transparency reports NOT located for citation |
| C38 | L1 Voting Recovery System proposed Oct 2026, not enacted | UNTESTABLE | `amendment_arbitrum` (flagged) | `outputs/simulation.log` | Arbitrum forum thread (unverified in this pack) |

## Cross-protocol (simulated comparisons)

| ID | Claim | Label | Script / scenario | Output | Source (primary / secondary) |
|---|---|---|---|---|---|
| C39 | Cheapest quorum (theoretical-floor comparison): Compound $7,388,000.00, then Arbitrum floor $17,682,300.00, then Aave $31,318,400.00. The Arbitrum floor is NOT the estimated current cost: at the estimated delegated supply (320-360M ARB) Core quorum costs $18,861,120.00-$21,218,760.00 | SIMULATED | `quorum_*` | `outputs/cost_table.txt` | Computed from C3/C18/C29 x pinned prices |
| C40 | Cheapest rule change: Compound $7,388,000.00 (but guardian-cancellable), then Arbitrum $17,682,300.00 + 42 days, then Aave 2022 precedent $313,184,000.00 (current bar UNVERIFIED). The Arbitrum figure is the theoretical floor; at estimated delegated supply the current Core quorum is $18,861,120.00-$21,218,760.00 | SIMULATED | `amendment_*` | `outputs/cost_table.txt` | Computed from C11/C18/C29 x pinned prices |
| C41 | Emergency abuse costs zero tokens on all three protocols (multisig collusion only) | SIMULATED | `emergency_*` | `outputs/cost_table.txt` | Follows from C5/C22/C31 (guardian/council design) |
| C42 | Minimum attack-path times: Aave L1 5d, Aave L2 18d, Compound 7d, Arbitrum constitutional >=42d, Arbitrum SC emergency 0d | SIMULATED | `censorship_*`, `amendment_*` | `outputs/cost_table.txt` | Computed from C4/C18/C30/C31 |
