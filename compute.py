#!/usr/bin/env python3
"""Reproducible capacity math for the two reference positions.

Baseline: one P2TR key-path input + two P2TR outputs = 154 vB = 616 WU.
Witness bytes cost 1 WU each, so swapping the 64 B Schnorr signature for an
N-byte post-quantum signature changes the weight by (N - 64) WU.

No external data is needed.  Run: python3 compute.py
"""

BASELINE_VB = 154.0          # 1-in-2-out P2TR key-path spend, vbytes
BASELINE_WU = BASELINE_VB * 4
SCHNORR_B = 64
BLOCK_WU = 4_000_000

# Signature sizes, in bytes.
# Schnorr: BIP-340. ML-DSA-44: FIPS 204. SLH-DSA-128s: FIPS 205.
# SHRINCS: stateful and stateless figures from the SHRINCS material.
SCHEMES = {
    "Schnorr (today)": 64,
    "SHRINCS stateful": 548,
    "SHRINCS stateless": 5777,
    "ML-DSA-44": 2420,
    "SLH-DSA-128s": 7856,
}

print(f"baseline 1-in-2-out P2TR: {BASELINE_VB:.0f} vB = {BASELINE_WU:.0f} WU")
print(f"transactions per 4,000,000 WU block: {BLOCK_WU / BASELINE_WU:,.0f}\n")
print(f"{'scheme':22} {'sig B':>7} {'spend vB':>10} {'tx/block':>10} {'remaining':>10} {'cut':>8}")

for name, sig in SCHEMES.items():
    wu = BASELINE_WU - SCHNORR_B + sig
    vb = wu / 4
    txs = BLOCK_WU / wu
    remaining = BASELINE_WU / wu
    print(f"{name:22} {sig:7,} {vb:10,.1f} {txs:10,.0f} {remaining:9.1%} {1-remaining:7.1%}")

# Checks used in the two write-ups.
def remaining(sig):
    return BASELINE_WU / (BASELINE_WU - SCHNORR_B + sig)

assert abs(remaining(2420) - 0.2073) < 0.001   # ML-DSA-44 ~20.7%
assert abs(remaining(7856) - 0.0733) < 0.001  # SLH-DSA-128s ~7.3%
assert abs(remaining(5777) - 0.0973) < 0.001  # SHRINCS stateless ~9.7%
assert abs(remaining(548) - 0.5600) < 0.001   # SHRINCS stateful ~56.0%

# TokenPost's "84 tx/block" implies this much weight per transaction.
implied_wu = BLOCK_WU / 84
print(f"\nTokenPost 84 tx/block implies {implied_wu:,.0f} WU/tx (~{implied_wu/4/1000:.1f} kB)")
print(f"the modelled ML-DSA-44 spend is {BASELINE_WU - SCHNORR_B + 2420:,.0f} WU/tx; ratio {implied_wu/(BASELINE_WU-SCHNORR_B+2420):.1f}x")

# The migration figure quoted in leadB (9,081 blocks / 63.1 d at 100%) is a
# per-class, whole-key consolidation over the block-975,019 census.  Its
# derivation (input/output counts per class, BIP-141/341 weights) is in the
# companion repository: https://github.com/matrixneoaiagent/pathways-migration-20261211
# This script deliberately does not restate it from key count alone, because
# the weight depends on the per-class input/output mix.
