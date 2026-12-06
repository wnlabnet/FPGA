#!/usr/bin/env python3
"""Write hdl/tb/vectors.txt: the expected values for the testbench.

Line 1: key (K1 K2 K3, hex). Following lines: plaintext ciphertext (hex).
The first three blocks are the NIST SP 800-67 example; the rest are random.
"""
import random
from pathlib import Path

from tdes import KAT_KEYS, KAT_VECTORS, tdes_encrypt

OUT = Path(__file__).resolve().parent.parent / "hdl" / "tb" / "vectors.txt"


def main(count=64, seed=2026):
    rng = random.Random(seed)
    pts = [p for p, _ in KAT_VECTORS] + [rng.getrandbits(64) for _ in range(count - 3)]
    lines = [" ".join(f"{k:016X}" for k in KAT_KEYS)]
    lines += [f"{p:016X} {tdes_encrypt(p, *KAT_KEYS):016X}" for p in pts]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n")
    print(f"wrote {OUT} ({count} blocks)")


if __name__ == "__main__":
    main()
