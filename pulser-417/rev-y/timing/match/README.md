# PP417 Y1M | 1 m同軸用の出力調整

5 pFの受信端には[追加試験とY1H案](../multi/)を参照。以下は従来の推定コイルでの結果。

**試作候補は[Y1M](Y1M/)**。共通基板の横付けSMA、31.15 × 25.5 mm、L1は82 nHの1個、L2位置は10 Ωのまま。定数だけを変更し、Gerber各層・ドリルとCPLの一致、KiCad DRC・回路図照合、32実装点のBOMを確認した。[回路図](Y1M/circuit-Y1M.pdf)・[KiCad](Y1M/PP417-Y1M-KiCad.zip)・[BOM](Y1M/Y1M-BOM.csv)・[試作データ](Y1M/PP417-Y1M-shared-SMA-Standard-DRAFT.zip)。在庫・実装可否は発注前に再照合する。

|箇所|Y1K|Y1M|部品番号|
|---|---:|---:|---|
|R9 直列|47 Ω|20 Ω|[C22950](https://www.lcsc.com/product-detail/C22950.html)|
|R6 出力側の並列抵抗|3.9 kΩ|130 Ω|[C22796](https://www.lcsc.com/product-detail/C22796.html)|
|C9|6.8 pF|10 pF|C1634|
|C10|27 pF|33 pF|C1663|

R6を下げて戻り波を吸収し、R9を下げて波高の低下を補った。C9とC10で復帰波形と波高を調整した。静止時に同軸を外してSMA端にAC電流を注入した[小信号解析](impedance.csv)では、約100 MHzで6.1−j109.2 Ωから43.8−j56.8 Ω、50 Ω基準の反射係数の絶対値は0.958から0.521。広帯域で50 Ωに整合したわけではない。スイッチング中の挙動は過渡解析で評価した。

![1 mでの波形](Y1M/comparison.png)

## 3Dモデルと電磁界解析の範囲

[外観と分解図](../../compact/assembly.jpg)・[STEP一式](../../compact/sma-case.zip)はRev Yと共通。compact/render.pyの後でcompact/y1m.pyを実行すると、Y1Mフォルダに組立と分解のGLBを生成する。変更した4部品を橙で表示。電池ホルダーと部品外形は簡略形状。

[基板全体の3D FDTD](../../em/whole.md)では両面銅箔、めっき穴、近似SMA、SLAケース、電池・クリップ・ねじ・ナットの近似金属を含めた。[2ポート連成](../../spice/sma.md)ではC7出力ランドからSMA側までの応答を受動等価回路化した。Y1Mは形状が同一なので再利用した。部品内部、はんだ、接点や1 mのケーブル全体を3Dで解いた解析ではない。

## ngspice結果

[以前の試験](../tests/)と同じ既存のSMA・ケース電磁界解析由来の等価回路、TIマクロ、推定Q1、簡易LDO、理想無損失線路。公称3 V、25 ℃、線路と終端50 Ω、受信端に2 pFを追加。負方向の−10 mV再通過をヒステリシスなしで数える。

|指標|Y1K|Y1M|
|---|---:|---:|
|波高|−793.82 mV|−798.76 mV|
|半値幅（目標3.4 ns）|3.466 ns|3.579 ns|
|ピーク前の逆振れ|2.80 mV|2.25 mV|
|正側最大|5.40 mV|15.37 mV|
|反射による負側の極小|−14.34 mV|−2.73 mV|
|再通過した公差例|32/36|0/36|

- [終端掃引](Y1M/grid.csv)では48・50・52 Ωと0・0.5・1・2 pFの全12条件で再通過なし。3 pF・52 Ω、5・10 pFの全終端では[再通過あり](Y1M/grid-events.csv)。[ばらつき試験](Y1M/stress.csv)で線路48・52 Ωも50 Ω終端、2 pFで通過は主パルスだけ。36例の波高は−814〜−767 mV。別枠の低速Q1仮定では−750 mV。固定シード試験で歩留まりは推定できない。
- [長時間試験](Y1M/tail.csv)はピーク後約1.47 µsまで追加通過なし。Q1ピーク電流は約17から23 mAに増加。正側への振れと半値幅の増加を許容し、負側の再通過抑制を優先した。
- [24 Ω案](trial24/stress.csv)は公差36例で追加通過なしでも終端52 Ω・2 pFで再通過。[22 Ω案](trial22/stress.csv)は36例中12例で再通過。各案はR9、L2位置、R6、C9、C10の順に24/10/150/6.8/33と22/10/130/10/36（Ω、pF）。
- 実機は50 Ω終端を受信端1か所に置き、測定器の入力容量を確認する。分岐やプローブによる追加容量に注意。[測定手順](../tests/README.md)で波形と実ディスクリミネータの計数を比較する。ノイズ・帯域・不感時間の影響は未評価。LEMO版には適用しない。

## 再現

Rev Yのモデル環境でrev-yから実行。X_MODELSに変換済みTIモデル、NGSPICEとKICAD_CLIに実行ファイルを指定。モデルは同梱しない。

```
python design/timing_variant.py --match
python spice/match.py
python spice/match_margin.py
python spice/match_check.py
python spice/match_check.py --alternatives
python spice/match_z.py
python spice/match_tail.py
python spice/match_plot.py
```

探索CSVは55 nsの短縮試験。R10の0は未実装、depthは負ピークの絶対値（mV）。採用判定には各サブフォルダの160 ns試験を使う。Y1M.cirは追加容量なしの基準回路。2 pF等は実行時に挿入する。描画はPillowとArialを使用。
