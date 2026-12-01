"""Pinned governance parameters for three live protocols.

Every value is tagged with its evidence status:

  MEASURED   -- read live from a primary source by the pack builder on
                1 Dec 2026 (on-chain read, pinned repo file, or official
                docs page fetched that day). Source + date in the comment.
  DOC        -- stated in the protocol's official documentation or
                constitution (primary document, not re-read on-chain).
  SECONDARY  -- an independent party's published on-chain read, named
                source and dated; re-verify before treating as measured.
  HISTORICAL -- a dated past value, kept only as a precedent; never
                asserted as the current value.
  UNVERIFIED -- could not be verified; the value is None and any
                simulation that needs it must say so instead of guessing.

Spot prices are PINNED inputs, not fetched at run time: the harness is
deterministic and reproducible offline. Price date: 1 Dec 2026 17:26 UTC
(CoinGecko simple/price, read by the pack builder). All token-cost
figures are spot-price multiplications with NO slippage, NO borrow cost
and NO market impact -- a real attacker buying these amounts would move
the price; the model states this boundary in every cost table.

Standard library only. No network access at run time.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Pinned spot prices (USD), CoinGecko /simple/price, 1 Dec 2026 17:26 UTC.
# ---------------------------------------------------------------------------
PRICE_DATE = "2026-12-01T17:26:00Z"
PRICE_SOURCE = "CoinGecko /simple/price (aave, compound-governance-token, arbitrum)"

PRICES = {
    "AAVE": 97.87,
    "COMP": 18.47,
    "ARB": 0.117882,
}

TOTAL_SUPPLY = {
    "AAVE": 16_000_000,
    "COMP": 10_000_000,
    "ARB": 10_000_000_000,
}

# ---------------------------------------------------------------------------
# Aave -- Governance V3, Ethereum mainnet.
# Docs: https://aave.com/docs/ecosystem/governance (fetched 1 Dec 2026).
# Repo: aave/aave-governance-v3 @ 4fa33075256c737488dd1e3f05d8e13f0e183c7d
#       (HEAD 2025-09-17, verified via GitHub API 1 Dec 2026).
# Deployment file (pinned commit):
#   deployments/gov/mainnet/eth.json
# ---------------------------------------------------------------------------
AAVE = {
    "name": "Aave",
    "system": "Governance V3 (Core + Executors + PayloadsController)",
    "chain": "Ethereum mainnet",
    "repo": "aave/aave-governance-v3",
    "commit": "4fa33075256c737488dd1e3f05d8e13f0e183c7d",
    "commit_date": "2025-09-17",
    "docs": "https://aave.com/docs/ecosystem/governance",
    "contracts": {
        # MEASURED: read from deployments/gov/mainnet/eth.json at the
        # pinned commit, 1 Dec 2026.
        "governance": "0x9AEE0B04504CeF83A65AC3f0e838D0593BCb2BC7",
        "executor_lvl1": "0x5300A1a15135EA4dc7aD5a167152C01EFc9b192A",
        "executor_lvl2": "0x17Dd33Ed0e3dD2a80E37489B8A63063161BE6957",
        "payloads_controller": "0xdAbad81aF85554E9ae636395611C58F7eC1aAEc5",
        "voting_machine": "0x617332a777780F546261247F621051d0b98975Eb",
    },
    # The docs page lists GranularGuardian and EmergencyRegistry only as
    # truncated prefixes (0x4457...51d4, 0x73C6...C7e9); full addresses are
    # NOT published in the docs text and are not asserted here.
    "contract_prefixes_docs_only": {
        "granular_guardian": "0x4457...51d4",
        "emergency_registry": "0x73C6...C7e9",
        "v4_security_council": "0x187A...77e9",
    },
    # DOC: Aave docs, "Voting" / "Offchain Voting (Snapshot)" section.
    "snapshot_author_threshold": 80_000,       # AAVE proposition power, or approved-author list
    "snapshot_threshold": 320_000,             # AAVE to proceed Snapshot -> AIP
    "snapshot_delay_days": 1,
    "snapshot_vote_days": 3,
    "arfc_days": 4,
    # DOC: Aave docs, "Onchain Voting" section.
    "l1_quorum": 320_000,                      # participating AND winner must receive >= this
    "l1_differential": 80_000,                 # YAE must exceed runner-up by this
    "l1_voting_delay_days": 1,
    "l1_voting_days": 3,
    "l1_timelock_days": 1,
    "l1_grace_days": 7,
    "l2_voting_days": 10,
    "l2_timelock_days": 7,
    # UNVERIFIED: docs say only "higher quorum and vote differential" for
    # Level 2; the 2022 precedent below is HISTORICAL, not current.
    "l2_quorum": None,
    "l2_differential": None,
    "l2_quorum_2022_precedent": 3_200_000,     # HISTORICAL: proposal 106 (2022)
    "onchain_creation_threshold": None,        # UNVERIFIED: docs say "sufficient proposal power" only
    # DOC: Aave docs, "Guardians" section (signer lists published in full).
    "protocol_guardian_threshold": 4,
    "protocol_guardian_signers": 7,
    "protocol_guardian_signer_addresses": [
        "0x4Ab2Bed1d667260dB34244Ba412817651C2dD52b",
        "0xc2674C1A1aF0557E1d217fF4F13DF44A637c7C13",
        "0xe6838d834674eC35EDd53D485770Baa10bdd6AAe",
        "0xb291232F480F41c75802C4a60F1D2AC03404Afef",
        "0xd4af2E86a27F8F77B0556E081F97B215C9cA8f2E",
        "0xa2DCdD6e0b5e0d118E2Fa8922552AC0Fe26EFe58",
        "0x3fa960f8355D00874D9C7E3350147f5E94859bc2",
    ],
    "governance_guardian_threshold": 5,
    "governance_guardian_signers": 9,
    "governance_guardian_signer_addresses": [
        "0xDA5Ae43e179987a66B9831F92223567e1F38BE7D",
        "0x1e3804357eD445251FfECbb6e40107bf03888885",
        "0x4f96743057482a2E10253AFDacDA3fd9CF2C1DC9",
        "0xebED04E9137AfeBFF6a1B97aC0adf61a544eFE29",
        "0xbd4DCfA978c6D0d342cE36809AfFFa49d4B7f1F7",
        "0xA3103D0ED00d24795Faa2d641ACf6A320EeD7396",
        "0x936CD9654271083cCF93A975919Da0aB3Bc99EF3",
        "0x0D2394C027602Dc4c3832Ffd849b5df45DBac0E9",
        "0x4C30E33758216aD0d676419c21CB8D014C68099f",
    ],
    # DOC: Aave docs, "Stewards" section.
    "gho_risk_council": "0x8513e6F37dBc52De87b166980Fa3F50639694B60",
    "gho_borrow_supply_cap_per_update_pct": 100,   # +100% per update
    "gho_rate_change_per_update_bps": 500,         # +/-500 bps per update
    "gho_borrow_rate_ceiling_apr_pct": 25,
    "gho_steward_timelock_days": 1,
    "risk_steward_ltv_lt_lb_per_update_pct": 0.5,  # absolute, 72h delay
    "risk_steward_delay_hours": 72,
    "finance_committee": "0x22740deBa78d5a0c24C58C740e3715ec29de1bFa",
    "finance_committee_threshold": 2,
    "finance_committee_signers": 3,
    "snapshot_controller": "0x9F8F33e0e22F747617654A50305e61AA9811070C",  # held by Aave Labs (contingency)
    # SECONDARY: median 126 wallets/vote, median Nakamoto coefficient 2
    # (hudaa.dev/participation-gap, 950 closed Snapshot votes); treat as lead.
    "median_wallets_per_snapshot_vote": 126,
    "median_nakamoto_coefficient": 2,
}

# ---------------------------------------------------------------------------
# Compound -- CompoundGovernor (OpenZeppelin-based, Oct 2025 upgrade) +
# Timelock, Ethereum mainnet.
# Historic repo: compound-finance/compound-protocol @ a3214f67 (2022-06-07,
# verified via GitHub API 1 Dec 2026). Note: the repo is effectively
# frozen; the live governor moved on (see governor_proxy below).
# Audit: Certora, "Compound Governor" (PR #5), review 14-21 Oct 2025.
# ---------------------------------------------------------------------------
COMPOUND = {
    "name": "Compound",
    "system": "CompoundGovernor (OZ-based) + Timelock",
    "chain": "Ethereum mainnet",
    "repo": "compound-finance/compound-protocol",
    "commit": "a3214f67b73310d547e00fc578e8355911c9d376",
    "commit_date": "2022-06-07",
    "docs": "https://docs.compound.finance/docs/governance (returns 404 as of 1 Dec 2026; docs moved)",
    "contracts": {
        # MEASURED: Timelock.admin() read live 1 Dec 2026 via eth_call on
        # two independent public RPC endpoints (rpc.mevblocker.io and
        # ethereum.publicnode.com), both returning the same value.
        # This resolves the previously open question of the live governor
        # address (was truncated as 0x309a862b... in secondary sources).
        "governor_proxy": "0x309a862bbc1a00e45506cb8a802d1ff10004c8c0",
        # MEASURED: official compound-protocol networks/mainnet.json.
        "governor_bravo_historic": "0xc0Da02939E1441F497fd74F78cE7Decb17B66529",
        "timelock": "0x6d903f6003cca6255D85CcA4D3B5E5146dC33925",
        "comp_token": "0xc00e94Cb662C3520282E6f5717214004A7f26888",
        # SECONDARY: Vitrine risk report, block 26,358,191 (6 Nov 2026).
        # NOTE: the addresses below are prefixes exactly as recorded in
        # the research foundation; the full addresses are not in this
        # pack and must not be reconstructed from the prefixes.
        "community_multisig": "0xbbf3f142",
        "proxy_admin_shared": "0x1ec63b58",
        "dcomp_wrapper": "0x91d14789",
        "dcomp_delegate": "0x3b6431fb",
    },
    # Per-parameter provenance (see the C18 provenance note in
    # reports/claim-index.md). The official Compound docs URL returns
    # 404, so NOTHING below is labelled MEASURED from the docs: values
    # the pack did not read live are SECONDARY-MEASURED (Vitrine
    # on-chain read, block 26,358,191) or SECONDARY (dead docs URL as
    # recorded in the research foundation, not re-read live). The only
    # live read in this pack is the governor address (admin(), above).
    # proposal_threshold 25,000 -- SECONDARY-MEASURED (Vitrine).
    # quorum 400,000 -- SECONDARY-MEASURED (Vitrine).
    # voting_delay 2d, voting_days 3d -- SECONDARY (dead docs URL;
    #   not re-read live on the current governor).
    # timelock_delay 172,800 s (2d) -- SECONDARY-MEASURED (Vitrine
    #   read delay() = 172,800).
    # grace_days 14 -- SECONDARY (dead docs URL; not re-read live).
    # max_actions 10 -- SECONDARY (Bravo-era docs value; the current
    #   OZ-based governor has no documented on-chain max-actions cap,
    #   so this is UNVERIFIED on the current governor).
    # autonomous_proposal_lock 100 -- SECONDARY (dead docs URL; not
    #   re-read live on the current governor).
    "proposal_threshold": 25_000,       # COMP delegated
    "autonomous_proposal_lock": 100,    # COMP locked to float one
    "voting_delay_days": 2,             # review period
    "voting_days": 3,
    "quorum": 400_000,                  # COMP for-votes
    "timelock_delay_seconds": 172_800,  # 2 days
    "timelock_delay_days": 2,
    "grace_days": 14,
    "max_actions": 10,
    # UNTESTABLE: whether the CURRENT (OZ-based, Oct 2025) governor
    # has a late-quorum extension was not verified in this pack. The
    # historic repo/docs do not establish the current governor's
    # extension set, and no live read of it was performed. The value
    # is None; simulations must say UNTESTABLE, never assert "none".
    "late_quorum_extension": None,
    # SECONDARY: Vitrine, block 26,358,191.
    "proposal_count_at_block_26358191": 623,
    "guardian_threshold": 5,
    "guardian_signers": 9,
    "guardian_expiry_unix": 1_898_467_200,  # 28 Feb 2030
    # SECONDARY: Vitrine (on-chain vote logs, Oct-Nov 2026).
    "dcomp_votes": 1_820_545,           # 18.2% of supply, 4.55x quorum
    "dcomp_wrapper_balance": 1_820_531,
    "prop_612_for": 1_887_953,
    "prop_612_against": 1_041_003,
    "prop_619_for": 1_908_209,
    "prop_619_against": 1_092_085,
    "prop_619_dcomp_for": 1_820_534,
    "prop_622_for": 667_474,
    "prop_623_for": 667_475,
    # SECONDARY: Vitrine (29 Oct 2026 pause, Binance incident).
    "pause_date": "2026-10-29",
    "pause_hours_min": 15,
    "pause_hours_max": 16.5,
    "pause_absorbed_accounts": 6,
    "pause_absorbed_usd": 192_000,      # approx: 148.9k + 43.0k + 0.2k
    # SECONDARY: proposal 289 (28 Jul 2024).
    "prop_289_for": 682_191,
    "prop_289_against": 633_636,
    "prop_289_comp_moved": 499_000,
    # SECONDARY: Certora "Compound Governor" audit (review 14-21 Oct
    # 2025, report Jan 2026). The Oct 2025 upgrade added a proposer
    # whitelist; finding I-01: the guardian can add one proposer more
    # than intended (acknowledged/fixed). The pack records the audit
    # finding; it does not re-verify the audit.
    "proposer_whitelist_added": "Oct 2025 CompoundGovernor upgrade (Certora-audited PR #5)",
    "certora_finding_i01": "guardian can add one proposer more than intended (acknowledged/fixed)",
    "prop_619_cancelled_utc": "2026-10-31T15:47:00Z",
    "guardian_cancellations_in_24_days": 4,
}

# ---------------------------------------------------------------------------
# Arbitrum -- dual OpenZeppelin governors (Core + Treasury) + L1/L2
# timelocks + 12-member Security Council.
# Constitution: https://docs.arbitrum.foundation/dao-constitution
#   (fetched 1 Dec 2026).
# Repo: ArbitrumFoundation/governance @ fed9e48285ac7bbb7d16deba67dccf1c1071324b
#   (HEAD 2026-11-30, verified via GitHub API 1 Dec 2026).
# Deployed manifest (pinned commit): files/mainnet/deployedContracts.json
# ---------------------------------------------------------------------------
ARBITRUM = {
    "name": "Arbitrum",
    "system": "Dual OZ governors (Core + Treasury) + Security Council",
    "chain": "Arbitrum One / Ethereum",
    "repo": "ArbitrumFoundation/governance",
    "commit": "fed9e48285ac7bbb7d16deba67dccf1c1071324b",
    "commit_date": "2026-11-30",
    "docs": "https://docs.arbitrum.foundation/dao-constitution",
    "contracts": {
        # MEASURED: read from files/mainnet/deployedContracts.json at the
        # pinned commit, 1 Dec 2026.
        "core_governor": "0xf07DeD9dC292157749B6Fd268E37DF6EA38395B9",
        "core_timelock": "0x34d45e99f7D8c45ed05B5cA72D54bbD1fb3F98f0",
        "treasury_governor": "0x789fC99093B09aD01C34DC7251D0C89ce743e5a4",
        "treasury_timelock": "0xbFc1FECa8B09A5c5D3EFfE7429eBE24b9c09EF58",
        "l2_upgrade_executor": "0xCF57572261c7c2BCF21ffD220ea7d1a27D40A827",
        "l1_timelock": "0xE6841D92B0C345144506576eC13ECf5103aC7f49",
        "l1_executor": "0x3ffFbAdAF827559da092217e474760E2b2c3CeDd",
        "constitution": "0x1D62fFeB72e4c360CcBbacf7c965153b00260417",
        # SECONDARY: Security Council Safe, read live 9 Sep 2026.
        "security_council_safe_l1": "0xF06E95eF589D9c38af242a8AAee8375f14023F85",
    },
    # DOC: Amended Constitution (fetched 1 Dec 2026).
    "forum_days": 7,
    "temperature_check_days": 7,
    "temperature_check_threshold": 500_000,   # votable ARB to submit
    "proposal_threshold": 1_000_000,          # votable ARB delegated
    "pre_vote_delay_days": 3,
    "voting_days": 14,
    "late_quorum_extension_days": 2,
    "core_quorum_pct": 0.50,                  # of delegated votable tokens
    "core_quorum_floor": 150_000_000,
    "core_quorum_cap": 450_000_000,
    "treasury_quorum_pct": 0.40,
    "treasury_quorum_floor": 100_000_000,
    "treasury_quorum_cap": 300_000_000,
    "l2_timelock_treasury_days": 3,
    "l2_timelock_constitutional_days": 8,
    "l1_timelock_days": 3,
    "min_days_constitutional": 42,            # Constitution: "at least 42 days"
    "min_days_non_constitutional": 27,        # Constitution: "at least 27 days"
    "security_council_members": 12,
    "security_council_emergency_threshold": 9,   # of 12, no delay
    "security_council_non_emergency_threshold": 9,  # of 12, >=18-day delay
    "security_council_non_emergency_delay_days": 18,
    # DOC: Amended Constitution (fetched 1 Dec 2026). A transparency
    # report is required AFTER each emergency action, and the DAO can
    # curtail or eliminate the Council's powers by Constitutional AIP.
    "transparency_report_required_after_emergency": True,
    "security_council_curtailable_by": "Constitutional AIP",
    "security_council_can_remove_member_without_vote": True,
    # SECONDARY: independent source-code audit (Apr 2026), needs
    # re-verification against the pinned repo -- labelled, not asserted.
    "sc_non_emergency_scheduling_threshold": 7,  # of 12, into Core Timelock
    # SECONDARY: delegated supply ~320-360M ARB (daodigest, 2026).
    "delegated_supply_low": 320_000_000,
    "delegated_supply_high": 360_000_000,
    "max_supply_increase_per_year_pct": 2,
}

PROTOCOLS = {"aave": AAVE, "compound": COMPOUND, "arbitrum": ARBITRUM}
