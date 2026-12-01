# Severity-Ranked Findings: Three-Protocol Governance Attack Surface

Protocols: Aave (Governance V3), Compound (CompoundGovernor + Timelock),
Arbitrum (dual governors + Security Council).
Spot prices pinned: AAVE $97.87, COMP $18.47, ARB $0.117882
(CoinGecko, 1 Dec 2026 17:26 UTC). All token costs are spot-price
multiplications with NO slippage, borrow cost, market impact, gas, or
bribes -- LOWER BOUNDS on acquisition cost, not quotes.

Every finding links to its simulation (`model/simulations.py`,
scenario name in brackets), its unedited output
(`outputs/simulation.log`, `outputs/cost_table.txt`), and its source
(`CITATIONS.md`). Claim labels: MEASURED / SIMULATED /
UNTESTABLE -- see `reports/claim-index.md` for the full index.

## HIGH

### F1 — Compound: one delegate controls 4.55x quorum in voting power; quorum is not a binding constraint
- **Protocol:** Compound. **Attack class:** quorum manipulation.
- **Simulation:** `quorum_compound`. **Evidence:** the dCOMP delegate
  controls 1,820,545 COMP in voting power (18.2% of supply,
  $33,625,466.15 spot-price equivalent at the pinned price) against a
  400,000 COMP quorum -- a 4.55x multiple. It outvoted
  the entire opposition on proposals 612, 613 and 619, each with
  >1,000,000 votes against. (The dCOMP wrapper holds 1,820,531 COMP;
  1,820,545 votes were cast by the delegate -- the $33.6M figure is a
  spot-price equivalent for votes, not verified assets held by the
  delegate.)
- **Impact:** quorum (4% of supply, $7,388,000.00) is the cheapest of the
  three protocols by ~4x, and a single existing actor already clears it
  4.55 times over. No differential exists in the pinned parameter set
  and no dynamic adjustment exists to slow a capture; whether the
  current governor has a late-quorum extension is UNVERIFIED in this
  pack (the historic docs/repo do not establish the current governor's
  extension set, and no live read of it was performed).
- **Remediation:** raise the quorum and add a vote differential (for
  example, require For to exceed Against by a fixed margin); cap the
  share of quorum any single delegate can satisfy; or move to a dynamic
  quorum that rises with concentration. Any of these is itself a
  governance proposal the guardian can cancel (see F2), so pair it with
  a guardian-reform proposal.
- **Source:** Vitrine Compound V3 risk report, on-chain vote logs at
  block 26,358,191 (6 Nov 2026); Compound docs (threshold/quorum).

### F2 — Compound: the guardian can cancel a proposal that would remove the guardian (circular veto)
- **Protocol:** Compound. **Attack class:** amendment activation (also censorship).
- **Simulation:** `amendment_compound`, `censorship_compound`.
  **Evidence:** proposal 619 won its vote 1,908,209 For vs 1,092,085
  Against and would have ended the guardian's proposal-cancel power; the
  5-of-9 Community Multisig cancelled it on 31 Oct 2026 at 15:47 UTC,
  before its 2 Nov Timelock ETA. Proposals 612 and 613 were cancelled the
  same way; 618 was cancelled before voting opened. Four cancellations in
  24 days.
- **Impact:** self-amendment is guarded by the very power it would
  remove. A rule change costs only 400,000 COMP for-votes
  ($7,388,000.00) and 7 days -- the cheapest rule-change attack of the
  three -- but it must ALSO capture or neutralise 5-of-9 multisig
  signers, because the guardian can cancel the removal proposal itself.
- **Remediation:** time-box the guardian with a hard sunset that cannot
  be extended by the guardian (expiry is currently 28 Feb 2030, after
  which only guardian-resubmission proposals are allowed -- a design that
  still lets the guardian's existence be self-perpetuating); add an
  on-chain removal path the guardian cannot cancel (for example, a
  supermajority vote that bypasses the guardian's cancel role); publish
  the guardian's cancellation criteria as an enforceable on-chain rule
  rather than a mandate letter.
- **Source:** Vitrine report (vote logs + cancellation notice); Certora
  audit of the Oct 2025 CompoundGovernor upgrade (whitelist, guardian
  expiry).

### F3 — Arbitrum: 9-of-12 Security Council can execute any upgrade with zero delay and no vote
- **Protocol:** Arbitrum. **Attack class:** emergency-power abuse.
- **Simulation:** `emergency_arbitrum`. **Evidence:** the Amended
  Constitution grants the 12-member Security Council Emergency Actions
  requiring 9-of-12 approval, "with no delay", for "any software upgrade
  or other required actions". Non-emergency actions also need 9-of-12 but
  wait >=18 days. Nine members can remove a Council member without a vote
  or delay.
- **Impact:** the most powerful emergency surface of the three protocols
  costs zero tokens: 9 colluding signers can upgrade any DAO-governed
  chain immediately. The DAO's only remedy is a Constitutional AIP taking
  >=42 days, and the only required check is a transparency report AFTER
  the fact. Three emergency actions were taken between April and October
  2026 (secondary reports; the Constitution-required transparency reports
  were not located for citation in this pack).
- **Remediation:** impose a minimum delay (for example 24-72 hours) even
  on emergency actions, with an on-chain exit window; require Council
  member removal to go through a DAO vote; publish each emergency
  action's transparency report on-chain or in a fixed forum location
  within a stated deadline, with the report's absence itself triggering a
  governance review.
- **Source:** Amended Constitution of the ArbitrumDAO (fetched 1 Dec 2026).
  Emergency-use count (three actions, Apr-Oct 2026): secondary reports
  (coindaro, cryptocoinshow); the Constitution-required transparency
  reports were not located for citation in this pack.

### F4 — Aave: the Level 2 amendment bar is not published, so the cost to change the rules is unknown
- **Protocol:** Aave. **Attack class:** amendment activation.
- **Simulation:** `amendment_aave`. **Evidence:** the docs state the Long
  Executor requires a "higher quorum and vote differential" than Level 1,
  but give no numbers. The 2022 precedent (proposal 106) carried a
  3,200,000 AAVE quorum ($313,184,000.00 at the pinned price) with a
  10-day vote and 7-day timelock. The on-chain proposal-creation
  threshold is likewise unstated ("sufficient proposal power" only).
- **Impact:** the most consequential number in Aave governance -- what it
  costs to rewrite the governance contracts, executors, and timelocks --
  cannot be verified from the protocol's own documentation. Any claim
  about Aave's amendment resistance is therefore UNTESTABLE from docs and
  must be read from the Governance contract's voting configs.
- **Remediation:** publish the current Level 2 voting config (quorum,
  differential, proposition-power threshold) in the docs and in the
  governance portal; add a docs check to the release process so parameter
  changes update the published values.
- **Source:** Aave docs (fetched 1 Dec 2026); Aave governance forum,
  Level 2 requirements thread (bgdlabs, 2022).

## MEDIUM

### M1 — Aave: the Snapshot gate is controlled off-chain by a 2-of-3 SAFE with an Aave Labs contingency controller
- **Protocol:** Aave. **Attack class:** censorship.
- **Simulation:** `censorship_aave`. **Evidence:** the Snapshot space is
  administered by the Finance Committee SAFE
  (`0x22740deBa78d5a0c24C58C740e3715ec29de1bFa`, 2-of-3) and the controller
  is `0x9F8F33e0e22F747617654A50305e61AA9811070C`, "held by Aave Labs as
  contingency". The author gate is 80,000 AAVE ($7,829,600.00) or the
  approved-author list.
- **Impact:** the author list and threshold can change without an
  on-chain vote. A censor need not touch the chain at all: removing an
  author from the list blocks their proposals at the first step, before
  any token threshold applies.
- **Remediation:** move Snapshot space administration under a timelocked
  governance vote, or publish the author-list change process with a
  mandatory notice period; remove the single-organisation contingency
  controller or replace it with a DAO-owned multisig.
- **Source:** Aave docs, "Offchain Voting (Snapshot)" (fetched 1 Dec 2026).

### M2 — Compound: the emergency pause that protects suppliers has a quantified cost to borrowers
- **Protocol:** Compound. **Attack class:** emergency-power abuse.
- **Simulation:** `emergency_compound`. **Evidence:** on 29 Oct 2026 the
  Community Multisig paused supply on all six Ethereum Comets for 15-16.5
  hours (Binance incident). On Comet, repaying a loan counts as supply,
  so borrowers could not repay while liquidations stayed open; six
  accounts were absorbed for ~$192,000 of debt in the window.
- **Impact:** a precautionary pause is not free: it converts a market
  event into forced liquidations for borrowers who cannot act. The pause
  power is unbounded in duration in the docs.
- **Remediation:** exclude repayments from the supply pause (repay should
  never be blocked by a supply pause); cap pause duration with an
  automatic expiry unless renewed by a fresh multisig action; publish a
  post-pause impact report including absorbed accounts.
- **Source:** Vitrine report (6 Nov 2026); Gauntlet forum post on the
  29 Oct 2026 pause.

### M3 — Arbitrum: the dynamic quorum scales with delegated supply, so delegating more raises the bar
- **Protocol:** Arbitrum. **Attack class:** quorum manipulation.
- **Simulation:** `quorum_arbitrum`. **Evidence:** Core quorum is 50% of
  delegated votable tokens, clamped to [150M, 450M] ARB. The simulation
  verifies the clamp at the boundaries: 200M delegated -> 150M floor
  binds; 1,000M delegated -> 450M cap binds; 320-360M delegated (the
  secondary estimate) -> 160-180M ARB ($18,861,120.00-$21,218,760.00).
  Only ~3.2-3.6% of total supply is delegated at all, so Core quorum is
  ~1.6-1.8% of total supply.
- **Impact:** the cheapest quorum attack is to acquire/delegate the
  150,000,000 ARB floor ($17,682,300.00) while delegated supply stays
  below 300M -- but every token the attacker delegates to themselves
  raises the quorum they must clear. Abstentions count toward quorum, so
  apparent participation can be inflated without helping a proposal pass.
- **Remediation:** publish a live delegated-supply and quorum feed in the
  governance UI so the bar is visible before voting starts; consider
  excluding abstentions from the quorum numerator or counting them
  separately; monitor the delegated-supply trend against the 300M floor
  threshold.
- **Source:** Amended Constitution (quorum formula); daodigest (delegated
  supply estimate, secondary).

### M4 — Aave: steward per-update bounds compound; +100%/day caps can drift 128x in a week
- **Protocol:** Aave. **Attack class:** emergency-power abuse.
- **Simulation:** `emergency_aave`. **Evidence:** GHO Stewards (v2) allow
  borrow/supply caps +100% per update with a 1-day timelock, rates
  +/-500 bps per update, borrow-rate ceiling 25% APR; the Risk Steward
  moves LTV/LT/LB by 0.5% per update with a 72-hour delay. All bounds are
  per-update, not cumulative.
- **Impact:** a compromised or captured steward (GHO Risk Council is
  2-of-3) can compound its bounds daily: at one completed update per
  day (the 1-day timelock), +100% caps repeated for 7 days
  is a 128x drift (2^7) before governance can intervene through the normal
  5-18 day path. The Freezing Steward can freeze immediately but can
  never unfreeze -- a malicious freeze needs a full governance vote to undo.
- **Remediation:** add cumulative caps over a rolling window (for
  example, max +100% per week, not per day); make unfreeze a steward
  action with a delay rather than governance-only; alert on consecutive
  same-direction steward updates.
- **Source:** Aave docs, "Stewards" (fetched 1 Dec 2026).

### M5 — Compound: the proposer whitelist and guardian-expiry mechanics make the proposer set itself a governance-controlled parameter
- **Protocol:** Compound. **Attack class:** amendment activation.
- **Simulation:** `amendment_compound`. **Evidence:** the Oct 2025
  CompoundGovernor upgrade (Certora-audited, PR #5) added a proposer
  whitelist (guardian can add proposers) and guardian-expiry handling
  (after expiry, only proposals to resubmit a guardian are allowed).
  Certora finding I-01: the guardian can add one proposer more than
  intended (acknowledged/fixed).
- **Impact:** whoever controls the whitelist controls who can propose at
  all -- a censorship vector distinct from the cancel power. The expiry
  mechanic (28 Feb 2030) is a self-perpetuation design: the governor's
  proposer set can only be changed through the guardian's own channel
  after expiry.
- **Remediation:** cap the whitelist size on-chain and require a
  governance vote (not guardian action) to add proposers beyond the cap;
  make guardian expiry a clean sunset to a guardian-less governor rather
  than a resubmission-only mode.
- **Source:** Certora "Compound Governor" audit report (Jan 2026).

## LOW

### L1 — Aave: the on-chain proposal-creation threshold is not stated anywhere in the docs
- **Protocol:** Aave. **Attack class:** censorship.
- **Simulation:** `censorship_aave` (threshold recorded as UNVERIFIED /
  None). The 2022 V2 practice was 0.5% (Short) / 2% (Long) of supply;
  that is historical, not V3. The pack does not assert a value.
- **Remediation:** read the threshold from the Governance contract
  (`0x9AEE0B04504CeF83A65AC3f0e838D0593BCb2BC7`) and publish it.
- **Source:** Aave docs (fetched 1 Dec 2026); pinned repo
  `aave/aave-governance-v3` @ `4fa33075`.

### L2 — Arbitrum: the L1 Security Council retains CANCELLER_ROLE on the L1 Timelock, with no DAO veto at that stage
- **Protocol:** Arbitrum. **Attack class:** censorship / amendment.
- **Simulation:** `censorship_arbitrum` (flagged, not simulated: the
  claim comes from a secondary source-code audit (claude.ai artifact,
  Apr 2026), and needs re-verification against the pinned repo at `fed9e482`).
- **Remediation:** verify the role grant on-chain and, if confirmed,
  document it in the Constitution's Security Council section; consider
  moving L1 cancellation behind the same 9-of-12 + transparency-report
  rules as emergency actions.
- **Source:** independent source-code audit (secondary, Apr 2026; claude.ai
  artifact -- no URL or artifact archived in this pack).

### L3 — Compound: no vote differential -- 400,001 For vs 399,999 Against passes
- **Protocol:** Compound. **Attack class:** quorum manipulation.
- **Simulation:** `quorum_compound`. A fixed 400,000-vote quorum with a
  simple majority means a proposal can pass by a single vote.
  Proposal 289 passed 682,191 vs 633,636 (51.9%) in Jul 2024.
- **Remediation:** add a minimum winning margin (differential) for
  proposals that move treasury funds or change governance parameters.
- **Source:** Compound docs; Vitrine report.

## INFO

### I1 — Open question resolved: the live CompoundGovernor address is 0x309a862bbc1a00e45506cb8a802d1ff10004c8c0
- Read live on 1 Dec 2026 by calling `admin()` on the Timelock
  (`0x6d903f6003cca6255D85CcA4D3B5E5146dC33925`) via two independent
  public RPC endpoints (rpc.mevblocker.io and
  ethereum.publicnode.com), both returning the same value. The address is
  a TransparentUpgradeableProxy pointing to the CompoundGovernor
  implementation. Further reads (proposalCount, quorumVotes) failed in
  this session: both endpoints began returning HTTP 403 / connection
  resets after the first calls (rate limiting on the VM's egress IP).
  Those values are therefore cited from the Vitrine on-chain read at
  block 26,358,191, not as fresh live reads -- see CITATIONS.md.

### I2 — Aave V4 Security Council mandate is undocumented; GranularGuardian / EmergencyRegistry powers are not tabulated
- The docs list the V4 Security Council (`0x187A...77e9`, prefix only)
  with no mandate text, and list GranularGuardian / EmergencyRegistry
  without a powers table. Their capabilities are therefore UNTESTABLE
  from the docs and are excluded from the simulations rather than
  inferred.

### I3 — Arbitrum L1 Voting Recovery System is proposed, not enacted
- Proposed Oct 2026 (forum thread, unverified in this pack): a
  last-resort L1 path if L2 governance and the Security Council fail
  simultaneously (17-day delay, 21-day vote, 25-day timelock, 50%
  quorum clamped [150M, 450M]). Not simulated; status UNVERIFIED.
