#!/usr/bin/env python3
"""Triple DES (EDE, ECB) reference model and cycle-level models of the cores.

This file is the single source of truth for every value that appears in the
figures and in the text (round values, test vectors, timing charts).

Bit numbering follows FIPS 46-3: bit 1 is the most significant bit.

The 48 rounds of EDE are written as one sequence of Feistel rounds:
    (L, R) -> (R, L xor f(R, k))        (ordinary round)
    (L, R) -> (L xor f(R, k), R)        (rounds 16, 32 and 48: no swap)
Between the DES stages the final permutation FP and the next initial
permutation IP cancel (FP = IP^-1), so only one IP at the input and one FP at
the output remain.
"""

# ---------------------------------------------------------------- tables
IP = [58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
      62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
      57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
      61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7]
FP = [IP.index(i) + 1 for i in range(1, 65)]

E = [32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9, 8, 9, 10, 11,
     12, 13, 12, 13, 14, 15, 16, 17, 16, 17, 18, 19, 20, 21, 20, 21,
     22, 23, 24, 25, 24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1]

P = [16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
     2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25]

PC1 = [57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18,
       10, 2, 59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36,
       63, 55, 47, 39, 31, 23, 15, 7, 62, 54, 46, 38, 30, 22,
       14, 6, 61, 53, 45, 37, 29, 21, 13, 5, 28, 20, 12, 4]

PC2 = [14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10,
       23, 19, 12, 4, 26, 8, 16, 7, 27, 20, 13, 2,
       41, 52, 31, 37, 47, 55, 30, 40, 51, 45, 33, 48,
       44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32]

SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

SBOX = [
    [[14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
     [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
     [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
     [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]],
    [[15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
     [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
     [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
     [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]],
    [[10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
     [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
     [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
     [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]],
    [[7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
     [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
     [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
     [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]],
    [[2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
     [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
     [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
     [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]],
    [[12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
     [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
     [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
     [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13]],
    [[4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
     [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
     [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
     [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]],
    [[13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
     [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
     [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
     [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]],
]


# ---------------------------------------------------------------- DES
def permute(value, table, in_width):
    out = 0
    for pos in table:
        out = (out << 1) | ((value >> (in_width - pos)) & 1)
    return out


def rotl28(v, n):
    return ((v << n) | (v >> (28 - n))) & 0x0FFFFFFF


def des_subkeys(key64):
    """16 subkeys (48 bit) for encryption, in round order."""
    cd = permute(key64, PC1, 64)
    c, d = cd >> 28, cd & 0x0FFFFFFF
    keys = []
    for s in SHIFTS:
        c, d = rotl28(c, s), rotl28(d, s)
        keys.append(permute((c << 28) | d, PC2, 56))
    return keys


def sbox_lookup(box, six):
    row = ((six >> 4) & 0b10) | (six & 1)
    col = (six >> 1) & 0xF
    return SBOX[box][row][col]


def feistel_f(r32, k48):
    x = permute(r32, E, 32) ^ k48
    out = 0
    for box in range(8):
        six = (x >> (42 - 6 * box)) & 0x3F
        out = (out << 4) | sbox_lookup(box, six)
    return permute(out, P, 32)


def tdes_round_keys(k1, k2, k3):
    """48 subkeys of EDE: E(K1), D(K2) (reversed order), E(K3)."""
    return des_subkeys(k1) + des_subkeys(k2)[::-1] + des_subkeys(k3)


def round_step(lr, k48, index):
    """Apply round number `index` (1..48) to the 64-bit state L||R."""
    left, right = lr >> 32, lr & 0xFFFFFFFF
    f = feistel_f(right, k48)
    if index % 16 == 0:                  # last round of a DES stage: no swap
        return ((left ^ f) << 32) | right
    return (right << 32) | (left ^ f)


def tdes_trace(block, keys48):
    """States after IP and after each of the 48 rounds (49 values)."""
    lr = permute(block, IP, 64)
    trace = [lr]
    for i, k in enumerate(keys48, start=1):
        lr = round_step(lr, k, i)
        trace.append(lr)
    return trace


def tdes_encrypt(block, k1, k2, k3):
    return permute(tdes_trace(block, tdes_round_keys(k1, k2, k3))[-1], FP, 64)


def des_encrypt(block, key):
    keys = des_subkeys(key)
    lr = permute(block, IP, 64)
    for i, k in enumerate(keys, start=1):
        lr = round_step(lr, k, 16 if i == 16 else i)
    return permute(lr, FP, 64)


# ---------------------------------------------------------------- test vectors
# NIST SP 800-67 Rev. 2, example of TDEA encryption (ECB, keying option 1)
KAT_KEYS = (0x0123456789ABCDEF, 0x23456789ABCDEF01, 0x456789ABCDEF0123)
KAT_VECTORS = [
    (0x5468652071756663, 0xA826FD8CE53B855F),   # "The qufc"
    (0x6B2062726F776E20, 0xCCE21C8112256FE6),   # "k brown "
    (0x666F78206A756D70, 0x68D5C05DD9B6B900),   # "fox jump"
]


# ---------------------------------------------------------------- cycle models
def sim_iterative(inputs, keys48, cycles):
    """Iterative core [B]: one round unit used 48 times.

    The first round is computed in the cycle the plaintext is accepted
    (the multiplexer in front of the round unit selects IP(in_data)), so a
    block takes 48 cycles. in_ready is high only in IDLE.

    inputs: dict cycle -> plaintext (in_valid is high from that cycle).
            A value offered while in_ready is low is held (re-offered) until
            accepted, as the handshake rule requires.
    Returns a list of per-cycle dicts (values seen during the cycle).
    """
    state, cnt, lr = "IDLE", 1, 0
    out_valid, out_data = 0, 0
    pending = []
    rows = []
    for t in range(cycles):
        if t in inputs:
            pending.append(inputs[t])
        in_valid = 1 if pending else 0
        in_ready = 1 if state == "IDLE" else 0
        rows.append(dict(t=t, state=state, cnt=cnt, lr=lr, in_valid=in_valid,
                         in_ready=in_ready, in_data=pending[0] if pending else None,
                         out_valid=out_valid, out_data=out_data))
        # ---- clock edge at the end of cycle t
        n_out_valid, n_out_data = 0, out_data
        n_state, n_cnt, n_lr = state, cnt, lr
        if state == "IDLE":
            if in_valid:                   # round 1 on IP(in_data)
                n_lr = round_step(permute(pending.pop(0), IP, 64), keys48[0], 1)
                n_state, n_cnt = "RUN", 2
        else:                              # cnt = number of the round computed now
            out = round_step(lr, keys48[cnt - 1], cnt)
            if cnt < 48:
                n_lr, n_cnt = out, cnt + 1
            else:                          # last round goes to the output register
                n_out_valid, n_out_data = 1, permute(out, FP, 64)
                n_state, n_cnt = "IDLE", 1
        state, cnt, lr = n_state, n_cnt, n_lr
        out_valid, out_data = n_out_valid, n_out_data
    return rows


def sim_pipeline(inputs, keys48, cycles, out_ready=None):
    """Pipelined core [D]: 48 stages, stage k holds the state after round k.

    Stage 1 computes round 1 directly on IP(in_data) (no separate input
    register), so the latency is 48 cycles. stages[0] is unused.
    out_ready: optional dict cycle -> 0 to stall the whole pipeline (clock
    enable style backpressure). Returns per-cycle dicts.
    """
    stages = [None] * 49          # each entry: (tag, lr) or None (bubble)
    pending = []
    rows = []
    for t in range(cycles):
        if t in inputs:
            pending.append(inputs[t])
        ready_out = 1 if out_ready is None else out_ready.get(t, 1)
        last = stages[48]
        out_valid = 1 if last is not None else 0
        stall = out_valid and not ready_out
        in_valid = 1 if pending else 0
        in_ready = 0 if stall else 1
        rows.append(dict(t=t, stages=list(stages), in_valid=in_valid, in_ready=in_ready,
                         in_data=pending[0] if pending else None,
                         out_valid=out_valid, out_ready=ready_out,
                         out_data=permute(last[1], FP, 64) if last else None,
                         out_tag=last[0] if last else None))
        if stall:
            continue
        new = [None] * 49
        for k in range(48, 1, -1):
            prev = stages[k - 1]
            new[k] = None if prev is None else (prev[0], round_step(prev[1], keys48[k - 1], k))
        if in_valid:
            pt = pending.pop(0)
            new[1] = (pt, round_step(permute(pt, IP, 64), keys48[0], 1))
        stages = new
    return rows


# ---------------------------------------------------------------- self test
def self_test():
    assert des_encrypt(0x0123456789ABCDEF, 0x133457799BBCDFF1) == 0x85E813540F0AB405
    for pt, ct in KAT_VECTORS:
        assert tdes_encrypt(pt, *KAT_KEYS) == ct, hex(pt)
    keys48 = tdes_round_keys(*KAT_KEYS)
    pts = [p for p, _ in KAT_VECTORS]
    cts = [c for _, c in KAT_VECTORS]
    rows = sim_iterative({0: pts[0], 1: pts[1], 2: pts[2]}, keys48, 200)
    got = [r["out_data"] for r in rows if r["out_valid"]]
    assert got == cts, [hex(g) for g in got]
    rows = sim_pipeline({0: pts[0], 1: pts[1], 3: pts[2]}, keys48, 60)
    got = [r["out_data"] for r in rows if r["out_valid"]]
    assert got == cts, [hex(g) for g in got]
    rows = sim_pipeline({0: pts[0], 1: pts[1], 2: pts[2]}, keys48, 70,
                        out_ready={49: 0, 50: 0})
    got = [r["out_data"] for r in rows if r["out_valid"] and r["out_ready"]]
    assert got == cts, [hex(g) for g in got]


if __name__ == "__main__":
    import random
    import subprocess
    self_test()
    rng = random.Random(1)
    for _ in range(20):
        ks = [rng.getrandbits(64) for _ in range(3)]
        pt = rng.getrandbits(64)
        res = subprocess.run(
            ["openssl", "enc", "-des-ede3", "-nopad", "-nosalt",
             "-K", "".join(f"{k:016X}" for k in ks)],
            input=pt.to_bytes(8, "big"), capture_output=True, check=True)
        assert int.from_bytes(res.stdout, "big") == tdes_encrypt(pt, *ks)
    print("tdes.py: all checks passed (KAT, cycle models, 20 random vectors vs openssl)")
