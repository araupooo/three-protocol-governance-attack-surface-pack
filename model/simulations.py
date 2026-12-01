"""Deterministic governance attack-surface simulations.

Four attack classes x three protocols. Every scenario returns measurable
preconditions (tokens/votes needed, thresholds, timelock windows) and
measurable impact (what the attacker gains, what breaks, what it costs
at the pinned spot prices). No network access, no randomness, no time
dependence: all inputs come from model/parameters.py.

Cost model boundary (stated in every cost table): costs are
spot-price multiplications (tokens x pinned price). They EXCLUDE
slippage, borrow/financing cost, market impact, gas, and bribes. A real
attacker acquiring 400,000 COMP, 320,000 AAVE, or 150,000,000 ARB
would move the price; the figures below are therefore LOWER BOUNDS on
acquisition cost, not quotes.

Each scenario function returns a dict with:
  protocol, attack_class, title, preconditions (dict), impact (dict),
  cost_usd (float or None), evidence_status (MEASURED / SIMULATED /
  UNTESTABLE per field), checks (list of invariant descriptions).

run_all() executes every scenario, runs the fail-closed invariant
checks, and returns (results, failures). Any failure makes the caller
exit non-zero.
"""

from __future__ import annotations

from model import parameters as P

FAILURES: list[str] = []


def check(condition: bool, label: str) -> None:
    """Fail-closed invariant check: record and print, never silently pass."""
    if condition:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        FAILURES.append(label)


def cost_usd(tokens: int | float, symbol: str) -> float:
    return tokens * P.PRICES[symbol]


def pct(part: int | float, whole: int | float) -> float:
    return 100.0 * part / whole


# ---------------------------------------------------------------------------
# (a) Proposal censorship / gatekeeping
# ---------------------------------------------------------------------------

def censorship_aave() -> dict:
    author_cost = cost_usd(P.AAVE["snapshot_author_threshold"], "AAVE")
    submit_cost = cost_usd(P.AAVE["snapshot_threshold"], "AAVE")
    result = {
        "protocol": "aave",
        "attack_class": "censorship",
        "title": "Aave: Snapshot author gate + Governance Emergency Guardian cancel",
        "preconditions": {
            "tokens_to_author_snapshot": P.AAVE["snapshot_author_threshold"],
            "author_cost_usd": round(author_cost, 2),
            "tokens_to_reach_snapshot_threshold": P.AAVE["snapshot_threshold"],
            "snapshot_threshold_cost_usd": round(submit_cost, 2),
            "onchain_creation_threshold_tokens": P.AAVE["onchain_creation_threshold"],
            "censor": "Governance Emergency Guardian (5-of-9) can cancel any proposal; "
                      "Snapshot space administered by Finance Committee SAFE, "
                      "controller held by Aave Labs (contingency)",
            "min_censor_window_days_l1": (P.AAVE["l1_voting_delay_days"]
                                           + P.AAVE["l1_voting_days"]
                                           + P.AAVE["l1_timelock_days"]),
            "min_censor_window_days_l2": (P.AAVE["l1_voting_delay_days"]
                                           + P.AAVE["l2_voting_days"]
                                           + P.AAVE["l2_timelock_days"]),
        },
        "impact": {
            "attacker_gain": "A censor holding 5-of-9 guardian keys can kill any proposal "
                             "at any point before execution, with no token cost and no "
                             "time bound stated in the docs.",
            "what_breaks": "The off-chain Snapshot gate is controlled by a 2-of-3 "
                           "Finance Committee SAFE with an Aave Labs contingency "
                           "controller: the author list and threshold can change "
                           "without an on-chain vote.",
            "cost_to_censor_usd": 0.0,
        },
        "evidence_status": {
            "thresholds": "MEASURED (docs, 1 Dec 2026)",
            "onchain_creation_threshold": "UNTESTABLE from docs (not stated)",
            "guardian_cancel": "MEASURED (docs, 1 Dec 2026)",
        },
    }
    check(author_cost == 80_000 * 97.87, "aave/censorship: 80,000 AAVE author cost == 80,000 x $97.87")
    check(round(author_cost, 2) == 7_829_600.00, "aave/censorship: author cost == $7,829,600.00")
    check(submit_cost == 320_000 * 97.87, "aave/censorship: 320,000 AAVE threshold cost == 320,000 x $97.87")
    check(result["preconditions"]["min_censor_window_days_l1"] == 5, "aave/censorship: L1 window 1+3+1 == 5 days")
    check(result["preconditions"]["min_censor_window_days_l2"] == 18, "aave/censorship: L2 window 1+10+7 == 18 days")
    check(P.AAVE["onchain_creation_threshold"] is None, "aave/censorship: on-chain threshold honestly None (UNVERIFIED)")
    return result


def censorship_compound() -> dict:
    threshold_cost = cost_usd(P.COMPOUND["proposal_threshold"], "COMP")
    auto_cost = cost_usd(P.COMPOUND["autonomous_proposal_lock"], "COMP")
    result = {
        "protocol": "compound",
        "attack_class": "censorship",
        "title": "Compound: 25,000 COMP threshold + guardian cancel (demonstrated 4x, Oct 2026)",
        "preconditions": {
            "tokens_to_propose": P.COMPOUND["proposal_threshold"],
            "propose_cost_usd": round(threshold_cost, 2),
            "autonomous_proposal_lock_tokens": P.COMPOUND["autonomous_proposal_lock"],
            "autonomous_proposal_lock_cost_usd": round(auto_cost, 2),
            "censor": "Proposal Guardian (Community Multisig, 5-of-9) can cancel any "
                      "proposal before execution; demonstrated 4 cancellations in 24 days "
                      "(proposals 612, 613, 618, 619, Sep-Oct 2026)",
            "min_censor_window_days": (P.COMPOUND["voting_delay_days"]
                                        + P.COMPOUND["voting_days"]
                                        + P.COMPOUND["timelock_delay_days"]),
            "grace_days_after_timelock": P.COMPOUND["grace_days"],
        },
        "impact": {
            "attacker_gain": "A censor holding 5-of-9 guardian keys can kill any proposal "
                             "that passed the vote, including one that would remove the "
                             "guardian itself (proposal 619: 1,908,209 For vs 1,092,085 "
                             "Against, cancelled 31 Oct 2026 15:47 UTC, before its 2 Nov "
                             "Timelock ETA).",
            "what_breaks": "On-chain majority rule is not final: the guardian is the "
                           "binding constraint, not the vote. Four cancellations in 24 "
                           "days show the veto is exercised, not theoretical.",
            "cost_to_censor_usd": 0.0,
        },
        "evidence_status": {
            "thresholds": "SECONDARY-MEASURED (Vitrine on-chain reads, block 26,358,191; Compound docs URL now 404)",
            "guardian_cancellations": "SECONDARY-MEASURED (Vitrine vote logs + cancellation notice)",
        },
    }
    check(threshold_cost == 25_000 * 18.47, "compound/censorship: 25,000 COMP cost == 25,000 x $18.47")
    check(round(threshold_cost, 2) == 461_750.00, "compound/censorship: propose cost == $461,750.00")
    check(round(auto_cost, 2) == 1_847.00, "compound/censorship: autonomous lock cost == $1,847.00")
    check(result["preconditions"]["min_censor_window_days"] == 7, "compound/censorship: window 2+3+2 == 7 days")
    return result


def censorship_arbitrum() -> dict:
    temp_cost = cost_usd(P.ARBITRUM["temperature_check_threshold"], "ARB")
    submit_cost = cost_usd(P.ARBITRUM["proposal_threshold"], "ARB")
    result = {
        "protocol": "arbitrum",
        "attack_class": "censorship",
        "title": "Arbitrum: 500k ARB temperature check + 1M ARB on-chain threshold, no guardian cancel (secondary, unverified)",
        "preconditions": {
            "tokens_to_temperature_check": P.ARBITRUM["temperature_check_threshold"],
            "temperature_check_cost_usd": round(temp_cost, 2),
            "temperature_check_days": P.ARBITRUM["temperature_check_days"],
            "tokens_to_submit_onchain": P.ARBITRUM["proposal_threshold"],
            "submit_cost_usd": round(submit_cost, 2),
            "pre_vote_delay_days": P.ARBITRUM["pre_vote_delay_days"],
            "voting_days": P.ARBITRUM["voting_days"],
            "censor": "No guardian cancel on the Core Governor path, per the "
                      "secondary source-code audit (CANCELLER_ROLE revoked; "
                      "de-facto cancel via Security Council executeCall is "
                      "also SECONDARY and needs re-verification against the "
                      "pinned repo). Proposer must maintain 1,000,000 "
                      "delegated ARB.",
            "min_censor_window_days_constitutional": P.ARBITRUM["min_days_constitutional"],
            "min_censor_window_days_non_constitutional": P.ARBITRUM["min_days_non_constitutional"],
        },
        "impact": {
            "attacker_gain": "On the secondary-audit reading, no single censor can "
                             "kill a proposal pre-vote: the cheapest gate is the "
                             "500,000 ARB temperature-check threshold ($58,941.00 at "
                             "the pinned price). The defence is the 42-day "
                             "constitutional path itself, which gives the DAO time to react.",
            "what_breaks": "Nothing is censored by design -- but the same long path "
                           "means a malicious proposal also takes >=42 days to stop "
                           "once submitted; only the Security Council (9-of-12) can act "
                           "faster, and only by emergency upgrade, not by cancelling the vote.",
            "cost_to_censor_usd": 0.0,
        },
        "evidence_status": {
            "thresholds": "MEASURED (Amended Constitution, 1 Dec 2026)",
            # Downgraded: the Constitution does not establish on-chain
            # role state. The "no guardian cancel" claim rests on the
            # unnamed secondary audit (claude.ai artifact, Apr 2026)
            # and is UNVERIFIED until the role grant is checked
            # against the pinned repo or read on-chain.
            "no_guardian_cancel": "SECONDARY (source-code audit, Apr 2026; needs re-verification)",
        },
    }
    check(round(temp_cost, 2) == 58_941.00, "arbitrum/censorship: temp-check cost == $58,941.00")
    check(round(submit_cost, 2) == 117_882.00, "arbitrum/censorship: submit cost == $117,882.00")
    check(P.ARBITRUM["temperature_check_days"] == 7, "arbitrum/censorship: temperature check is 7 days")
    check(P.ARBITRUM["pre_vote_delay_days"] == 3, "arbitrum/censorship: pre-vote delay is 3 days")
    check(P.ARBITRUM["voting_days"] == 14, "arbitrum/censorship: voting period is >=14 days")
    check(P.ARBITRUM["min_days_constitutional"] == 7 + 7 + 3 + 14 + 8 + 3,
          "arbitrum/censorship: constitutional 7+7+3+14+8+3 == 42 days (excl. L1 challenge period)")
    check(P.ARBITRUM["min_days_non_constitutional"] == 7 + 3 + 14 + 3,
          "arbitrum/censorship: non-constitutional 7+3+14+3 == 27 days")
    return result


# ---------------------------------------------------------------------------
# (b) Quorum manipulation / voter apathy
# ---------------------------------------------------------------------------

def quorum_aave() -> dict:
    quorum_cost = cost_usd(P.AAVE["l1_quorum"], "AAVE")
    diff_cost = cost_usd(P.AAVE["l1_differential"], "AAVE")
    result = {
        "protocol": "aave",
        "attack_class": "quorum",
        "title": "Aave: 320,000 AAVE quorum + 80,000 differential; median Nakamoto coefficient 2",
        "preconditions": {
            "votes_to_reach_quorum": P.AAVE["l1_quorum"],
            "quorum_pct_of_supply": round(pct(P.AAVE["l1_quorum"], P.TOTAL_SUPPLY["AAVE"]), 2),
            "quorum_cost_usd": round(quorum_cost, 2),
            "vote_differential": P.AAVE["l1_differential"],
            "differential_cost_usd": round(diff_cost, 2),
            "median_wallets_per_snapshot_vote": P.AAVE["median_wallets_per_snapshot_vote"],
            "median_nakamoto_coefficient": P.AAVE["median_nakamoto_coefficient"],
        },
        "impact": {
            "attacker_gain": "320,000 AAVE ($31,318,400.00 at the pinned price) of "
                             "participation plus an 80,000-vote winning margin passes a "
                             "Level 1 proposal. With a median Nakamoto coefficient of 2, "
                             "capturing or bribing the top ~2-5 delegates is cheaper than "
                             "buying the tokens outright.",
            "what_breaks": "Quorum is a participation bar, not a security bar: the "
                           "winner must itself hold >=320,000 votes, but a 2-wallet "
                           "decisive set means the vote is effectively decided by a "
                           "handful of delegates.",
            "cheapest_path": "Delegate/bribe the decisive wallets rather than buy 320,000 AAVE.",
        },
        "evidence_status": {
            "quorum_and_differential": "MEASURED (docs, 1 Dec 2026)",
            "apathy_baseline": "SECONDARY-MEASURED (hudaa.dev, 950 Snapshot votes)",
        },
    }
    check(round(quorum_cost, 2) == 31_318_400.00, "aave/quorum: quorum cost == $31,318,400.00")
    check(round(diff_cost, 2) == 7_829_600.00, "aave/quorum: differential cost == $7,829,600.00")
    check(pct(P.AAVE["l1_quorum"], P.TOTAL_SUPPLY["AAVE"]) == 2.0, "aave/quorum: 320,000/16,000,000 == 2.0%")
    return result


def quorum_compound() -> dict:
    quorum_cost = cost_usd(P.COMPOUND["quorum"], "COMP")
    dcomp_cost = cost_usd(P.COMPOUND["dcomp_votes"], "COMP")
    multiple = P.COMPOUND["dcomp_votes"] / P.COMPOUND["quorum"]
    result = {
        "protocol": "compound",
        "attack_class": "quorum",
        "title": "Compound: 400,000 COMP quorum; one delegate controls 4.55x quorum in voting power (Oct 2026)",
        "preconditions": {
            "votes_to_reach_quorum": P.COMPOUND["quorum"],
            "quorum_pct_of_supply": round(pct(P.COMPOUND["quorum"], P.TOTAL_SUPPLY["COMP"]), 2),
            "quorum_cost_usd": round(quorum_cost, 2),
            "largest_single_delegate_votes": P.COMPOUND["dcomp_votes"],
            "largest_single_delegate_multiple_of_quorum": round(multiple, 2),
            "largest_single_delegate_cost_usd": round(dcomp_cost, 2),
            "vote_differential": None,
            "proposal_count_at_block_26358191": P.COMPOUND["proposal_count_at_block_26358191"],
            "prop_612_for": P.COMPOUND["prop_612_for"],
            "prop_612_against": P.COMPOUND["prop_612_against"],
            "prop_619_for": P.COMPOUND["prop_619_for"],
            "prop_619_against": P.COMPOUND["prop_619_against"],
            "prop_289_for": P.COMPOUND["prop_289_for"],
            "prop_289_against": P.COMPOUND["prop_289_against"],
            "prop_289_comp_moved": P.COMPOUND["prop_289_comp_moved"],
            # UNTESTABLE: the current governor's late-quorum behaviour
            # was not verified in this pack (see parameters.py).
            "late_quorum_extension": P.COMPOUND["late_quorum_extension"],
        },
        "impact": {
            "attacker_gain": "The dCOMP delegate controls 1,820,545 votes "
                             "($33,625,466.15 spot-price equivalent), which "
                             "clears quorum 4.55 times over and outvoted the entire "
                             "opposition on proposals 612, 613 and 619 (>1,000,000 votes "
                             "against each). Quorum is not a binding constraint on that "
                             "actor at all. (The dCOMP wrapper holds 1,820,531 COMP; "
                             "1,820,545 votes were cast by the delegate -- the "
                             "$33.6M figure is a spot-price equivalent for votes, "
                             "not verified assets held by the delegate.)",
            "what_breaks": "A fixed 400,000-vote quorum with no differential in "
                           "the pinned parameter set means a proposal can pass "
                           "400,001 vs 399,999. Whether the current governor "
                           "has a late-quorum extension is UNTESTABLE in this "
                           "pack (not verified on the current OZ-based "
                           "governor). Proposal 289 (Jul 2024) already passed "
                           "682,191 vs 633,636 (51.9%) and moved 499,000 COMP "
                           "to a vault the DAO could not recall.",
            "cheapest_path": "Buy/borrow 400,000 COMP ($7,388,000.00) -- the cheapest "
                             "quorum of the three protocols by ~4x -- or delegate through "
                             "the existing 18.2% bloc.",
        },
        "evidence_status": {
            "quorum": "SECONDARY-MEASURED (Vitrine on-chain reads, block 26,358,191; Compound docs URL now 404)",
            "dcomp_bloc": "SECONDARY-MEASURED (Vitrine vote logs, Oct-Nov 2026)",
            "proposal_289": "SECONDARY-MEASURED (forum record + press coverage)",
            "proposal_count": "SECONDARY-MEASURED (Vitrine, block 26,358,191)",
            "late_quorum_extension": "UNTESTABLE (not verified on the current OZ-based governor)",
        },
    }
    check(round(quorum_cost, 2) == 7_388_000.00, "compound/quorum: quorum cost == $7,388,000.00")
    check(pct(P.COMPOUND["quorum"], P.TOTAL_SUPPLY["COMP"]) == 4.0, "compound/quorum: 400,000/10,000,000 == 4.0%")
    check(abs(multiple - 4.5513625) < 1e-9, "compound/quorum: dCOMP multiple == 1,820,545/400,000 == 4.5513625")
    check(round(multiple, 2) == 4.55, "compound/quorum: dCOMP multiple rounds to 4.55x")
    check(round(dcomp_cost, 2) == 33_625_466.15, "compound/quorum: dCOMP value == $33,625,466.15")
    check(P.COMPOUND["proposal_count_at_block_26358191"] == 623,
          "compound/quorum: ProposalCount == 623 at block 26,358,191 (Vitrine)")
    check(P.COMPOUND["late_quorum_extension"] is None,
          "compound/quorum: late-quorum extension honestly None (UNTESTABLE on current governor)")
    check(P.COMPOUND["prop_289_for"] == 682_191 and P.COMPOUND["prop_289_against"] == 633_636
          and P.COMPOUND["prop_289_comp_moved"] == 499_000,
          "compound/quorum: proposal 289 passed 682,191 vs 633,636 (51.9%), moving 499,000 COMP")
    check(P.COMPOUND["prop_612_for"] > P.COMPOUND["prop_612_against"] and
          P.COMPOUND["prop_612_against"] > 1_000_000,
          "compound/quorum: 612 passed despite >1M against (1,887,953 vs 1,041,003)")
    check(P.COMPOUND["prop_619_for"] > P.COMPOUND["prop_619_against"] and
          P.COMPOUND["prop_619_against"] > 1_000_000,
          "compound/quorum: 619 passed despite >1M against (1,908,209 vs 1,092,085)")
    return result


def arb_quorum(delegated: int, kind: str = "core") -> int:
    """Constitutional quorum formula: pct of delegated, clamped [floor, cap]."""
    if kind == "core":
        raw = P.ARBITRUM["core_quorum_pct"] * delegated
        return int(max(P.ARBITRUM["core_quorum_floor"],
                       min(P.ARBITRUM["core_quorum_cap"], raw)))
    raw = P.ARBITRUM["treasury_quorum_pct"] * delegated
    return int(max(P.ARBITRUM["treasury_quorum_floor"],
                   min(P.ARBITRUM["treasury_quorum_cap"], raw)))


def quorum_arbitrum() -> dict:
    low, high = P.ARBITRUM["delegated_supply_low"], P.ARBITRUM["delegated_supply_high"]
    core_low = arb_quorum(low, "core")
    core_high = arb_quorum(high, "core")
    core_floor_case = arb_quorum(200_000_000, "core")
    core_cap_case = arb_quorum(1_000_000_000, "core")
    treasury_mid = arb_quorum(340_000_000, "treasury")
    result = {
        "protocol": "arbitrum",
        "attack_class": "quorum",
        "title": "Arbitrum: dynamic quorum (50% of delegated, clamped [150M, 450M]); only ~3.2-3.6% of supply delegated",
        "preconditions": {
            "delegated_supply_assumed_low": low,
            "delegated_supply_assumed_high": high,
            "core_quorum_at_320m_delegated": core_low,
            "core_quorum_at_360m_delegated": core_high,
            "core_quorum_cost_usd_at_320m": round(cost_usd(core_low, "ARB"), 2),
            "core_quorum_cost_usd_at_360m": round(cost_usd(core_high, "ARB"), 2),
            "core_quorum_floor_case_delegated_200m": core_floor_case,
            "core_quorum_cap_case_delegated_1000m": core_cap_case,
            "treasury_quorum_at_340m_delegated": treasury_mid,
            "abstain_counts_toward_quorum": True,
            "late_quorum_extension_days": P.ARBITRUM["late_quorum_extension_days"],
        },
        "impact": {
            "attacker_gain": "Core quorum needs only ~160-180M ARB ($18,861,120.00-"
                             "$21,218,760.00) of For/Abstain votes -- about 1.6-1.8% of "
                             "total supply, because only ~3.2-3.6% of supply is delegated "
                             "at all. Abstentions count toward quorum, so an attacker can "
                             "inflate apparent participation without helping the proposal pass.",
            "what_breaks": "Quorum SCALES with delegated supply: delegating more tokens "
                           "to yourself raises the bar. The floor binds below 300M "
                           "delegated; the cap binds above 900M. The 2-day late-quorum "
                           "extension removes the clear-the-bar-while-nobody-is-watching trick.",
            "cheapest_path": "Acquire/delegate the 150,000,000 ARB floor ($17,682,300.00) "
                             "while delegated supply stays below 300M.",
        },
        "evidence_status": {
            "quorum_formula": "MEASURED (Amended Constitution, 1 Dec 2026)",
            "delegated_supply": "SECONDARY-MEASURED (daodigest, 2026; needs on-chain re-read)",
            "turnout_series": "UNTESTABLE in this pack (no reliable series found)",
        },
    }
    check(core_low == 160_000_000, "arbitrum/quorum: 50% of 320M delegated == 160M (inside clamp)")
    check(core_high == 180_000_000, "arbitrum/quorum: 50% of 360M delegated == 180M (inside clamp)")
    check(core_floor_case == 150_000_000, "arbitrum/quorum: 50% of 200M == 100M -> floor 150M binds")
    check(core_cap_case == 450_000_000, "arbitrum/quorum: 50% of 1000M == 500M -> cap 450M binds")
    check(treasury_mid == 136_000_000, "arbitrum/quorum: 40% of 340M delegated == 136M (inside clamp)")
    check(round(cost_usd(150_000_000, "ARB"), 2) == 17_682_300.00, "arbitrum/quorum: floor cost == $17,682,300.00")
    check(low == 320_000_000 and high == 360_000_000,
          "arbitrum/quorum: delegated supply estimate 320-360M ARB (daodigest, secondary)")
    return result


# ---------------------------------------------------------------------------
# (c) Emergency-power abuse
# ---------------------------------------------------------------------------

def emergency_aave() -> dict:
    # Steward compounding, computed from the pinned parameters, not
    # hard-coded: the GHO steward may raise borrow/supply caps by
    # +100% per completed update, and each update takes a 1-day
    # timelock, so the documented cadence is at most one completed
    # update per day. Over 7 days that is 2^7 = 128x.
    gho_daily_factor = 1 + P.AAVE["gho_borrow_supply_cap_per_update_pct"] / 100
    gho_updates_per_day_max = 1  # one completed update per day (1-day timelock)
    gho_days = 7
    gho_7day_multiple = gho_daily_factor ** (gho_updates_per_day_max * gho_days)
    result = {
        "protocol": "aave",
        "attack_class": "emergency",
        "title": "Aave: 4-of-7 pause guardian, 5-of-9 cancel guardian, bounded stewards",
        "preconditions": {
            "protocol_guardian_signers_needed": P.AAVE["protocol_guardian_threshold"],
            "protocol_guardian_signers_total": P.AAVE["protocol_guardian_signers"],
            "governance_guardian_signers_needed": P.AAVE["governance_guardian_threshold"],
            "governance_guardian_signers_total": P.AAVE["governance_guardian_signers"],
            "gho_risk_council_threshold": 2,
            "gho_risk_council_signers": 3,
            "gho_borrow_supply_cap_per_update_pct": P.AAVE["gho_borrow_supply_cap_per_update_pct"],
            "gho_rate_change_per_update_bps": P.AAVE["gho_rate_change_per_update_bps"],
            "gho_steward_timelock_days": P.AAVE["gho_steward_timelock_days"],
            "gho_cap_updates_per_day_max": gho_updates_per_day_max,
            "gho_cap_7day_compound_multiple": gho_7day_multiple,
            "gho_cap_7day_cadence": "one completed update per day (1-day timelock); "
                                    "7 days -> 2^7 = 128x",
            "risk_steward_ltv_change_per_update_pct": P.AAVE["risk_steward_ltv_lt_lb_per_update_pct"],
            "risk_steward_delay_hours": P.AAVE["risk_steward_delay_hours"],
            "freezing_steward_can_unfreeze": False,
            "token_cost_to_abuse_usd": 0.0,
        },
        "impact": {
            "attacker_gain": "4 colluding Protocol Guardian signers can pause markets "
                             "(trading halt, forced liquidations via stale prices); 5 "
                             "Governance Guardian signers can cancel ANY proposal, "
                             "including one removing the guardian; 2-of-3 GHO Risk Council "
                             "signers can raise GHO borrow/supply caps +100% per day and "
                             "move rates +/-500 bps per day, compounding daily.",
            "what_breaks": "Steward bounds are per-update, not cumulative: at one "
                           "completed update per day (1-day timelock), +100%/day "
                           "compounds to 128x in 7 days (2^7). The Freezing "
                           "Steward can freeze but never unfreeze, so a malicious freeze "
                           "needs a full governance vote to undo. Signer identities "
                           "behind nested SAFEs are not publicly verifiable (docs say so).",
            "detection_window": "1-day (L1) / 7-day (L2) timelock after a malicious "
                                "proposal passes; guardian cancellation is the response.",
        },
        "evidence_status": {
            "guardians_and_stewards": "MEASURED (docs, 1 Dec 2026)",
            "signer_independence": "UNTESTABLE (nested SAFEs; identities withheld per docs)",
        },
    }
    check(P.AAVE["protocol_guardian_threshold"] == 4 and P.AAVE["protocol_guardian_signers"] == 7,
          "aave/emergency: protocol guardian is 4-of-7")
    check(P.AAVE["governance_guardian_threshold"] == 5 and P.AAVE["governance_guardian_signers"] == 9,
          "aave/emergency: governance guardian is 5-of-9")
    check(len(P.AAVE["protocol_guardian_signer_addresses"]) == 7,
          "aave/emergency: 7 protocol-guardian signer addresses published")
    check(len(P.AAVE["governance_guardian_signer_addresses"]) == 9,
          "aave/emergency: 9 governance-guardian signer addresses published")
    check(P.AAVE["gho_borrow_supply_cap_per_update_pct"] == 100,
          "aave/emergency: GHO cap bound is +100% per update")
    check(gho_7day_multiple == 128.0,
          "aave/emergency: +100%/day caps compound to 128x in 7 days (2^7, one update/day)")
    return result


def emergency_compound() -> dict:
    result = {
        "protocol": "compound",
        "attack_class": "emergency",
        "title": "Compound: 5-of-9 Community Multisig cancels proposals and pauses markets (demonstrated)",
        "preconditions": {
            "guardian_signers_needed": P.COMPOUND["guardian_threshold"],
            "guardian_signers_total": P.COMPOUND["guardian_signers"],
            # Address prefix as recorded in the research foundation;
            # the full address is not in this pack.
            "community_multisig_prefix": P.COMPOUND["contracts"]["community_multisig"],
            "guardian_expiry_unix": P.COMPOUND["guardian_expiry_unix"],
            "guardian_expiry_date": "2030-02-28",
            "pause_date": P.COMPOUND["pause_date"],
            "pause_hours_min": P.COMPOUND["pause_hours_min"],
            "pause_hours_max": P.COMPOUND["pause_hours_max"],
            "pause_absorbed_accounts": P.COMPOUND["pause_absorbed_accounts"],
            "pause_absorbed_usd": P.COMPOUND["pause_absorbed_usd"],
            "token_cost_to_abuse_usd": 0.0,
        },
        "impact": {
            "attacker_gain": "5 colluding signers can cancel any passed proposal and "
                             "pause supply/borrow on all six Ethereum Comets. "
                             "Demonstrated 29 Oct 2026: supply paused 15-16.5 hours; "
                             "repayments count as supply on Comet, so borrowers could "
                             "not repay while liquidations stayed open -- 6 accounts "
                             "absorbed (~$192,000 of debt).",
            "what_breaks": "The pause that protects suppliers has a quantified cost to "
                           "borrowers. The guardian cannot move funds or execute "
                           "proposals -- only cancel and pause -- but cancellation is "
                           "unbounded in duration (expiry 28 Feb 2030) and the guardian "
                           "can cancel a proposal that would remove it.",
            "detection_window": "2-day timelock + 14-day grace; guardian cancellation is "
                                "the response (used 4x in Oct 2026).",
        },
        "evidence_status": {
            "guardian_threshold_and_expiry": "SECONDARY-MEASURED (Vitrine, block 26,358,191)",
            "pause_impact": "SECONDARY-MEASURED (Vitrine + Gauntlet forum post)",
        },
    }
    check(P.COMPOUND["guardian_expiry_unix"] == 1_898_467_200,
          "compound/emergency: guardian expiry == 1,898,467,200 (28 Feb 2030)")
    check(P.COMPOUND["pause_absorbed_accounts"] == 6,
          "compound/emergency: 6 accounts absorbed in the 29 Oct 2026 pause")
    check(P.COMPOUND["pause_absorbed_usd"] == 192_000,
          "compound/emergency: ~$192,000 absorbed (148.9k + 43.0k + 0.2k)")
    return result


def emergency_arbitrum() -> dict:
    result = {
        "protocol": "arbitrum",
        "attack_class": "emergency",
        "title": "Arbitrum: 9-of-12 Security Council can execute any upgrade with zero delay",
        "preconditions": {
            "security_council_members": P.ARBITRUM["security_council_members"],
            "emergency_signers_needed": P.ARBITRUM["security_council_emergency_threshold"],
            "emergency_delay_days": 0,
            "non_emergency_signers_needed": P.ARBITRUM["security_council_non_emergency_threshold"],
            "non_emergency_delay_days": P.ARBITRUM["security_council_non_emergency_delay_days"],
            "members_can_remove_member_without_vote": 9,
            "transparency_report_required_after_emergency": P.ARBITRUM["transparency_report_required_after_emergency"],
            "security_council_curtailable_by": P.ARBITRUM["security_council_curtailable_by"],
            "token_cost_to_abuse_usd": 0.0,
        },
        "impact": {
            "attacker_gain": "9 colluding Council members can execute ANY software upgrade "
                             "with no delay and no vote, remove a dissenting Council "
                             "member with 9 signatures and no vote, and (per secondary "
                             "source-code audit, unverified) rewrite the treasury contract "
                             "via the UpgradeExecutor despite having no direct "
                             "treasury-timelock power.",
            "what_breaks": "Emergency power is indefinite until the DAO removes it by "
                           "Constitutional AIP (>=42 days). The only required check is "
                           "a transparency report AFTER the fact. The L1 Security "
                           "Council retains CANCELLER_ROLE on the L1 Timelock with no "
                           "DAO veto at that stage (secondary, needs re-verification).",
            "detection_window": "Zero window for emergency actions; 8d L2 + L1 finality + "
                                "3d L1 timelock for DAO proposals.",
        },
        "evidence_status": {
            "council_thresholds": "MEASURED (Amended Constitution, 1 Dec 2026)",
            "treasury_rewrite_and_l1_canceller": "SECONDARY (source-code audit, Apr 2026; needs re-verification)",
            "emergency_uses_2026": "SECONDARY (three uses Apr-Oct 2026; transparency reports not cited)",
        },
    }
    check(P.ARBITRUM["security_council_members"] == 12,
          "arbitrum/emergency: Security Council has 12 members")
    check(P.ARBITRUM["security_council_emergency_threshold"] == 9,
          "arbitrum/emergency: emergency actions need 9-of-12")
    check(P.ARBITRUM["security_council_non_emergency_delay_days"] == 18,
          "arbitrum/emergency: non-emergency actions delayed >=18 days")
    check(P.ARBITRUM["transparency_report_required_after_emergency"] is True,
          "arbitrum/emergency: transparency report required after emergency actions (Constitution)")
    check(P.ARBITRUM["security_council_curtailable_by"] == "Constitutional AIP",
          "arbitrum/emergency: DAO can curtail/eliminate the Council by Constitutional AIP")
    return result


# ---------------------------------------------------------------------------
# (d) Amendment activation (changing the rules themselves)
# ---------------------------------------------------------------------------

def amendment_aave() -> dict:
    precedent_cost = cost_usd(P.AAVE["l2_quorum_2022_precedent"], "AAVE")
    result = {
        "protocol": "aave",
        "attack_class": "amendment",
        "title": "Aave: rule changes need Level 2 (10-day vote, 7-day timelock); current L2 quorum UNVERIFIED",
        "preconditions": {
            "path": "Level 2 proposal (Long Executor)",
            "voting_days": P.AAVE["l2_voting_days"],
            "timelock_days": P.AAVE["l2_timelock_days"],
            "min_days": (P.AAVE["l1_voting_delay_days"]
                         + P.AAVE["l2_voting_days"]
                         + P.AAVE["l2_timelock_days"]),
            "current_l2_quorum_tokens": P.AAVE["l2_quorum"],
            "l2_quorum_2022_precedent_tokens": P.AAVE["l2_quorum_2022_precedent"],
            "l2_quorum_2022_precedent_cost_usd": round(precedent_cost, 2),
            "snapshot_controller": P.AAVE["snapshot_controller"],
        },
        "impact": {
            "attacker_gain": "An attacker clearing the Level 2 bar can change the "
                             "governance contracts, executors, timelocks, and token "
                             "contracts themselves. On the 2022 precedent (3,200,000 "
                             "AAVE quorum, $313,184,000.00 at the pinned price) the bar "
                             "is ~10x the Level 1 quorum -- but the CURRENT bar is not "
                             "published, so the real cost is unknown.",
            "what_breaks": "The amendment bar itself is not publicly verifiable: docs "
                           "state only 'higher quorum and vote differential'. The "
                           "Snapshot controller (Aave Labs, contingency) can change "
                           "off-chain gates without an on-chain vote.",
            "cheapest_path": "No cheap path: L1 proposals cannot change L2 rules; the "
                             "attacker must clear the (unpublished) L2 bar.",
        },
        "evidence_status": {
            "l2_path": "MEASURED (docs, 1 Dec 2026)",
            "current_l2_quorum": "UNTESTABLE from docs (not stated)",
            "l2_quorum_2022": "HISTORICAL (forum, proposal 106, 2022)",
        },
    }
    check(result["preconditions"]["min_days"] == 18, "aave/amendment: L2 path 1+10+7 == 18 days minimum")
    check(P.AAVE["l2_quorum"] is None, "aave/amendment: current L2 quorum honestly None (UNVERIFIED)")
    check(round(precedent_cost, 2) == 313_184_000.00, "aave/amendment: 2022 precedent cost == $313,184,000.00")
    return result


def amendment_compound() -> dict:
    quorum_cost = cost_usd(P.COMPOUND["quorum"], "COMP")
    result = {
        "protocol": "compound",
        "attack_class": "amendment",
        "title": "Compound: rule changes cost the same low bar as any proposal -- but the guardian can cancel them",
        "preconditions": {
            "path": "Normal proposal (same as any other)",
            "tokens_to_propose": P.COMPOUND["proposal_threshold"],
            "votes_to_pass": P.COMPOUND["quorum"],
            "rule_change_cost_usd": round(quorum_cost, 2),
            "min_days": (P.COMPOUND["voting_delay_days"]
                         + P.COMPOUND["voting_days"]
                         + P.COMPOUND["timelock_delay_days"]),
            "guardian_can_cancel_rule_change": True,
            "guardian_expiry_unix": P.COMPOUND["guardian_expiry_unix"],
            "proposer_whitelist_added": P.COMPOUND["proposer_whitelist_added"],
            "certora_finding_i01": P.COMPOUND["certora_finding_i01"],
            "prop_619_cancelled_utc": P.COMPOUND["prop_619_cancelled_utc"],
            "guardian_cancellations_in_24_days": P.COMPOUND["guardian_cancellations_in_24_days"],
        },
        "impact": {
            "attacker_gain": "400,000 COMP for-votes ($7,388,000.00) passes ANY rule "
                             "change, including removing the guardian -- the cheapest "
                             "rule-change attack of the three protocols. BUT the guardian "
                             "can cancel that very proposal, as demonstrated by proposal "
                             "619 (which would have ended the cancel power and was "
                             "cancelled 31 Oct 2026). The attack must therefore ALSO "
                             "capture or neutralise 5-of-9 multisig signers.",
            "what_breaks": "Self-amendment is guarded by the very power it would remove: "
                           "a circular veto. After guardian expiry (28 Feb 2030) only "
                           "proposals to resubmit a guardian are allowed (per the "
                           "Certora-audited Oct 2025 upgrade).",
            "cheapest_path": "400,000 COMP + 5-of-9 guardian capture, or wait for "
                             "guardian expiry mechanics to change the proposer set.",
        },
        "evidence_status": {
            "thresholds": "SECONDARY-MEASURED (Vitrine on-chain reads, block 26,358,191; Compound docs URL now 404)",
            "guardian_cancel_of_619": "SECONDARY-MEASURED (Vitrine vote logs + cancellation notice)",
            "whitelist_and_expiry": "SECONDARY-MEASURED (Certora audit, Oct 2025)",
        },
    }
    check(round(quorum_cost, 2) == 7_388_000.00, "compound/amendment: rule-change cost == $7,388,000.00")
    check(result["preconditions"]["min_days"] == 7, "compound/amendment: path 2+3+2 == 7 days")
    check(P.COMPOUND["prop_619_for"] > P.COMPOUND["prop_619_against"],
          "compound/amendment: 619 won the vote (1,908,209 vs 1,092,085) yet was cancelled")
    check(P.COMPOUND["certora_finding_i01"] == "guardian can add one proposer more than intended (acknowledged/fixed)",
          "compound/amendment: Certora finding I-01 recorded (guardian can add one proposer more than intended)")
    check(P.COMPOUND["guardian_cancellations_in_24_days"] == 4,
          "compound/amendment: 4 guardian cancellations in 24 days (612, 613, 618, 619)")
    return result


def amendment_arbitrum() -> dict:
    floor_cost = cost_usd(P.ARBITRUM["core_quorum_floor"], "ARB")
    result = {
        "protocol": "arbitrum",
        "attack_class": "amendment",
        "title": "Arbitrum: rule changes need a Constitutional AIP (>=42 days, 150M ARB floor)",
        "preconditions": {
            "path": "Constitutional AIP (Phases 0-7)",
            "tokens_to_propose": P.ARBITRUM["proposal_threshold"],
            "votes_to_pass_floor": P.ARBITRUM["core_quorum_floor"],
            "rule_change_floor_cost_usd": round(floor_cost, 2),
            "min_days": P.ARBITRUM["min_days_constitutional"],
            "security_council_can_be_curtailed_by": "Constitutional AIP",
            "sc_self_removal_signatures": 9,
        },
        "impact": {
            "attacker_gain": "150,000,000 ARB floor ($17,682,300.00) plus surviving a "
                             ">=42-day public path changes the Constitution, the AIP "
                             "process itself, or the Security Council's powers -- or "
                             "eliminates the Council entirely. The alternative is "
                             "capturing 9-of-12 Council signers for immediate effect "
                             "with zero token cost.",
            "what_breaks": "The Council can remove its own members (9 signatures, no "
                           "vote) -- a self-perpetuation vector. The L1 Voting Recovery "
                           "System (proposed Oct 2026, not enacted) would add a "
                           "last-resort L1 path if L2 governance and the Council fail "
                           "simultaneously; its status is UNVERIFIED.",
            "cheapest_path": "150M ARB floor + 42 days, OR 9-of-12 Council capture.",
        },
        "evidence_status": {
            "constitutional_path": "MEASURED (Amended Constitution, 1 Dec 2026)",
            "sc_self_removal": "MEASURED (Amended Constitution, 1 Dec 2026)",
            "l1_recovery_system": "UNTESTABLE (proposed, not enacted; forum thread unverified)",
        },
    }
    check(round(floor_cost, 2) == 17_682_300.00, "arbitrum/amendment: floor cost == $17,682,300.00")
    check(P.ARBITRUM["min_days_constitutional"] == 42, "arbitrum/amendment: constitutional path >= 42 days")
    return result


SCENARIOS = [
    censorship_aave, censorship_compound, censorship_arbitrum,
    quorum_aave, quorum_compound, quorum_arbitrum,
    emergency_aave, emergency_compound, emergency_arbitrum,
    amendment_aave, amendment_compound, amendment_arbitrum,
]


def run_all() -> tuple[list[dict], list[str]]:
    """Run all 12 scenarios; return (results, failures)."""
    global FAILURES
    FAILURES = []
    results = []
    print("=== governance attack-surface simulations ===")
    print(f"protocols: aave, compound, arbitrum")
    print(f"attack classes: censorship, quorum, emergency, amendment")
    print(f"spot prices pinned: {P.PRICE_SOURCE} at {P.PRICE_DATE}")
    print(f"  AAVE ${P.PRICES['AAVE']}  COMP ${P.PRICES['COMP']}  ARB ${P.PRICES['ARB']}")
    print("cost model: spot-price multiplication only; NO slippage, borrow cost,")
    print("  market impact, gas, or bribes. Figures are LOWER BOUNDS on acquisition cost.")
    print("")
    for fn in SCENARIOS:
        print(f"--- {fn.__name__} ---")
        results.append(fn())
        print("")
    # Coverage invariant: all 4 classes x all 3 protocols.
    covered = {(r["protocol"], r["attack_class"]) for r in results}
    expected = {(p, c) for p in ("aave", "compound", "arbitrum")
                for c in ("censorship", "quorum", "emergency", "amendment")}
    check(covered == expected, "coverage: all 4 attack classes x all 3 protocols present (12 scenarios)")
    check(len(results) == 12, "coverage: exactly 12 scenario results")
    return results, FAILURES
