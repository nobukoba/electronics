# Rev A 電源と接続のレビュー　2027-01-01

**発注・接続保留。QUOTE-01の基板形状、配線、BOMは変更なし。** 電源再設計の判断材料として現行配線を評価した。

## 着手前の一覧と結果

|優先|目的・変更による影響|判定方法・結果|
|---|---|---|
|必須|誤起動と電圧不足の防止。電源IC変更時は再配線・熱評価が必要|下記の電圧範囲と起動順を確認。定常試算のみ規格内。出力容量、保護、過渡、逆順停止が未解決|
|必須|誤接続防止。反転時はケーブルか基板を修正|[J1全68端子の記録と照合](../bench/README.md#j1の照合手順)を追加。部品面配置と番号を確認。実ケーブルと受信器側の極性は未確認|
|必須|100 Ωと1〜2 ns分離、USB操作と内部観測の維持。積層変更時は再解析|確定積層待ち。既存の重負荷1 nsは未達。実機で初期全OFF、JTAG、ILA、Flash復帰も確認する|
|必須|製造不良と過熱の防止。スリットと剛性の両立|JLCPCB外部CAM、穴公差、レジスト、全実装可否、嵌合、実温度は未確認。自動送信しない|
|任意・保留|XC7S6で部品費を下げる。再評価の負担あり|価格・調達・消費電力・タイミングの再確認までXC7S15を維持|

## 新たに判明した負荷依存の余裕

[配置配線済みXC7S15のVivado実行手順](../../spartan7/power.tcl)で report_power を実行。2025.2、周囲25 °C、ベクトルなし、信頼度Medium。FPGA単体1.319 WのうちI/Oが1.171 W。2.5 Vの負荷が支配的。各電流は動作率を仮定した推定値で、32chの特定パターン、起動電流、最悪負荷を表さない。

|系統|推定電流|規格 V|電圧推定 V（抵抗±1%）|下限余裕 mV|±0.1%時の下限余裕 mV|
|---|---:|---|---|---:|---:|
|VCCINT＋BRAM|43 mA|0.95〜1.05|0.9695〜1.0256|19.51|26.47|
|VCCAUX|69 mA|1.71〜1.89|1.7374〜1.8578|27.40|48.33|
|VCCO|460 mA|2.375〜2.625|2.3939〜2.5748|18.95|52.03|

[AMD DS189 表2](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/DC-Characteristics)と[表11 LVDS_25](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/LVDS-DC-Specifications-LVDS_25)を使用。[TI TLV62569P §6.5](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=4)のFB範囲0.588〜0.612 Vと上下抵抗の独立した誤差を組み合わせた。抵抗公差は比較条件。購入品の精度を保証しない。

[全30条件](../pcb/dc-corners.csv)では、FB上側抵抗R19、R22、R25の電源端から各ボールまでの電位差を抵抗網で計算。従来のL出力基準の[参考値](../pcb/drop.csv)と区別する。電源端子へ均等負荷を仮定し、2.5 VではM0とCFGBVSに負荷を配分しない。GND降下、温度、周辺IC、リップル、過渡応答、起動突入は未算入。無負荷は計算上の基準。

- 1 V系で±1%、500 mAを仮定するとL1出力基準で約0.08 mV、検出位置反映後も0.74 mVしか残らず、1 Aなら19.79 mV不足。推定43 mAと区別する。精密抵抗だけでは1 A条件を満たさない。
- PG1→U5 EN、PG2→U6 EN、10 kΩプルアップ先5 Vと1.8 Vを照合。定常HighはENの1.2 Vを超えるが、PGのLow最大0.4 VはENのLow保証境界と同値。PG上昇95%は代表値。電源遮断時は[TI表1](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=7)の低入力状態も考慮し、実際の順序を測定する。
- 次版では[1 V系196.45 µFの安定性](README.md#fpga-review)に対応するレギュレータと、2.5 V系の精密分圧・低抵抗配線を比較する。受端電圧を起動・定常・負荷変動で評価し、電源確立後に上下限内へ収まることを確認する。

## 再計算

spartan7で Vivado 2025.2 の vivado -mode batch -source power.tcl を実行する。事前に compare-parts.ps1 で生成した routed.dcp が必要。work/ila-xc7s15ftgb196-2/power.rpt の電流を確認し、設計更新時には dc_corners.py の estimate も更新する。rev-aで下記を実行する。

~~~powershell
& ../sim/.venv/Scripts/python.exe design/dc_corners.py
& ../sim/.venv/Scripts/python.exe design/j1.py
~~~
