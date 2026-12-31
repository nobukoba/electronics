# PP417 Rev Y1 | 共通基板・横付けSMA・1コイル

[Y1Kの受信端試験](tests/README.md)では、入力に2 pFを加えると、1 m・50 Ωで−10 mVを再通過した。追加容量なしの結果を実機へ適用する前に、0.5 mと1 mで比較する。

**1 m同軸・−10 mVには[Y1M](match/)を推奨する。** 以下は比較元のY1K。 R2とC2だけを変更し、R7は元の22 kΩ。正側の裾を小さくするY1は比較用。2種類のBOMを混ぜない。

- Y1K（比較、R7＝22 kΩ）の[製造ZIP](keep-r7/PP417-Y1K-shared-SMA-Standard-DRAFT.zip)、[回路図](keep-r7/circuit-Y1K.pdf)、[KiCad](keep-r7/PP417-Y1K-KiCad.zip)、[BOM](keep-r7/Y1K-BOM.csv)、[ngspice](keep-r7/Y1K.cir)、[波形CSV](../spice/trace22000fine.csv)。
- Y1Kの2 ps指定で−794.36 mV、半値幅3.464 ns。ピーク後15〜50 nsは+1.57〜+5.12 mV。復帰中の再下降幅は0.72 mV。−5 mV以下の負しきい値の再通過抑制を優先した。正側の裾を小さくする場合はY1を比較する。

試作前の設計案。目標は50 Ωで−800 mV、半値幅3.4 ns。主パルスの後に再び負方向へしきい値を横切る現象を減らす。機構と銅箔はRev Yと共通。電池はCR2032、2.5 V LDO、手動スイッチ、測定点10個、M2皿ねじ4本。

![主パルスと回復波形](comparison.png)

Y1（比較用、R7＝47 kΩ）の[回路図](circuit-Y1.pdf) · [KiCad編集用](PP417-Y1-KiCad.zip) · [BOM](Y1-BOM.csv) · [JLC製造候補](PP417-Y1-shared-SMA-Standard-DRAFT.zip) · [SMAケース](../compact/sma-case.zip) · [ngspice](Y1.cir)

## 変更点（Y1Kは上の2項目のみ）

|参照番号|Rev Y|Rev Y1|JLC部品|役割|
|---|---:|---:|---|---|
|R2|1 kΩ|560 Ω|[C23204](https://jlcpcb.com/partdetail/C23204)|R11と共通。遅延を短くする|
|C2|22 pF|10 pF|[C1634](https://jlcpcb.com/partdetail/C1634)|R2とともにU3の駆動終了を早める|
|R7|22 kΩ|47 kΩ|[C25819](https://jlcpcb.com/partdetail/0603WAF4702T5E/C25819)|Q1コレクタの充電を緩めて正側の裾を下げる|

R2×C2は22 nsから5.6 ns。入力容量としきい値、ゲート遅延が加わるのでこの積は駆動時間そのものではない。R1/C1とバイアス抵抗R12は従来どおり。既存の約0.56 mAの分圧電流は残る。部品数は32点のまま。KiCad 10のERC、DRC、未配線、回路図不一致は各0件。再出力した全Gerber層と穴データは日時コメントを除き一致、CPLも一致。製造候補はRev Yと同じGerber ZIPとCPLをそのまま収録。ケース製造・ねじ・電池は別。実装審査、部品引当、発注は未実施。各専用ZIP内の3点を組で使い、Rev YのBOMと混ぜない。

## 波形

[既存の2ポート](../spice/sma.md)を同じ基板・SMA・ケースに再利用。TIロジックモデル、推定2SC3356、簡易電源、3 V入力、25 °C、1 mの無損失同軸、受信端50 Ω、単発、2 ps指定。各ピークを0 nsに揃えた。下の15〜50 ns最小値には主パルスの裾も含む。

|指標|[Rev Y](../spice/traceOriginal.csv)|[Rev Y1](../spice/traceY1.csv)|
|---|---:|---:|
|負ピーク|−794.36 mV|−794.41 mV|
|半値幅|3.464 ns|3.464 ns|
|主ピーク前の逆振れ|3.14 mV|3.14 mV|
|ピーク後0〜45 nsで、そこまでの最大値から再び下がった最大幅|8.53 mV|0.73 mV|
|15〜50 ns最小値|−8.22 mV|−0.93 mV|
|15〜50 ns最大値|+5.16 mV|+2.52 mV|
|−5 mVの負方向の追加通過|1回|0回|

[経路の切り分け](../spice/diagnosis.csv)ではU3をオンに保持すると二次パルスが消え、理想矩形駆動に替えてもオフ時に現れた。駆動終了に伴う変動を主パルスの回復中に重ねた。原因となる電荷移動を取り除いたとは断定できない。−10 mVに戻る時刻は約11.1 nsから12.2 nsに延びた。26.26 ns時点では約+2.48 mV。旧版のR2とC2だけを変更しても二次パルスが抑えられるが、正側の裾は約+5.12 mV残る。

## ばらつきと限界

固定シード417で、最初の12例は受動部品・寄生、残り24例はQ1・電源・終端も変えた。1%抵抗、C2は±5%。同じ抽出済み電磁界等価モデルで10 ps指定。extraは各しきい値を負方向へ再通過した数で、実際の計数には雑音、弁別器の不感時間とヒステリシスが影響する。36例の件数は製造歩留まりを表さない。

|R2＝560 Ωの案|−2 mV再通過あり|−5 mV再通過あり|−10 mV再通過あり|
|---|---:|---:|---:|
|Y1K 10 pF、22 kΩ|1/36|0/36|0/36|
|Y1 10 pF、47 kΩ|0/36|1/36|1/36|
|10 pF、100 kΩ|5/36|0/36|0/36|
|6.8 pF、100 kΩ|3/36|3/36|0/36|

Y1Kは36例で−808〜−764 mV、半値幅3.36〜3.67 ns。1.5 µs解析の終了付近は+0.55 mV。Y1は−808〜−764 mV、終了付近+0.89 mV。Y1のmc21とmc25は[刻みを変更して再確認](../spice/resolution.csv)。2〜15 psの全条件でそれぞれ−5 mVと−10 mVを再通過し、Y1Kでは同じ2例の2 ps指定でも該当の再通過がなかった。単調に復帰する場合でも主パルスの裾が長いと15 ns時点の負電圧が大きくなるため、最小値と再通過を区別する。

[Y1Kの追加試験](../spice/diagnosis-Y1K.csv)では、整合した0.5〜3 m同軸で−5、−10 mVの再通過はなかったが、受信端に2 pFの追加容量を置くと両方で再通過した。高速／低速Q1と48、52 Ω終端を組み合わせた極端条件では−825〜−726 mV。実際の受信器の周波数特性は未確認。−5 mV近くで運用するときは、必ず実際の終端とケーブルで再試験する。

Y1の追加試験では、遅いQ1＋48 Ωで−5 mVの再通過、受信端の追加容量2 pFで−10 mVの再通過があり、波高はQ1と終端の組合せで約−825〜−726 mVまで変化した。Y1Kも実機保証はできない。実測では受信端50 Ωを一つだけ用い、TP3/TP10を接地。1 m同軸でまず主波高と回復を測り、遅延時間はTP6〜8のプローブ容量の影響を確認する。VEEのTP2は同軸接地と併用しない。

## 再現

[TIのローカルモデル設定](../spice/README.md)を済ませX_MODELSとNGSPICEを設定し、rev-yディレクトリで実行する。元のY-sma0.16.cirと0.2 mm版が必要。再生成は同名の結果を上書きする。グラフはPillowとArialを使用する。

```powershell
python design/timing_variant.py
python spice/timing.py
python spice/timing_check.py
python spice/timing_mc.py
python spice/timing_68.py
python spice/timing_y1.py
python spice/refine.py
python spice/timing_resolution.py
python design/timing_variant.py --keep-r7
python spice/plot_timing.py
```

[初期掃引](../spice/timing.csv)、[R7候補](../spice/timing_check.csv)、[R7の公差比較](../spice/timing_mc.csv)、[6.8 pF案](../spice/timing_68.csv)、[最終案](../spice/timing_y1.csv)。extra列は立下り方向の全通過数から主パルス1回を引いた値。故意に保持した駆動、理想電源、他条件の試験は診断用。Dualは参考計算のみでY1製造対象外。
