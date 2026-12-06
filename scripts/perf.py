#!/usr/bin/env python3
"""Performance and resource model used in the text (Step 3, 4, 6, 8).

All delays and resource counts are ASSUMED round numbers for explanation,
not measured values of a particular device. Change them here and regenerate
the figures and tables (python3 scripts/perf.py prints the tables).
"""

# ---- assumed delays [ns]
T_REG = 0.5        # clock-to-output of the launching register + setup time of the capturing register
T_ROUND = 2.5      # one Feistel round (logic + routing)
T_MUX = 0.5        # input multiplexer of a reused (iterative) round
F_SYS_MHZ = 250.0  # clock the system provides to the core (shell clock)

# ---- assumed resources (6-input LUT equivalents, flip-flops)
LUT_ROUND = 110    # one round: key XOR, S-boxes, XOR with L
LUT_ITER_EXTRA = 300   # iterative: input mux, subkey selection, counter, FSM
FF_BLOCK = 64

ROUNDS = 48
BLOCK_BYTES = 8

# ---- assumed link and software figures
LINK_GBPS = 6.0    # effective DMA bandwidth per direction [GB/s] (PCIe Gen3 x8 class)
T_SETUP_US = 10.0  # fixed cost per DMA transfer (setup, completion) [us]
CPU_MBPS = 47.6    # measured: openssl speed -evp des-ede3, 1 core, 16 KiB blocks


def fmax_mhz(period_ns):
    return 1000.0 / period_ns


def design(kind, k=1, cores=1):
    """Return a dict describing one design point.

    kind: "comb" (A: all 48 rounds between the input source register and the output register),
          "iter" (B_k: k rounds per clock, reused 48/k times),
          "pipe" (D_k: pipeline with k rounds per stage).
    """
    if kind == "comb":
        k = ROUNDS
        period = ROUNDS * T_ROUND + T_REG
        ii, lat = 1, 1
        lut = ROUNDS * LUT_ROUND
        ff = FF_BLOCK
        name = "[A] 直結型"
    elif kind == "iter":
        period = k * T_ROUND + T_MUX + T_REG
        ii, lat = ROUNDS // k, ROUNDS // k
        lut = k * LUT_ROUND + LUT_ITER_EXTRA
        ff = 2 * FF_BLOCK + 10
        name = "[B] 反復型" if k == 1 else f"[B·{k}] 反復型（1 クロックで {k} ラウンド）"
    elif kind == "pipe":
        period = k * T_ROUND + T_REG
        ii, lat = 1, ROUNDS // k
        lut = ROUNDS * LUT_ROUND
        ff = (ROUNDS // k) * (FF_BLOCK + 1)
        name = "[D] パイプライン型" if k == 1 else f"[D·{k}] パイプライン型（1 段に {k} ラウンド）"
    else:
        raise ValueError(kind)
    fmax = fmax_mhz(period)
    f = min(fmax, F_SYS_MHZ)
    blocks_per_s = cores * f * 1e6 / ii
    if cores > 1:
        name = name.replace("] ", f"×{cores}] ", 1) + f" × {cores} コア"
    return dict(name=name, kind=kind, k=k, cores=cores, period=period, fmax=fmax, f=f,
                ii=ii, lat_cycles=lat, lat_ns=lat * 1000.0 / f,
                mblocks=blocks_per_s / 1e6, mbytes=blocks_per_s * BLOCK_BYTES / 1e6,
                lut=lut * cores, ff=ff * cores)


def standard_designs():
    return [design("comb"), design("iter"), design("iter", 4), design("pipe"),
            design("pipe", 2), design("iter", cores=48), design("pipe", cores=3)]


def transfer_mbps(n_bytes):
    """Effective rate of one DMA transfer of n bytes (MB/s)."""
    t_us = T_SETUP_US + n_bytes / (LINK_GBPS * 1e3)
    return n_bytes / t_us


def fmt(x, nd=1):
    return f"{x:,.{nd}f}"


def fmt_ns(x):
    """Latency in ns: one decimal place only when needed (120.5, 192)."""
    return f"{round(x, 6):,.1f}".rstrip("0").rstrip(".")


def table_designs(designs):
    rows = ["| 構成 | 最大動作周波数 | 動作周波数 | II | レイテンシ | スループット | LUT（概算） | FF（概算） |",
            "| --- | --: | --: | --: | --: | --: | --: | --: |"]
    for d in designs:
        rows.append(
            f"| {d['name']} | {fmt(d['fmax'])} MHz | {fmt(d['f'])} MHz | {d['ii']} | "
            f"{d['lat_cycles']} クロック（{fmt_ns(d['lat_ns'])} ns） | {fmt(d['mbytes'], 0)} MB/s | "
            f"{d['lut']:,} | {d['ff']:,} |")
    return "\n".join(rows)


if __name__ == "__main__":
    print(table_designs(standard_designs()))
    print()
    print("iterative unroll k:")
    for k in (1, 2, 3, 4, 6, 8, 12, 16, 24, 48):
        d = design("iter", k)
        print(f"  k={k:2d} period={d['period']:6.1f} fmax={d['fmax']:6.1f} f={d['f']:6.1f} "
              f"II={d['ii']:2d} MB/s={d['mbytes']:6.1f} LUT={d['lut']}")
    print("pipeline k:")
    for k in (1, 2, 3, 4, 6, 8, 16, 48):
        d = design("pipe", k)
        print(f"  k={k:2d} fmax={d['fmax']:6.1f} f={d['f']:6.1f} lat={d['lat_cycles']} "
              f"({d['lat_ns']:.0f} ns) MB/s={d['mbytes']:7.1f} FF={d['ff']}")
    print("transfer:")
    for n in (8, 64, 512, 4096, 65536, 1 << 20, 16 << 20):
        print(f"  {n:>9} B: {transfer_mbps(n):8.1f} MB/s")
