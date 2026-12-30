**[PMT模擬版の部品最適化・モンテカルロ解析と実装データ](pmt/fit/)**

# Pocket Pulser 417 · Rev F

[PMTアナログ試験用の別実装（約−100 mV、50 Ω）](pmt/)

**試作前、未発注。** 回路と PCB を更新。Rev E のケース、端子位置、電池、両面実装を維持した。

![ngspice comparison, simulated only](spice/results/compare.png)

## 417 の公開資料から決めた波形

[Lage ほか、Phys. Med. Biol. 55、p.4306](https://iopscience.iop.org/article/10.1088/0031-9155/55/15/007/pdf#page=17) が Phillips Scientific Model 417 を明記し、10 kHz、800 mV、幅6 ns、立ち上がり1.5 ns と報告している。[Jefferson Lab の試験記録 p.1](https://hallaweb.jlab.org/wiki/images/f/f7/Modified_PS706_Tests.pdf#page=1) は減衰器を使う試験で 5 ns FWHM、1.1 V の記述がある。メーカー保証値と実機の波形データは確認できていない。前者を設計の目安とし、測定定義は本設計で下表のように決めた。

|3 V、50 Ω終端|目標|Rev E 解析|Rev F 解析|
|---|---:|---:|---:|
|負ピーク|−0.8 V|−0.781 V|−0.803 V|
|基線からの振幅|800 mV|779 mV|801 mV|
|半値幅|6 ns|7.89 ns|5.87 ns|
|負方向 10→90%|1.5 ns|0.87 ns|1.57 ns|
|復帰 90→10%|参考|0.83 ns|1.55 ns|

- R2 を330 Ωから180 Ωへ変更し、U2の遅延を短縮。R6を150 Ωから180 Ωへ変更して出力振幅を調整。両方とも [C22828](https://jlcpcb.com/partdetail/C22828) を使用。R6と並列に [C9 18 pF C0G](https://jlcpcb.com/partdetail/C1647) を追加し、エッジを調整した。Rev E の製造ファイルとは混用しない。
- [波形 CSV](spice/results/waveforms.csv) ・ [条件別測定値](spice/results/metrics.csv) ・ [周期計算](spice/results/rate.csv) ・ [解析コード](spice/revf.py)。ngspice と Python、NumPy、Pillow で再生成。比較用に隣の rev-e/spice も必要。時間軸は入力クロックと5 nsのケーブル遅延を含む。横軸を合わせるためのシフトや実測波形の合成はしていない。
- [過渡解析](spice/revf-edge.cir) はゲート遅延3.5 ns、出力抵抗15 Ω、配線等価2 nHと1 pF、出力スルー時定数0.4 nsを仮定した簡易モデル。入力の繰返しは固定。[発振解析](spice/revf-rate.cir) は別の低速モデルで9.93 kHz、周期100.7 µs。メーカー素子モデル、実配線抽出、実機データによる校正は未実施。
- 感度の例として電池2.7〜3.2 Vでピーク−0.723〜−0.856 V、ゲート遅延2.5〜4.5 nsで幅4.88〜6.87 ns。各要因を別々に変えた結果で、保証範囲ではない。

## 初回試作の測定

出力を短い50 Ω同軸でオシロスコープの50 Ω入力に直結する。二重終端を避け、外導体は電池プラスへ接続する。3 Vで帯域1 GHz以上、5 GS/s以上を推奨。負エッジでトリガし、直前の基線からピークまでを100%として10%、50%、90%の交差時刻を測る。短い時間軸で波形とリンギング、長い時間軸で周期を確認する。幅が広ければR2を120 Ω、狭ければ220 Ωで再評価する（計算上5.07 / 6.41 ns）。エッジが遅ければC9を15 pFで再評価する。電池電圧、ケーブル長、端子、測定器の帯域を記録する。

## 機構

 同じ基板の J1 に直角 SMA または LEMO 00 を1個だけ表から挿し、裏ではんだ付けする。差し替え時は5か所のはんだ除去が必要。出力の分岐と交換パネルは廃止した。既定の KiCad 表示は SMA。

|BAT WIRELESS BWSMA-KWE-Z001|LEMO EPL.00.250.NTN|
|---|---|
|![SMA](docs/closed-sma.png)|![LEMO](docs/closed-lemo.png)|
|![SMA内部](docs/open-sma.png)|![LEMO内部](docs/open-lemo.png)|
|[FreeCAD](cad/fit/PP417-fit-sma.FCStd) · [STEP](cad/fit/fit-sma.step)|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd) · [STEP](cad/fit/fit-lemo.step)|
|全長41.65 × 幅28 × 最大高さ16.50 mm|全長44.19 × 幅28 × 最大高さ13.95 mm|

[回路図 PDF](docs/circuit.pdf) ・ [KiCad 10 一式](docs/PP417-F-KiCad.zip) ・ [基板表](docs/top.png) ・ [基板裏](docs/bottom.png) ・ [単板 Gerber とドリル](gerber/PP417-F-single-DRAFT.zip)

## JLCPCB 実装データ

|仕上げ|部品表|座標|J1|
|---|---|---|---|
|標準 SMA|[BOM](assembly/BOM-F-SMA.csv)|[CPL](assembly/CPL-F-SMA.csv)|20点中1点。表、左下原点、X4.10 Y12.40 mm、180°|
|LEMO または分割後の手付け|[BOM](assembly/BOM-F-LEMO-DNP-J1.csv)|[CPL](assembly/CPL-F-LEMO-DNP-J1.csv)|J1を除いた19点。分割してから表に挿入、裏からはんだ付け|

- [JLCPCB C496551](https://jlcpcb.com/partdetail/C496551) は 50 Ω、Extended、Wave Soldering。確認時は購入可能。両面 Standard PCBA で表に電池クリップと SMA、裏に18点を想定。電池は組立後に入れる。JLC の配置プレビューでは **J1のねじ先が左端から7.4 mm突き出す** ことを確認する。EasyEDA 部品の右向き基準から180°回転した。実装工場の回転基準は要確認。
- PCB 32.5 × 24.8 × 1.6 mm、FR-4、2層、1 oz、電池接点は ENIG、ビア両面テント。単板 Gerber は確認用。実装前の面付けでは端子突き出しと治具に十分な空間を確保し、前端にタブを置かない。例として同方向2列3行、列間10 mm、行間2 mm、左余白10 mm、他辺各5 mmで90 × 88.4 mm。端子の通る部分はルータで抜く。工場の面付け、部品在庫、ウェーブはんだ・選択はんだ可否、費用の確認が必要。

## ナット干渉検査

[計算結果](cad/nut-check.csv) ・ [大きめのナット回転範囲を重ねた STEP](cad/fit/nut-sweep.step) ・ [検査コード](cad/build.py)

[Radiall SMA カタログ p.8-7](https://atta.szlcsc.com/upload/public/pdf/source/20250415/303CE94CA2681462DF4383F89177861E.pdf#page=7) の PLUG と JACK を基準にした。ケーブルは同資料の RG174 / RG316 用ストレートプラグ R125 172 000 などの標準形状を想定。対辺8 mmの六角の回転直径は 16 / √3 mm。ジャック先端からナット端までの入り込みを A 最大3.43 + Q 最大1.98 = 5.41 mm とした。ケース突出量は 14.5 − 3.0 − 4.1 − 1.75 = 5.65 mm。平らな前面だと軸方向の余裕は0.24 mm。

前面の幅12.4 mmを開け、ふたの端子カバーを前面から1.55 mm後退させた。軸高はケース底から11.50 mm。軸に沿って外から締結位置まで全回転角を含む円柱と、底・ふた・PCB・ねじ頭との交差体積と最短距離を Open CASCADE で計算した。

|ナット回転径|入り込み|底まで|ふたまで|PCBまで|最小隙間|
|---|---|---|---|---|---|
|9.238 mm|5.41 mm|1.754 mm|1.600 mm|2.671 mm|1.60 mm|
|10 mm|6 mm|1.356 mm|1.200 mm|1.980 mm|1.20 mm|

いずれも公称位置で干渉なし。ケーブル個別の防水ブーツ、トルクレンチ、斜め挿入、造形誤差と端子の傾きは含まない。ねじ山は表示用の環で、嵌合規格そのものは検査していない。実際のケーブルで手締めと取り外しを確認する。

## 共通端子とケース

- [BAT WIRELESS 図面 p.6](https://www.lcsc.com/datasheet/lcsc_datasheet_2310171703_BAT-WIRELESS-BWSMA-KWE-Z001_C496551.pdf#page=6) と [LEMO 図面](https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf) を参照。Rev F は C496551 のフットプリントに合わせ **中央5が OUT、四隅1〜4は SHIELD**。Rev D と番号が異なる。外側穴は5.10 mm角、全5穴の指定径1.40 mm、ランド径2.20 mm。SMA角ピン0.90 mmの対角は1.273 mm。めっき後の実効穴径と部品公差を確認する。LEMO の5.08 mm角とは各軸片側0.01 mmずれる。SMA脚先と底の公称隙間は0.40 mm。はんだ突起を確認して必要なら電池を外した状態で脚を整える。
- **LEMO は穴が大きい。** KiCad 標準の穴径0.85 mmに対し、共通穴では細いピンに遊びが出る。[任意の位置決め治具](cad/fit/guide-lemo.stl) を平面側を下に置き、基板表を下にして端面をストッパに当て、筒を溝に載せる。浮きと傾きを確認して対角2点を仮付け、治具を外して仕上げる。樹脂の耐熱性に注意。治具は穴の充填や強度を保証しない。試作で濡れ上がり、導通、挿抜強度を確認するまで量産保留。
- JLC3DP の PA12 を想定。[共通底](cad/fit/base-common.stl) と [共通高さのふた](cad/fit/lid-sma.stl) 各1個。LEMO 専用なら [低いふた](cad/fit/lid-lemo.stl) に変更可。ケース本体36 × 28 × 11.4 mm、端子部のみ高くした。軸高は基板上面から SMA 6.40、LEMO 3.50 mm。開口は共通。SMA は基板固定。ケーブルの締付け荷重に注意。
- 端子取付済み基板を上から入れ、CR2032 の＋を上にしてふたをかぶせる。樹脂用 M2 × 10 mm ねじ4本、下穴1.7 mm想定。造形公差、ボス割れ、ねじ長さ、ケーブル相手側、はんだ突起と電池交換は現物で確認する。**外導体は電池プラスと同電位。VEE は電池マイナスで、接地しない。**

## 費用と検証範囲

[概算表](assembly/budget.csv) は1ドル150円、12台で共通部約3,026円/台。C496551 の10〜29個時の掲載単価 $0.4042 と追加1品種分 $1.53/ロットを見込み、SMA約3,106円/台。[LEMO 10個時の参考 $16.662](https://www.digikey.com/en/products/detail/lemo/EPL-00-250-NTN/2786110) 込み約5,525円/台。Rev E の共通費を流用し、ケース $4、ねじと電池 $1.50 を仮置き。追加送料、税、最低購入数、端子実装工賃、専用治具と面付け変更分は未計上。未見積もり。

- KiCad 10.0.9 で ERC、DRC、未配線、回路図との不一致は各0。53ピンのネット、実装座標と発注コードを照合。SMA は寸法図から作成した簡略モデル。LEMO の形状は [KiCad 公式3Dライブラリ](https://gitlab.com/kicad/libraries/kicad-packages3D) を使用し、配置と回転を変更。[ライセンス](https://www.kicad.org/libraries/license/)。電池クリップ、ねじ頭と裏面部品は包絡形状。各専用ふたでモデル間の体積干渉、挿入途中4高さ、STEP再読込とSTLの閉じを検査。
- 再生成時は pcb/J1.step を先に用意する（cad/build.py で生成）。このディレクトリから Python で design/schematic.py、design/board.py の順。kicad-cli pcb drc --refill-zones --save-board pcb/pulser-417.kicad_pcb の後に design/verify.py を実行。cadquery-ocp-novtk と KiCad 10 STEP ライブラリで cad/build.py、cad/fixture.py を実行し、FreeCAD で cad/fit.FCMacro を実行する。spice/revf.py は NGSPICE 環境変数で実行ファイルを指定可。assembly/budget.py で概算を再計算できる。
