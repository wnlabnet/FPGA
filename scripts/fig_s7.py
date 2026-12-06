"""Figures for Step 7: verification and debugging."""

from svgkit import BLUE, GRAY, LIGHT, MONO, RED, Fig


def testbench():
    f = Fig(940, 400)
    f.box(20, 40, 180, 70, ["参照モデル", "（Python）"], size=14, fill=LIGHT)
    f.box(20, 150, 180, 60, ["既知解（NIST）"], size=14, fill=LIGHT)
    f.text(325, 168, "先頭 3 ブロックは既知解、", size=11, fill=GRAY)
    f.text(325, 183, "残りは参照モデルの値", size=11, fill=GRAY)
    f.box(250, 85, 150, 60, ["vectors.txt", "平文と期待値"], size=13)
    f.arrow([(200, 75), (250, 105)])
    f.arrow([(200, 180), (250, 125)])
    f.rect(440, 30, 480, 270, fill="white", stroke=GRAY, width=1, dash="6 4")
    f.text(680, 52, "テストベンチ（シミュレーションの中だけに存在する回路）", size=13, fill=GRAY)
    f.box(460, 80, 130, 70, ["送り手", "（間隔を乱数で）"], size=13)
    f.box(630, 80, 140, 70, ["tdes_core", "（DUT）"], size=14, weight="bold", width=3)
    f.box(800, 80, 100, 70, ["比較器"], size=14)
    f.arrow([(400, 115), (460, 115)])
    f.arrow([(590, 115), (630, 115)])
    f.arrow([(770, 115), (800, 115)])
    f.line([(420, 115), (420, 190), (850, 190)], color=BLUE, width=1.6)
    f.arrow([(850, 190), (850, 150)], color=BLUE, width=1.6)
    f.text(520, 182, "期待値", size=12, fill=BLUE)
    # assertion watching the DUT ports
    f.box(615, 225, 170, 50, ["アサーション", "（出力の数 ≤ 入力の数）"], size=12)
    f.arrow([(700, 150), (700, 225)], color=GRAY, width=1.4)
    f.box(805, 225, 100, 50, ["PASS / FAIL"], size=13, fill=LIGHT)
    f.arrow([(785, 250), (805, 250)], width=1.4)
    f.arrow([(880, 150), (880, 225)], width=1.4)
    # waveform: written by the simulator, viewed outside the testbench
    f.arrow([(540, 300), (540, 335)], color=GRAY, width=1.4)
    f.text(548, 322, "シミュレータが全信号の変化を記録", size=12, anchor="start", fill=GRAY)
    f.box(440, 335, 300, 45, ["波形ファイル → 波形ビューア（GTKWave など）"], size=13)
    return f


FIGS = {
    "s7_testbench": testbench,
}
