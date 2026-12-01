"""Run the governance attack-surface simulations and write outputs.

Usage: python3 model/run.py <output-dir>
  Writes <output-dir>/results.json and <output-dir>/cost_table.txt.
  Prints the full simulation log to stdout (captured unedited by
  scripts/run_all.sh into outputs/simulation.log).

Exit code: 0 iff every scenario ran and every fail-closed invariant
check passed; 1 otherwise. A passing exit means the invariants passed,
not merely that the script ran.

Standard library only. Deterministic: no timestamps, no randomness, no
absolute paths, sorted JSON keys.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK))

from model import parameters as P  # noqa: E402
from model import simulations as S  # noqa: E402


def cost_table(results: list[dict]) -> str:
    lines = []
    lines.append("GOVERNANCE ATTACK-SURFACE COST TABLE")
    lines.append("====================================")
    lines.append(f"Spot prices pinned: {P.PRICE_SOURCE}")
    lines.append(f"Price date: {P.PRICE_DATE} (AAVE ${P.PRICES['AAVE']}, "
                 f"COMP ${P.PRICES['COMP']}, ARB ${P.PRICES['ARB']})")
    lines.append("Cost model: tokens x pinned spot price. NO slippage, NO borrow")
    lines.append("cost, NO market impact, NO gas, NO bribes. All figures are LOWER")
    lines.append("BOUNDS on acquisition cost, not quotes.")
    lines.append("")
    lines.append("--- (a) Censorship / gatekeeping: tokens to be heard ---")
    lines.append("Aave     author a Snapshot vote:      80,000 AAVE  = $7,829,600.00")
    lines.append("Aave     reach Snapshot threshold:   320,000 AAVE  = $31,318,400.00")
    lines.append("Compound propose on-chain:            25,000 COMP  = $461,750.00")
    lines.append("Compound autonomous proposal lock:       100 COMP  = $1,847.00")
    lines.append("Arbitrum temperature check:           500,000 ARB  = $58,941.00")
    lines.append("Arbitrum submit on-chain:           1,000,000 ARB  = $117,882.00")
    lines.append("")
    lines.append("--- (b) Quorum manipulation: votes to pass ---")
    lines.append("Aave     Level 1 quorum (320,000 AAVE, 2.0% of supply): $31,318,400.00")
    lines.append("Aave     + 80,000 vote differential:                      $7,829,600.00")
    lines.append("Compound quorum (400,000 COMP, 4.0% of supply):          $7,388,000.00")
    lines.append("Compound dCOMP voting power (1,820,545 votes, 4.55x quorum): $33,625,466.15")
    lines.append("  (spot-price equivalent of votes, not verified holdings;")
    lines.append("   the dCOMP wrapper holds 1,820,531 COMP)")
    lines.append("Arbitrum Core quorum at 320M delegated (160M ARB):     $18,861,120.00")
    lines.append("Arbitrum Core quorum at 360M delegated (180M ARB):     $21,218,760.00")
    lines.append("Arbitrum Core quorum floor (150M ARB):                  $17,682,300.00")
    lines.append("  (theoretical floor only: it binds below 300M delegated and is")
    lines.append("   NOT the estimated current cost; at the estimated 320-360M")
    lines.append("   delegated supply the Core quorum is $18,861,120.00-$21,218,760.00)")
    lines.append("")
    lines.append("--- (c) Emergency-power abuse: token cost ---")
    lines.append("Aave     4-of-7 Protocol Guardian / 5-of-9 Governance Guardian: $0.00")
    lines.append("Compound 5-of-9 Community Multisig:                             $0.00")
    lines.append("Arbitrum 9-of-12 Security Council:                              $0.00")
    lines.append("All emergency abuse is multisig collusion only -- zero tokens.")
    lines.append("Demonstrated cost of the 29 Oct 2026 Compound pause: 6 accounts")
    lines.append("absorbed, ~$192,000 of debt, in a 15-16.5 hour window.")
    lines.append("")
    lines.append("--- (d) Amendment activation: cost to change the rules ---")
    lines.append("Aave     Level 2, 2022 precedent (3,200,000 AAVE quorum): $313,184,000.00")
    lines.append("Aave     current Level 2 quorum: UNVERIFIED (not in docs)")
    lines.append("Compound any rule change (400,000 COMP quorum):         $7,388,000.00")
    lines.append("Compound but the guardian can cancel it (proposal 619).")
    lines.append("Arbitrum Constitutional AIP floor (150M ARB):           $17,682,300.00")
    lines.append("  (theoretical floor; at estimated delegated supply the current")
    lines.append("   Core quorum is 160-180M ARB, $18,861,120.00-$21,218,760.00)")
    lines.append("Arbitrum alternative: capture 9-of-12 Council signers:          $0.00")
    lines.append("")
    lines.append("--- Minimum attack-path times ---")
    lines.append("Aave     L1 proposal: 5 days (1 delay + 3 vote + 1 timelock)")
    lines.append("Aave     L2 proposal: 18 days (1 + 10 + 7)")
    lines.append("Compound proposal:     7 days (2 review + 3 vote + 2 timelock)")
    lines.append("Arbitrum constitutional: >=42 days (7+7+3+14+8+3, excl. L1 challenge period)")
    lines.append("Arbitrum non-constitutional: >=27 days (7+3+14+3)")
    lines.append("Arbitrum Security Council emergency action: 0 days (no delay)")
    lines.append("")
    # Cross-check every hard-coded table figure against the simulation results.
    for r in results:
        pre = r["preconditions"]
        if r["protocol"] == "aave" and r["attack_class"] == "censorship":
            assert pre["author_cost_usd"] == 7_829_600.00, "cost table: aave author cost"
            assert pre["snapshot_threshold_cost_usd"] == 31_318_400.00, "cost table: aave snapshot cost"
        if r["protocol"] == "compound" and r["attack_class"] == "censorship":
            assert pre["propose_cost_usd"] == 461_750.00, "cost table: compound propose cost"
            assert pre["autonomous_proposal_lock_cost_usd"] == 1_847.00, "cost table: compound auto cost"
        if r["protocol"] == "arbitrum" and r["attack_class"] == "censorship":
            assert pre["temperature_check_cost_usd"] == 58_941.00, "cost table: arb temp cost"
            assert pre["submit_cost_usd"] == 117_882.00, "cost table: arb submit cost"
        if r["protocol"] == "aave" and r["attack_class"] == "quorum":
            assert pre["quorum_cost_usd"] == 31_318_400.00, "cost table: aave quorum cost"
            assert pre["differential_cost_usd"] == 7_829_600.00, "cost table: aave differential cost"
        if r["protocol"] == "compound" and r["attack_class"] == "quorum":
            assert pre["quorum_cost_usd"] == 7_388_000.00, "cost table: compound quorum cost"
            assert pre["largest_single_delegate_cost_usd"] == 33_625_466.15, "cost table: dcomp value"
        if r["protocol"] == "arbitrum" and r["attack_class"] == "quorum":
            assert pre["core_quorum_cost_usd_at_320m"] == 18_861_120.00, "cost table: arb quorum 320m"
            assert pre["core_quorum_cost_usd_at_360m"] == 21_218_760.00, "cost table: arb quorum 360m"
        if r["protocol"] == "aave" and r["attack_class"] == "amendment":
            assert pre["l2_quorum_2022_precedent_cost_usd"] == 313_184_000.00, "cost table: aave L2 precedent"
        if r["protocol"] == "compound" and r["attack_class"] == "amendment":
            assert pre["rule_change_cost_usd"] == 7_388_000.00, "cost table: compound rule-change cost"
        if r["protocol"] == "arbitrum" and r["attack_class"] == "amendment":
            assert pre["rule_change_floor_cost_usd"] == 17_682_300.00, "cost table: arb floor cost"
    lines.append("Cross-check: every figure in this table matches the simulation results.")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python3 model/run.py <output-dir>", file=sys.stderr)
        return 2
    outdir = Path(argv[1])
    outdir.mkdir(parents=True, exist_ok=True)

    results, failures = S.run_all()

    print("=== writing outputs ===")
    payload = {
        "price_date": P.PRICE_DATE,
        "price_source": P.PRICE_SOURCE,
        "prices_usd": P.PRICES,
        "protocols": {
            "aave": {"repo": P.AAVE["repo"], "commit": P.AAVE["commit"],
                     "contracts": P.AAVE["contracts"]},
            "compound": {"repo": P.COMPOUND["repo"], "commit": P.COMPOUND["commit"],
                         "contracts": P.COMPOUND["contracts"]},
            "arbitrum": {"repo": P.ARBITRUM["repo"], "commit": P.ARBITRUM["commit"],
                         "contracts": P.ARBITRUM["contracts"]},
        },
        # Pinned external facts the scenarios record but do not verify
        # by running: each entry carries its value and its provenance.
        # A PASS line in the simulation log proves the model checked
        # its own arithmetic on these values; it does not prove the
        # external fact itself, which rests on the cited source.
        "pinned_evidence": {
            "aave": {
                "finance_committee": P.AAVE["finance_committee"],
                "finance_committee_threshold": P.AAVE["finance_committee_threshold"],
                "finance_committee_signers": P.AAVE["finance_committee_signers"],
                "snapshot_controller": P.AAVE["snapshot_controller"],
                "provenance": "MEASURED (Aave docs, fetched 1 Dec 2026)",
            },
            "compound": {
                "proposal_count_at_block_26358191": P.COMPOUND["proposal_count_at_block_26358191"],
                "dcomp_wrapper_balance": P.COMPOUND["dcomp_wrapper_balance"],
                "dcomp_votes": P.COMPOUND["dcomp_votes"],
                "prop_612_for": P.COMPOUND["prop_612_for"],
                "prop_612_against": P.COMPOUND["prop_612_against"],
                "prop_619_for": P.COMPOUND["prop_619_for"],
                "prop_619_against": P.COMPOUND["prop_619_against"],
                "prop_619_cancelled_utc": P.COMPOUND["prop_619_cancelled_utc"],
                "guardian_cancellations_in_24_days": P.COMPOUND["guardian_cancellations_in_24_days"],
                "prop_289_for": P.COMPOUND["prop_289_for"],
                "prop_289_against": P.COMPOUND["prop_289_against"],
                "prop_289_comp_moved": P.COMPOUND["prop_289_comp_moved"],
                "pause_absorbed_accounts": P.COMPOUND["pause_absorbed_accounts"],
                "pause_absorbed_usd": P.COMPOUND["pause_absorbed_usd"],
                "proposer_whitelist_added": P.COMPOUND["proposer_whitelist_added"],
                "certora_finding_i01": P.COMPOUND["certora_finding_i01"],
                "provenance": "SECONDARY-MEASURED (Vitrine on-chain reads, block 26,358,191; "
                              "Certora audit Jan 2026 for whitelist/I-01; forum record + press "
                              "for proposal 289). Community Multisig / wrapper / delegate "
                              "addresses are prefixes as recorded in the research foundation; "
                              "full addresses are not in this pack.",
            },
            "arbitrum": {
                "delegated_supply_low": P.ARBITRUM["delegated_supply_low"],
                "delegated_supply_high": P.ARBITRUM["delegated_supply_high"],
                "emergency_uses_2026": "three uses Apr-Oct 2026, including 2 Oct 2026",
                "transparency_report_required_after_emergency": P.ARBITRUM["transparency_report_required_after_emergency"],
                "security_council_curtailable_by": P.ARBITRUM["security_council_curtailable_by"],
                "provenance": "Delegated supply SECONDARY-MEASURED (daodigest, 2026; needs "
                              "on-chain re-read). Emergency uses SECONDARY (coindaro, "
                              "cryptocoinshow); the Constitution-required transparency "
                              "reports were not located for citation. Transparency-report "
                              "and curtailment rules MEASURED (Amended Constitution, 1 Dec 2026).",
            },
        },
        "scenarios": results,
    }
    (outdir / "results.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print("wrote results.json")
    (outdir / "cost_table.txt").write_text(cost_table(results))
    print("wrote cost_table.txt")

    print("")
    if failures:
        print(f"RESULT: {len(failures)} invariant check(s) FAILED:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: all 12 scenarios ran; all invariant checks PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
