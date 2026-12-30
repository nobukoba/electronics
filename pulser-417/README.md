# 携帯型 NIM パルサー 417 開発メモ

**Rev 2・構想検証用。製造不可。** Phillips Scientific Model 417 を参照した独自設計。純正回路や機構の複製ではない。出力は 50 Ω。小型化のため [SMA 両面実装案](cad/sma/) と [費用試算](assembly/) を追加。以下の Rev 2 は LEMO 00 の比較案。

## ファイル案内

|目的|場所|内容|
|---|---|---|
|波形を調べる|[spice](spice/)|ngspice 回路、解析スクリプト、[波形と集計値](spice/results/)|
|回路図を編集する|[schematics](schematics/)|KiCad 回路図の予定地|
|基板を設計する|[pcb](pcb/)|基板外形、取付穴。部品配置と配線は未着手|
|ケースを設計する|[cad](cad/)|[生成スクリプト](cad/build.py)、[CNC 切削](cad/cnc/)、[MJF 造形](cad/mjf/)|
|基板を発注する|[gerber](gerber/)|Gerber とドリルの出力先。未出力|
|部品実装を依頼する|[assembly](assembly/)|BOM と部品配置データの出力先。未出力|
|寸法を比較する|[docs](docs/)|外形の比較図|

以下のコマンドは pulser-417 直下で実行する。

## 波形と電源

|項目|初期設計|根拠・確度|
|---|---|---|
|繰返し|10 kHz（周期 100 µs）|[実験発表資料](https://indico.fysik.su.se/event/3930/contributions/4793/attachments/2453/2729/VLVnT13_Bourlis.pdf#page=6) に型番あり|
|振幅・幅|50 Ω で −0.8 V、FWHM 8 ns|[Physics 341 §6.4](https://studyres.com/doc/7926061/chapter-6--speed-of-light) は Phillips 製と明記。417 か未確認|
|エッジ|約 1.5 ns を目標|[UNAM 論文](https://tesiunamdocumentos.dgb.unam.mx/ptd2009/agosto/0646582/0646582.pdf#page=64) では振幅 900 mV。測定条件の確認が必要|
|電源|CR2032 と 3.3 V 昇圧案|[PREX 実験記録](https://prex.jlab.org/wiki/index.php/DAQ_Testing/20181102) は電池動作。種類・電圧は未確認|
|自動停止|直流抵抗 50 Ω 以下で発振する機能を検討|上記教材による。検出電流による直流オフセットと短絡時挙動を検証する|

## 出力回路案

10 kHz 発振 → 片エッジだけを抽出するワンショット → アイドル High の反転バッファ → 85 Ω → 4.7 nF 直列 → 出力。出力から GND に 100 Ω。受信端で 50 Ω 終端を一つだけ使用する。バッファ候補は [SN74LVC1G04](https://www.ti.com/lit/ds/symlink/sn74lvc1g04.pdf)。駆動抵抗を 15 Ω と仮定すると中域の出力抵抗は (85+15) ∥ 100 = 50 Ω。負荷電流は約 16.5 mA、バッファの瞬時電流は約 24.75 mA。実際の出力特性、最小パルス幅、電源変動と温度依存性を確認して定数を選ぶ。

[SPICE 回路案](spice/output.cir) は 5 ns の片道遅延を含む。ngspice 41 で実行済み。Python、NumPy、Pillow を用意し、環境変数 NGSPICE に実行ファイルの絶対パスを設定して python spice/simulate.py を実行すると、[波形](spice/results/wave.png)と[結果](spice/results/results.csv)を再生成できる。比較計算は伝送線路の自動ブレークポイントを抑制し、80 ns まで最大 10 ps 刻みで解析。20 ps と比較したピーク差は全条件で 0.02 mV 未満。公称 50 Ω で −0.824 V、半値幅 7.99 ns。負荷は純抵抗で、実測器の入力容量は含まない。[独立した計算](spice/check.py) は整合負荷と 1 ns のランプを仮定。3.2〜3.4 V、駆動抵抗 5〜25 Ω、容量 ±20% の 27 条件でピークは −0.918〜−0.744 V。幅は入力で与えた値で、発振・整形回路の精度を検証していない。寄生成分、起動時の正パルス、電池交換時の過渡応答、負荷検出はモデル外。出力ミュートを検討する。

## 小型案 Rev 2（mm）

[組立検討 STEP](cad/cnc/fit-draft.step) は空間確認用。電池・ホルダー、電子部品、端子、ねじ頭は近似形状。これらを加工しないこと。417 純正の寸法は未確認。

![同縮尺の外形比較。内部は模式図](docs/size.png)

|対象|Rev 1|Rev 2|
|---|---|---|
|[本体](cad/cnc/base-draft.step) と [蓋](cad/cnc/lid-draft.step)|52 × 32 × 16|41 × 28 × 14|
|端子とねじ頭を含む外接寸法（仮）|56 × 32 × 17.6|45 × 28 × 15.6|
|[基板外形](pcb/outline.kicad_pcb)|35 × 26 × 1.0|25.5 × 24.8 × 1.0|

- 前面 X=0、底面 Z=0。前壁 1.5、他の壁と底 1.2、蓋 1.4。内隅 R1.5 に対する基板後端の公称隙間は 0.196。ねじの遊び、基板外形公差と加工誤差の合算前。角落としと支持部の工具逃げを検討する。
- [裸基板](cad/cnc/board-draft.step) の下面 Z=5。φ2.3 NPTH 4 個。前側は基板専用の M2、後側は高さ 6.6 のスペーサーを介して蓋と共締め。蓋前側は独立 M2。ねじ軸・ねじ山は省略。下穴 φ1.6。実際のねじ長と有効深さは要確認。
- 上面は [CR2032](https://energy.panasonic.com/dam/master/pdf/en/datasheet/lithium/CR2032_Datasheet_EN.pdf) の占有域 φ20.4 と [Keystone 3034](https://jlcpcb.com/partdetail/Keystone-3034/C5199422) の金具・ランドの仮領域 16.6 × 24 × 4.4 を重ねた。[カタログ](https://www.keystone-europe.com/wp-content/uploads/2025/08/battery-clips-contacts-holders.pdf) 参照。ねじ頭まで最小 0.3。電池脱着には基板取り外しが必要になる可能性がある。下面の回路領域は 24 × 15 × 3、底まで 0.8。実装配置、接続、電池絶縁、昇圧回路は未検証。
- [LEMO ERA.00.250.CTL 図面 p.3](https://www.lemo.com/int_en/pdf/ERA.00.250.CTL.pdf) の L=15、B=10.3、M7×0.5 を参照。中心 Y=14、Z=7、仮穴 φ7.2。端子後端の余裕を含め X=13 まで占有、基板前端は X=13.5。実際の突出量、回り止め形状、端子のはんだ接続と帰路は要設計。

## 再生成

Python 3.12 で pip install cadquery-ocp-novtk==8.0.1.2.0 を実行後、python cad/build.py で STEP と基板外形を上書きする。配線用基板は別名で保存すること。検査対象はソリッドの妥当性、STEP 再読込み時の体積差、近似形状を含む全ペアの相互干渉。python spice/check.py で出力の概算を再現可能。

## 製造までの残作業

1. 電池・ホルダーの適合を確認し、負荷検出方式を選定。電源、発振、整形、出力の回路図を作成。電池寿命とパルス幅のばらつきを評価。
2. JLC の部品番号、在庫、実装対応を確認する。LEMO 端子の調達と筐体配線、電池・ねじの手配、最終組立と検査は別途見積もりが必要。JLC 一括対応は未確認。
3. 基板スタックアップと 50 Ω 配線を決定。KiCad で ERC/DRC、部品を含む機構照合。[JLCPCB の実装資料](https://jlcpcb.com/blog/files-needed-for-pcb-assembly) に合わせて Gerber、ドリル、BOM、CPL を出力。
4. [JLCCNC の設計指針](https://jlccnc.com/help/article/cnc-machining-design-guideline) に沿いねじ・公差・表面処理を図示。正式 STEP と照合。
5. 試作後、50 Ω 同軸と 50 Ω 入力の広帯域オシロで振幅、半値幅、エッジ、反射、繰返しを測定。未接続、接続時、短絡、低電池時も試験。

## 3D プリント試作

[JLC3DP 用 PA12 版の STL と検討事項](cad/mjf/README.md) を追加。CNC 版と同じ基板を使用する。再生成は python cad/build.py --mjf。
