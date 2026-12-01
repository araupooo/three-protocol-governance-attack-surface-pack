# Three-Protocol Governance Attack-Surface Evidence Pack

A deterministic, standard-library-only simulation harness that measures
the governance attack surface of three live protocols -- **Aave**
(Governance V3), **Compound** (CompoundGovernor + Timelock), and
**Arbitrum** (dual governors + Security Council) -- across four attack
classes: proposal censorship/gatekeeping, quorum manipulation and voter
apathy, emergency-power abuse, and amendment-activation controls.

## Results in brief

- **12 scenarios** (4 attack classes x 3 protocols), all run with
  fail-closed invariant checks; every check passes
  (`outputs/simulation.log`).
- **Cheapest quorum:** Compound, 400,000 COMP = $7,388,000.00 -- and one
  delegate already controls 4.55x quorum in voting power (1,820,545 votes,
  $33,625,466.15 spot-price equivalent; the dCOMP wrapper holds 1,820,531 COMP).
  The guardian, not the vote, is the binding constraint: it cancelled
  proposals 612, 613 and 619 in Oct 2026, including 619, which would have
  ended its own cancel power.
- **Cheapest rule change:** Compound again ($7,388,000.00, 7 days) -- but
  the guardian can cancel the change itself. Arbitrum needs a 150M ARB
  floor ($17,682,300.00, theoretical floor; at estimated delegated supply
  the current Core quorum is 160-180M ARB, $18,861,120.00-$21,218,760.00)
  plus >=42 days, or 9-of-12 Council capture for
  $0.00. Aave's current Level 2 quorum is **not published** (2022
  precedent: 3,200,000 AAVE, $313,184,000.00).
- **Emergency abuse costs zero tokens on all three protocols** -- it is
  multisig collusion only (Aave 4-of-7 / 5-of-9, Compound 5-of-9,
  Arbitrum 9-of-12). The 29 Oct 2026 Compound pause demonstrably cost
  borrowers: 6 accounts absorbed, ~$192,000, in 15-16.5 hours.
- **4 High, 5 Medium, 3 Low, 3 Info findings** with protocol-specific
  remediations: `reports/findings.md`.
- **Open question resolved:** the live CompoundGovernor address is
  `0x309a862bbc1a00e45506cb8a802d1ff10004c8c0`, read live via `admin()` on
  the Timelock from two independent public RPC endpoints on 1 Dec 2026.
- **Honest limits:** Aave's Level 2 quorum/differential and on-chain
  proposal threshold are UNVERIFIED (not in the docs); further live
  on-chain reads failed in this session (RPC rate limiting) and are cited
  from a dated secondary on-chain read instead. See `CITATIONS.md`.

## Environment

- Python 3.12 (any Python >= 3.10 works; developed and verified on 3.12.3)
- Standard library only -- no third-party packages, no network access,
  no build step. Spot prices are pinned inputs
  (`model/parameters.py`), so reproduction is offline and deterministic.

## Reproduction

From the pack directory:

```sh
# Full pipeline: simulations -> unedited log -> both manifests -> verify -> mutation tests
bash scripts/run_all.sh

# Verify both SHA-256 manifests only
sh scripts/verify_digests.sh

# Clean-room proof: fresh temp copy, wiped outputs, byte-identical
# re-run, plus the manifest check WITH a .git present
bash scripts/clean_reproduce.sh

# Mutation tests: deliberately broken implementations must FAIL the
# pipeline (each exits non-zero); run on their own or as part of run_all.sh
python3 scripts/mutation_tests.py

# Regenerate both manifests only
bash scripts/make_manifests.sh

# Run the simulations only (writes outputs/results.json, outputs/cost_table.txt)
python3 model/run.py outputs
```

## Layout

- `model/parameters.py` -- pinned governance parameters per protocol,
  each tagged MEASURED / DOC / SECONDARY / HISTORICAL / UNVERIFIED,
  with source comments.
- `model/simulations.py` -- the 12 scenarios (4 attack classes x 3
  protocols) with fail-closed invariant checks.
- `model/run.py` -- runner; writes `outputs/results.json` and
  `outputs/cost_table.txt`; exits non-zero on any invariant failure.
- `outputs/` -- unedited simulation log, cost table, results JSON, and
  the per-outputs SHA-256 manifest.
- `reports/findings.md` -- severity-ranked findings with remediations.
- `reports/claim-index.md` -- every substantive claim linked to its
  script, unedited output, and primary source, labelled MEASURED /
  SIMULATED / UNTESTABLE.
- `CITATIONS.md` -- pinned repos, docs, contract addresses, the live
  on-chain read log (including the reads that failed), and the price source.
- `docs/index.html` -- rendered findings page (open in a browser).
- `scripts/` -- `run_all.sh`, `clean_reproduce.sh`, `verify_digests.sh`,
  `make_manifests.sh`, `mutation_tests.py`.
- `.github/workflows/reproduce.yml` -- CI: verify committed manifests
  before regeneration, re-run, byte-compare against committed originals.

## Cost model

All token costs are spot-price multiplications (tokens x pinned price,
1 Dec 2026 17:26 UTC: AAVE $97.87, COMP $18.47, ARB $0.117882). They
EXCLUDE slippage, borrow/financing cost, market impact, gas, and bribes.
A real attacker acquiring 400,000 COMP, 320,000 AAVE, or 150,000,000 ARB
would move the price; the figures are therefore LOWER BOUNDS on
acquisition cost, not quotes.

## Simulation bounds

Modelled: proposal thresholds, quorum formulas (including Arbitrum's
clamped dynamic quorum), guardian/council collusion thresholds,
timelock windows, steward per-update bounds, and the demonstrated
Compound Oct 2026 cases (proposals 612/613/619, 29 Oct pause).

Excluded: slippage and market impact of acquiring tokens, voter identity
and off-chain coordination (attributions such as "one entity controls X"
are guardian/delegate attributions, not on-chain facts), private
multisig arrangements (signer independence behind nested SAFEs is not
publicly verifiable), and intent (whether a vote was an attack is a
matter of forum evidence, not something the model proves). The model
measures *capability*, not intent.
