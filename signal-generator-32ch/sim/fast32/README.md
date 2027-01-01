# SG32 高速ORと個別制御付き32対の予備評価

**推奨はSpartan-7の試験配置を先行すること。** STM32方式の基本条件では1 ns設定でも全対でLowが残るが、立ち上がりと入力しきい値の想定を変えると合成段で消失する。5台分の主要ICの差は1台約5,676円。ここでの比較は回路候補選定用。量産保証、実機試験、部品の発注承認は含まない。

![基本波形とOFF出力](waveforms.png)

[160ケース](summary.csv) ・ [ch別1 ns](channels-1ns.csv) ・ [ch別2 ns](channels-2ns.csv) ・ [OE切替](switching.csv) ・ [抵抗と時間刻み](sensitivity.csv) ・ [送端抵抗比較](damping.csv) ・ [価格内訳](cost.csv)

## 回路候補と接続条件

|区間|部品と信号|
|---|---|
|共通波形|[STM32G474CBT6](https://www.st.com/resource/en/datasheet/stm32g474cb.pdf)のPA8/PA9で幅10 nsを各1回。隙間Gは下降・上昇の50%点間。設定は1、1.5、2、2.5、3 ns。|
|差動変換|[MC100EPT22](https://www.onsemi.com/pdf/datasheet/mc100ept22-d.pdf) 1個、3.3 V。LVTTL入力2本からLVPECL 2対へ。入力判定電圧は実測が必要。|
|高速OR|[MC100EP05](https://www.onsemi.com/pdf/datasheet/mc10ep05-d.pdf) 1個。両入力のP/Nを逆に接続しNAND出力を取る。NOT((NOT A) AND (NOT B)) = A OR B。差動入力を維持できるため単端の[MC100EP01](https://www.onsemi.com/products/timing-logic-memory/clock-data-distribution/logic-gates/mc100ep01)より優先。EP05の代表遅延220 ps、20〜80%遷移130 ps。LVPECL各脚に50 ΩからVCC−2 Vへの終端を検討。|
|1対→4対|[LMK1D1204](https://www.ti.com/lit/ds/symlink/lmk1d1204.pdf) 1個。3.3 V、LVPECL差動入力からLVDS出力へ。単発も通すのでDC結合を前提。LVPECLの実振幅と共通モード、終端・減衰器を要確認。TIのAC結合例を流用しない。|
|4対→32対|[LMK1D1208P](https://www.ti.com/lit/ds/symlink/lmk1d1208p.pdf) 4個、3.3 V、各入力100 Ω差動、各8出力。2 GHzは周期クロックの仕様で最短パルス保証ではない。増幅モードの公称500 mVを使用。|
|個別選択|3.3 Vの74HC595相当4個を直列にし共通ラッチ。上位bitから送り、bit 0をch 0のOEへ。起動中は595の出力を無効にし、OE各線を外部プルダウン、ゼロをラッチしてから有効化。LMK側の既定プルアップに勝つ値を確認する。|
|OFF状態|OE=0でHi-Z。送端Pに820 ΩでGND、Nに820 Ωで2.5 V。100 Ω受端で理想静止差動電圧は−2.5×100/(1640+100)＝−144 mV。ONの静止値は概算+328/−615 mVと非対称。受信ICの許容振幅・共通モード・入力バイアス、漏れ、接続向き、終端位置を図面と実機で確認するまで接続用設計は未確定。|

## 計算方法

[bus.py](bus.py) でデータシート値を使った差動等価回路をPythonで計算した。前回の[1 ch](../README.md)とモデルの精度・負荷は異なる。今回はメーカーSPICE・IBISを用いた全段解析ではない。MCUの実際のGPIO、HRTIMの実現性、IC内部の短パルス抑制は未検証。

- GPIOは3.3 V台形波。変換段とOR段は判定後に遅延420/220 ps、20〜80%時間120/130 psの一次応答。分配2段はしきい値再判定とガウス形のステップ応答。各段440 psに分岐差を追加。1段目は出力差18 ps、2段目はIC差180 psと出力差17.5 psを設定し、各段に±18 ps以内のパルス幅変化を仮定。実際のチップのばらつき分布ではない。
- 最終出力は差動電流源。OFF時は電流源を切り、抵抗と寄生容量を残す。各線に送端1 pF、片道1.5 nsの無損失差動線路、受端並列RC、番号順の隣接対間に等価結合容量。結合行列を離散コサイン変換で対角化し、線路のABCD行列から各周波数の受端電圧を解く。128 ns周期窓で開始付近の電圧変動が1 mV未満であることをチェック。実ケーブルの損失、分布結合、KEL、電源雑音、同相成分、温度と実負荷は未抽出。
- 仮の判定は±100 mVを各4回だけ交差したchを clean_pairs とし、中間の−100 mV未満の時間をLow幅とする。交差が過剰でも不足でも集計上は幅0。OFF側は−100 mV超と+100 mV以上を別に数えた。HR-TDCのヒット数を直接表さない。

|シナリオ|GPIO遷移 ns|PA9ずれ ns|判定 V|変換遅延差 ns|最終遷移 ns|線路/受端 Ω|負荷/結合 pF|駆動 mA|
|---|---:|---:|---:|---:|---:|---|---|---:|
|base|2|0|1.4|0|0.30|100/100|2/0.05|5|
|early|3|−0.25|1.2|−0.10|0.30|110/95|4/0.15|4|
|late|1|+0.25|1.6|+0.10|0.30|90/105|2/0.05|5|
|coupling|2|0|1.4|0|0.20|100/100|3/0.30|5|

## 判定

|設定G|全ON時の差動Low幅、基本条件|有効ch|
|---|---|---|
|1 ns|0.70〜0.78 ns|32/32|
|1.5 ns|1.21〜1.28 ns|32/32|
|2 ns|1.71〜1.78 ns|32/32|
|2.5 ns|2.21〜2.28 ns|32/32|
|3 ns|2.71〜2.78 ns|32/32|

- 基本条件でch 0〜31を1本ずつONにして1 ns設定を全通り検査した。全ONの最初のエッジ差は約180 ps。earlyの1 nsはOR段で合体。2 nsはORを通るが+100 mVの再交差で不合格。32 ch実装前に入力の相対時刻と反射の両方を評価する。
- 偶数ON、1 ns設定時のOFFピークは基本−136 mV、強結合−99.4 mV。後者は16本中12本が−100 mVを超過し、+100 mV到達は0本。送端に330 Ω差動を追加し両バイアスを620 Ωに変えると同条件で−111 mV、16本のONは分離。earlyの2 nsは引き続き不合格。余裕が小さく抵抗は未確定。偶数ONの24条件で10 psと5 psの時間刻みを比較し合否変化なし、最大幅差10.33 ps。
- 37回のマスク切替を論理シフト＋一括更新で検査。OE遷移は仮のガウス形、chごとに20 psずらした局所的な過渡モデル。波形をLowで止めて切替時の最大値−134 mV。High中に全OFF→偶数ONのように切替えると新規ONの位置で不要な上昇が発生し得る。LMKの有効化・無効化時間は最大1 µs。組の終了後に停止し、ラッチ後5 µs待って再開する案。5 µsは制御上の余裕で、ICの起動過渡を実測した値ではない。
- FPGA-proxy行は仮の3.5 mA、遷移300 ps、ch差5 ps刻みで同じ線路を駆動した比較用。実製品の速度を裏付けるシミュレーションではない。[Spartan-7 −2の送信仕様](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Performance-Characteristics) は1250 Mb/s。1 Gb/sで1 ns刻みを狙う。Vivadoでの32対配置配線、受端での測定が必要。

## 価格

[compare.py](compare.py) で1ドル150円、同じ発注台数、同じ[共通費](../../budget.csv)を使用。共通費は電源等14〜28、KEL 7〜20、基板7〜17、実装2〜6、ケース10〜24、ケーブル14〜27米ドル。初期費・版・フィーダーとX線費は[JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-price)を参考に予備計上。MCU案はQFN等の検査引当を1〜5個分と仮定。税、送料、設計工数、余剰部材、支給品手数料を含まない。取扱店混在の参考価格で全点JLC実装は未確認。

|5台時の主要IC|1台の数量|参考単価 USD|
|---|---:|---:|
|[STM32G474CBT6](https://www.lcsc.com/product-image/C730123.html)|1|3.7529|
|[MC100EPT22DTG](https://www.digikey.com/en/products/detail/onsemi/MC100EPT22DTG/918729)|1|11.66|
|[MC100EP05DG](https://www.lcsc.com/product-detail/C897710.html)|1|10.9702|
|[LMK1D1204RGTR](https://www.lcsc.com/product-detail/C2985730.html)|1|5.8402|
|[LMK1D1208PRHAR](https://www.digikey.com/en/products/detail/texas-instruments/LMK1D1208PRHAR/15853984)|4|12.104（20個調達、2台時は15.32）|
|74HC595相当（仮）|4|0.25|
|比較用 [XC7S15-2FTGB196C](https://jlcpcb.com/partdetail/XC7S15-2FTGB196C/C1521909)|1|43.802|

|台数|MCU完成品概算 円/台|FPGA完成品概算 円/台|
|---|---:|---:|
|2|27,349〜40,828|19,744〜32,239|
|5|22,523〜34,625|16,847〜27,965|

## 再計算

sim/fast32 で実行。Python 3.13、NumPy、SciPy、Matplotlib。外部のモデルファイルは不要。

~~~powershell
../.venv/Scripts/python bus.py
../.venv/Scripts/python compare.py
~~~
