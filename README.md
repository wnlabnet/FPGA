# FPGA 開発入門：Triple DES 回路でたどる設計の考え方

C 言語などでのソフトウェア開発経験があり、FPGA 開発・RTL 設計の経験がない（少ない）技術者向けの導入資料。Triple DES（EDE 方式・ECB）の暗号化回路を全章の共通題材にして、「ある処理を FPGA で実現しようとすると何が問題になり、それをどう解決するか」という流れで、FPGA 開発に必要な考え方を説明する。

## 目次

| 章 | 中心となる問い |
| --- | --- |
| [Step 0：FPGA システムの全体像](chapters/step0_system.md) | そもそも FPGA をどのように利用するのか。開発者は何を作るのか |
| [Step 1：ソフトウェア開発と RTL 設計の違い](chapters/step1_sw_vs_rtl.md) | C 言語による開発と FPGA 開発は、本質的に何が異なるのか |
| [Step 2：同期式デジタル回路の基本原理](chapters/step2_sync_circuits.md) | クロックによって回路はどのように動作するのか |
| [Step 3：クロックとタイミング制約](chapters/step3_timing.md) | 論理的に正しい回路が、なぜ正しく動作しないことがあるのか |
| [Step 4：パイプライン処理と並列化](chapters/step4_pipeline_parallel.md) | 時間的な制約を満たしながら、どのように処理性能を向上させるのか |
| [Step 5：FPGA の物理資源と実装](chapters/step5_resources.md) | なぜ演算回路を無制限に増やすことができないのか |
| [Step 6：回路間の連携とデータ転送](chapters/step6_dataflow.md) | 高速な演算回路を、どのようにシステム全体の性能向上につなげるのか |
| [Step 7：検証とデバッグ](chapters/step7_verification.md) | 設計した回路が正しく動作することを、どのように確認するのか |
| [Step 8：設計の最適化とトレードオフ](chapters/step8_tradeoffs.md) | 結局、どのような回路構成を選択すべきなのか |

## 構成

| パス | 内容 |
| --- | --- |
| `chapters/` | 本文（Markdown）。図は `../figures/*.svg` を参照する |
| `figures/` | 図（SVG）。`scripts/` から生成したもので、手で直さない |
| `hdl/` | 本文に載せた VHDL の全体。`tdes_core` の entity と、2 つの architecture（反復型・パイプライン型） |
| `hdl/tb/` | テストベンチと期待値ファイル（`vectors.txt`） |
| `scripts/tdes.py` | Triple DES の参照モデルと、反復型・パイプライン型のサイクル単位のモデル。単体で実行すると自己検査する |
| `scripts/perf.py` | 性能と資源の概算モデル。本文の表と図の仮定値はすべてここにある |
| `scripts/figures.py` | 図の生成の入口。各章の図は `scripts/fig_s0.py`〜`fig_s8.py`、描画部品は `scripts/svgkit.py` |
| `scripts/gen_vectors.py` | テストベンチ用の期待値ファイルを生成する |
| `scripts/preview_png.py` | 図を PNG に変換して確認する（librsvg と cairo を使う） |
| `scripts/build_pdf.py` | 確認用の PDF を作る（成果物ではない。下記参照） |
| `docs/editorial_guidelines.md` | 表記・図・コードのルール |

図の作り方は `../fsr` と同じ方式（Python の標準ライブラリだけで SVG を生成する）に倣っている。

成果物は `chapters/` の Markdown と `figures/` の SVG（およびそれを作る `scripts/`・`hdl/`）である。`pdf/` と `build/` は確認用に生成するもので、いつ消してもよい。

## 前提

- 題材：Triple DES（TDEA）、EDE 方式、鍵オプション 1（K1・K2・K3 が独立）、ECB モードの暗号化。鍵はセッションの間一定。
- HDL：VHDL-2008。
- 想定する FPGA：特定ベンダー・デバイスに依存しない同期式回路。
- 本文の性能・資源の数値は説明用の仮定値に基づく概算である。CPU の 48 MB/s も比較のための仮定値として扱う。FPGA 側の概算モデルは `scripts/perf.py` にある。
- Triple DES と ECB モードは教育用の題材であり、新しいシステムへの採用を勧めるものではない。

## 必要なもの

- Python 3（標準ライブラリのみ）
- 図の確認用（任意）：librsvg・cairo のライブラリ（`librsvg-2.so.2`、`libcairo.so.2`）
- シミュレーション用（任意）：GHDL（`sudo apt install ghdl` など）
- 参照モデルの比較試験用（任意）：OpenSSL
- 確認用 PDF の生成（任意）：pandoc と XeLaTeX（`bxjsarticle`、Noto CJK フォント）。XeLaTeX が PATH にない場合は `../fsr/.texlive` のものを使う

## 使い方

```sh
python3 scripts/tdes.py          # 参照モデルの自己検査（NIST の既知解、サイクルモデル、OpenSSL との比較）
python3 scripts/perf.py          # 本文の表の値を出力する
python3 scripts/figures.py       # figures/*.svg をすべて生成する
python3 scripts/figures.py s4_   # Step 4 の図だけ生成する
python3 scripts/gen_vectors.py   # hdl/tb/vectors.txt を生成する
./hdl/run_sim.sh                 # GHDL で両方の architecture をシミュレーションする
python3 scripts/build_pdf.py     # 確認用 PDF（pdf/fpga_intro.pdf）を作る
python3 scripts/build_pdf.py 4   # Step 4 だけの PDF（pdf/fpga_intro_s4.pdf）を作る
```

PDF は Markdown と SVG から pandoc と XeLaTeX で組んだ確認用の出力で、成果物ではない。内容の修正は必ず Markdown・SVG（を生成するスクリプト）の側で行う。PDF のフォントにない一部の記号（`⁶` `ᵢ` `≒`）は、PDF を作るときだけ LaTeX の記法に置き換えている。

`hdl/run_sim.sh` は、GHDL が ASCII 以外の文字を含むパスを扱えないため、ソースを一時ディレクトリにコピーしてから実行する。GHDL が PATH にない場合は `GHDL=/path/to/ghdl ./hdl/run_sim.sh` とする。期待される出力は次のとおり。

```text
iterative: PASS 64 blocks, latency 48 cycles, finished at cycle 3075
iterative: PASS 64 blocks, latency 48 cycles, finished at cycle 3075
pipelined: PASS 64 blocks, latency 48 cycles, finished at cycle 114
pipelined: PASS 64 blocks, latency 48 cycles, finished at cycle 138
```

（各 architecture について、入力を途切れさせない場合と、30% の確率で途切れさせる場合を実行する。）
