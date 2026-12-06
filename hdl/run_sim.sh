#!/bin/sh
# GHDL で tdes_core の両方の architecture をシミュレーションする。
# 使い方: ./hdl/run_sim.sh   （GHDL が PATH にない場合は GHDL=... で指定）
# GHDL は ASCII 以外の文字を含むパスを扱えないため、一時ディレクトリにコピーして実行する。
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
GHDL=${GHDL:-ghdl}
WORK=$(mktemp -d /tmp/tdes_sim.XXXXXX)
trap 'rm -rf "$WORK"' EXIT
cp "$SRC"/*.vhd "$SRC"/tb/*.vhd "$SRC"/tb/vectors.txt "$WORK"/
cd "$WORK"
OPTS="--std=08"
$GHDL -a $OPTS tdes_pkg.vhd tdes_core.vhd tdes_core_iterative.vhd tdes_core_pipelined.vhd tb_tdes_core.vhd
$GHDL -e $OPTS tb_tdes_core
for arch in iterative pipelined; do
  for gap in 0 30; do
    $GHDL -r $OPTS tb_tdes_core -gARCH=$arch -gGAP_PERCENT=$gap
  done
done
