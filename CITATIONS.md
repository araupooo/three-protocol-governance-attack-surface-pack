# Citations

Primary sources first, with secondary evidence labelled as such.
Every value in `model/parameters.py` traces to an entry here.
Verification method is stated per entry: a claim is only as strong
as the check behind it. Secondary measurements, dated external
reports, and the dead Compound docs URL are cited as what they are,
not as primary reads.

## Pinned source revisions

| Protocol | Repo | Commit (HEAD) | Commit date | Verified |
|---|---|---|---|---|
| Aave | `aave/aave-governance-v3` | `4fa33075256c737488dd1e3f05d8e13f0e183c7d` | 2025-09-17 | GitHub API, 1 Dec 2026 |
| Compound | `compound-finance/compound-protocol` | `a3214f67b73310d547e00fc578e8355911c9d376` | 2022-06-07 | GitHub API, 1 Dec 2026 |
| Arbitrum | `ArbitrumFoundation/governance` | `fed9e48285ac7bbb7d16deba67dccf1c1071324b` | 2026-11-30 | GitHub API, 1 Dec 2026 |

Note: `compound-protocol` is effectively frozen (last commit 2022); the
live governor moved to an OpenZeppelin-based CompoundGovernor in the Oct
2025 upgrade (Certora-audited). The pinned repo is therefore the
historic source, and live values are cited from the on-chain reads below.

## Official documentation (fetched 1 Dec 2026)

- Aave Governance V3 docs: https://aave.com/docs/ecosystem/governance
  (899 lines fetched 1 Dec 2026). Sections used: Architecture,
  Standard/Direct-to-AIP/Steward processes, Voting (Snapshot + on-chain),
  Guardians, Stewards, Horizon, Deployed Contracts (Ethereum).
- Arbitrum Amended Constitution: https://docs.arbitrum.foundation/dao-constitution
  (fetched 1 Dec 2026). Sections used: AIP phases 0-7, quorum formulas,
  Security Council (Emergency / Non-Emergency Actions).
- Arbitrum DAO FAQs / AIP lifecycle:
  https://docs.arbitrum.foundation/dao-faqs,
  https://docs.arbitrum.foundation/concepts/lifecycle-anatomy-aip-proposal
  (crawled 1 Dec 2026, per research foundation).
- Compound governance docs: https://docs.compound.finance/docs/governance
  -- returns HTTP 404 as of 1 Dec 2026 (the docs site moved; the v2 docs
  redirect to docs.compound.xyz). Compound parameters in this pack are
  therefore cited from the Vitrine on-chain read (below) and corroborated
  by independent summaries (1inch COMP token page; narrativegoldmine
  governance notes), not from the dead docs URL. The threshold, quorum,
  and timelock-delay values are the Vitrine-read values; the review
  period, voting period, grace period, max-actions, and autonomous-lock
  values rest on the docs as recorded in the research foundation and
  were not re-read live -- see the C18 provenance note in
  `reports/claim-index.md` for the per-parameter breakdown.

## Deployed contracts (pinned files read 1 Dec 2026)

- Aave, `aave/aave-governance-v3` @ `4fa33075`,
  `deployments/gov/mainnet/eth.json`:
  Governance `0x9AEE0B04504CeF83A65AC3f0e838D0593BCb2BC7`,
  ExecutorLvl1 `0x5300A1a15135EA4dc7aD5a167152C01EFc9b192A`,
  ExecutorLvl2 `0x17Dd33Ed0e3dD2a80E37489B8A63063161BE6957`,
  PayloadsController `0xdAbad81aF85554E9ae636395611C58F7eC1aAEc5`,
  VotingMachine `0x617332a777780F546261247F621051d0b98975Eb`.
- Compound, official `compound-protocol` `networks/mainnet.json`:
  GovernorBravo (historic) `0xc0Da02939E1441F497fd74F78cE7Decb17B66529`,
  Timelock `0x6d903f6003cca6255D85CcA4D3B5E5146dC33925`,
  COMP `0xc00e94Cb662C3520282E6f5717214004A7f26888`.
- Arbitrum, `ArbitrumFoundation/governance` @ `fed9e482`,
  `files/mainnet/deployedContracts.json`:
  Core Governor `0xf07DeD9dC292157749B6Fd268E37DF6EA38395B9`,
  Core Timelock `0x34d45e99f7D8c45ed05B5cA72D54bbD1fb3F98f0`,
  Treasury Governor `0x789fC99093B09aD01C34DC7251D0C89ce743e5a4`,
  Treasury Timelock `0xbFc1FECa8B09A5c5D3EFfE7429eBE24b9c09EF58`,
  L2 UpgradeExecutor `0xCF57572261c7c2BCF21ffD220ea7d1a27D40A827`,
  L1 Timelock `0xE6841D92B0C345144506576eC13ECf5103aC7f49`,
  L1 Executor `0x3ffFbAdAF827559da092217e474760E2b2c3CeDd`,
  Constitution `0x1D62fFeB72e4c360CcBbacf7c965153b00260417`.

## Live on-chain read performed for this pack (1 Dec 2026)

**CompoundGovernor address -- open question resolved.**

- Call: `eth_call`, `admin()` (selector `0xf851a440`) on the Compound
  Timelock `0x6d903f6003cca6255D85CcA4D3B5E5146dC33925`, tag `latest`.
- Result (both endpoints, identical):
  `0x000000000000000000000000309a862bbc1a00e45506cb8a802d1ff10004c8c0`
  i.e. admin = `0x309a862bbc1a00e45506cb8a802d1ff10004c8c0`.
- Endpoints: https://rpc.mevblocker.io and
  https://ethereum.publicnode.com (two independent public RPCs, both
  returning the same value on 1 Dec 2026 ~23:55 WIB).
- This is a TransparentUpgradeableProxy pointing to the CompoundGovernor
  implementation (per the Vitrine report). It resolves the previously
  open question of the live governor's full address (secondary sources
  truncated it as `0x309a862b...` / `0x309a...c8C0`).

**Reads attempted and FAILED in this session (recorded honestly):**

- Further `eth_call` reads on the CompoundGovernor proxy
  (`proposalCount()`, `quorumVotes()`, `proposalThreshold()`,
  `votingDelay()`, `votingPeriod()`, `proposalGuardian()`) and on the
  Timelock (`delay()`, `pendingAdmin()`) failed after the first successful
  calls: both endpoints began returning HTTP 403 Forbidden and connection
  resets (rate limiting against the VM's egress IP). Earlier attempts in
  the research session failed the same way on eth.llamarpc.com,
  cloudflare-eth.com, rpc.ankr.com, 1rpc.io, and
  eth-mainnet.public.blastapi.io (403s / timeouts).
- Those values are therefore cited from the Vitrine on-chain read at
  block 26,358,191 (below), NOT as fresh live reads. The pack does not
  present a documented value as a live-measured one.
- Arbitrum governor reads were not attempted from this VM: the governor
  contracts live on Arbitrum One, so an Ethereum-mainnet RPC cannot read
  them; no Arbitrum RPC endpoint was available in this session.

## Secondary measurements (named source, dated)

- Vitrine, "Compound V3: caution" risk report, published 6 Nov 2026,
  on-chain reads at block 26,358,191:
  https://10k.nyxshcon.org/risk/compound-v3
  Used for: proposalCount 623, quorum 400,000, threshold 25,000;
  Timelock delay 172,800, governor as admin, no pending admin; Community
  Multisig `0xbbf3f142` 5-of-9, guardian expiry 1,898,467,200
  (28 Feb 2030); dCOMP wrapper `0x91d14789` holds 1,820,531 COMP,
  delegated to `0x3b6431fb` voting 1,820,545; proposals 612/613/619 vote
  totals and guardian cancellations; 29 Oct 2026 pause (15-16.5h, 6
  accounts absorbed, ~$192K); proposals 622/623 (667,474 / 667,475 For,
  0 Against, Timelock ETA 7 Nov 18:47 UTC).
- Certora, "Compound Governor" security assessment (PR #5), review
  14-21 Oct 2025, report Jan 2026:
  https://raw.githubusercontent.com/Certora/SecurityReports/main/Reports/2026/01_07_2026_Compound_V3_Governor_Whitelist.pdf
  Used for: proposer whitelist, MIN_PROPOSERS, guardian-expiry handling,
  finding I-01.
- hudaa.dev, Aave participation-gap analysis (950 closed Snapshot votes
  on `aavedao.eth`): median 126 wallets/vote, median turnout 1.3%,
  median Nakamoto coefficient 2.
- daodigest (2026): Arbitrum delegated supply ~320-360M ARB.
- proofoftalk.io diligence (read live 9 Sep 2026): Arbitrum Security
  Council L1 Safe `0xF06E95eF589D9c38af242a8AAee8375f14023F85`, 9-of-12.
- Independent source-code audit of the Arbitrum governance contracts
  (claude.ai artifact, Apr 2026, secondary): 7-of-12 non-emergency scheduling into the Core
  Timelock, CANCELLER_ROLE revocation with de-facto cancel via
  executeCall, treasury rewrite via UpgradeExecutor, L1 SC CANCELLER_ROLE
  on the L1 Timelock. Flagged in the pack as needing re-verification
  against the pinned repo. No URL or artifact for this audit is archived
  in the pack; the citation is by identity and date as recorded in the
  research foundation.

## Forum / press (secondary, for dated events only)

- Aave governance forum, "Addendum: Updated Framework for ARFC and
  Temp Check Proposals" (governance.aave.com/t/18642): 80,000 vote
  differential (Level 1).
- Aave governance forum, "RFC: Aave Governance Adjust Level 2
  Requirements (Long Executor)" (governance.aave.com/t/8693, bgdlabs,
  2022): 3,200,000 AAVE quorum precedent (proposal 106).
- Compound forum record + press coverage of proposal 289 (Jul 2024):
  682,191 For vs 633,636 Against, 499,000 COMP moved, rescinded by
  agreement 30 Jul 2024.
- Gauntlet forum post on the 29 Oct 2026 Compound pause (Binance
  incident).
- Secondary reports of the Arbitrum Security Council's three emergency
  actions between April and October 2026, including 2 Oct 2026:
  coindaro, cryptocoinshow. The Constitution-required transparency
  reports for those actions were not located for citation in this pack.
  A September 2026 review of the Council's key exposure across three
  chains was published; the publishing outlet is not named in the
  research foundation and no URL is archived in this pack.

## Price source

- CoinGecko `/simple/price` (ids: aave, compound-governance-token,
  arbitrum; vs USD), read 1 Dec 2026 17:26 UTC:
  AAVE $97.87, COMP $18.47, ARB $0.117882.
  Prices are PINNED inputs in `model/parameters.py`; the harness does not
  fetch prices at run time, so reproduction is offline and deterministic.

## Verification method summary

- Pinned repo HEADs: GitHub API `GET /repos/{repo}/commits?per_page=1`
  (1 Dec 2026), full 40-char SHAs recorded in `model/parameters.py`.
- Aave deployment addresses: raw GitHub read of
  `deployments/gov/mainnet/eth.json` at the pinned commit.
- Arbitrum deployment addresses: raw GitHub read of
  `files/mainnet/deployedContracts.json` at the pinned commit.
- Aave docs: full page fetch (899 lines), 1 Dec 2026; guardian signer
  lists, steward bounds, and contract tables read from the live page.
- Arbitrum Constitution: full page fetch (324 lines), 1 Dec 2026;
  quorum formulas, thresholds, and Council rules read from the live page.
- CompoundGovernor address: live `eth_call` on two independent public
  RPC endpoints (see above).
- Compound parameters: Vitrine on-chain reads (block 26,358,191) +
  corroborating independent summaries; the official docs URL is dead
  (404) and is cited as such, not as a live source.
