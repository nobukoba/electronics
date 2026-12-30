**[Rev H ・ 34 mmケースとTI公式モデルによる解析](../rev-h/)**

# Rev G · プラスチックシンチレータ＋PMT模擬パルサー

**設計試作版、未発注。** 50 Ω入力で約−100 mVのアナログパルスを出す。従来の [Rev F NIM出力](../rev-f/) と [Rev F PMT版](../rev-f/pmt/fit/) を保持。Rev G は実装と銅箔パターンを変更しており、Rev Fの基板や部品表とは混用しない。

![PM4とRev FとRev G](spice/comparison.png)

白は Wieczorek et al. (2017) [Fig. 9](https://doi.org/10.1371/journal.pone.0186728.g009) のPM4を[数値化したデータ](../rev-f/pmt/fit/measured/)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。J-PETシンチと浜松R9800の10万信号の平均で、論文の規格化波形を振幅100 mVに換算した。実際の検出器の振幅は未指定。橙と緑はngspiceの計算値で、原点は各波形の負方向半値時刻、基線を差し引いた。PM4の後半の肩には差が残る。

|電池3 V、50 Ω|PM4読取|Rev F PMT|Rev G|
|---|---:|---:|---:|
|基線からの振幅 mV|100に換算|98.55|101.39|
|負方向10→90% ns|1.36|2.48|1.40|
|半値幅 ns|3.45|3.97|3.47|
|復帰90→10% ns|6.22|4.39|6.19|
|負の電荷量 pC|8.45|8.57|8.59|
|波形RMSE mV|基準|8.61|2.65|

[時系列](spice/traces.csv) ・ [計算値](spice/metrics.csv) ・ [探索した7,056組](spice/search.csv) ・ [単発モデル](spice/rev-g.cir)

## 回路

- U1、U2は従来のSchmitt NAND。U3を[TI SN74LVC1G38DCKR](https://www.ti.com/lit/ds/symlink/sn74lvc1g38.pdf)（[JLC C485079](https://jlcpcb.com/partdetail/C485079)、SC70-5）に変更。U3はオープンドレインで、R2 1 kΩとC2 22 pFにより出力を負パルスの時間より長く低レベルに保つ。
- C11 8.2 pFで出力の変化速度を抑え、C10 5.6 pFで負方向の変化を取り出す。R5 470 Ω、R6 56 Ω、C9 10 pFと50 Ω終端で振幅と復帰を調整する。R7 22 kΩでゆっくり再充電し、復帰時の正パルスを抑制。負荷検出用のC7、R3、R4、C6は維持。
- [51 µs解析](spice/recovery.cir) の[結果](spice/recovery.txt)では、静止時−1.43 mV、負ピーク約−102.8 mV、戻りの最大は絶対値で約＋0.49 mV（基線から＋1.92 mV）。クロックの反対側エッジ付近で大きな二次パルスは見られなかった。AC結合のため校正用電荷源には使わない。

## 解析の限界と試作時の確認

[従来と同じ誤差関数](../rev-f/pmt/fit/)でR5、R6、C9、C10、C11を選んだ。入力は10 kHzのクロックを仮定。実際の発振周波数、起動、電池寿命はこの解析の対象外。公称は5 ps刻み指定、探索と公差解析は15 ps。比較に使ったデータは目標の設定にも用いており、実機による独立検証は未実施。

- [モンテカルロ解析](spice/spread.csv) は各1,000回、独立一様、シード417。R2〜R7 ±1%、C2・C6・C9 ±5%、C7 ±10%、C10・C11 ±0.25 pFを仮定。3 Vの中央90%は振幅99.76〜102.91 mV、幅3.37〜3.55 ns。[電池電圧](spice/battery.csv)も2.7〜3.2 Vで振ると93.54〜106.52 mVと3.33〜3.58 ns。ICは固定。製造保証範囲ではない。
- **U3の動特性は未校正。** 24 mAを仮の電流上限、等価抵抗15 Ω、出力寄生4 pF、内部時定数0.4 nsと置いた簡易モデル。24 mAは実際の瞬間電流制限値を意味しない。[感度試験](spice/driver.csv) で上限16〜48 mA、寄生2〜6 pF、時定数0.2〜0.6 nsとすると負方向時間は0.72〜2.35 ns。実配線、ケーブル損失、IC特性、温度や電源降下で差が出る。特にC10周辺の寄生に注意。
- 試作では電池電圧を記録し、50 Ω同軸と50 Ω入力で負方向の半値をトリガにする。二重終端、検出器の高圧重畳端子への接続を避ける。帯域1 GHz以上、5 GS/s以上を推奨。U3に通常の受動プローブを当てると負荷容量で波形が変わるためJ1で測る。速すぎる場合はC11を増やし、遅ければ減らす。続いてC10とR5で復帰と振幅を再調整する。
- 再計算には隣のrev-f/pmt/fitとそのmeasuredフォルダが必要。Python、NumPy 2、Pillow、ngspice 41で python spice/sweep.py、python spice/analyze.py、python spice/plot.py の順に実行する。ngspice -b spice/recovery.cir で再充電を確認する。



 同じ基板の J1 に直角 SMA または LEMO 00 を1個だけ表から挿し、裏ではんだ付けする。差し替え時は5か所のはんだ除去が必要。出力の分岐と交換パネルは廃止した。既定の KiCad 表示は SMA。

|BAT WIRELESS BWSMA-KWE-Z001|LEMO EPL.00.250.NTN|
|---|---|
|![SMA](docs/closed-sma.png)|![LEMO](docs/closed-lemo.png)|
|![SMA内部](docs/open-sma.png)|![LEMO内部](docs/open-lemo.png)|
|[FreeCAD](cad/fit/PP417-fit-sma.FCStd) · [STEP](cad/fit/fit-sma.step)|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd) · [STEP](cad/fit/fit-lemo.step)|
|全長41.65 × 幅28 × 最大高さ16.50 mm|全長44.19 × 幅28 × 最大高さ13.95 mm|

[回路図 PDF](docs/circuit.pdf) ・ [KiCad 10 一式](docs/PP417-G-KiCad.zip) ・ [基板表](docs/top.png) ・ [基板裏](docs/bottom.png) ・ [単板 Gerber とドリル](gerber/PP417-G-single-DRAFT.zip)

## JLCPCB 実装データ

|仕上げ|部品表|座標|J1|
|---|---|---|---|
|標準 SMA|[BOM](assembly/BOM-G-SMA.csv)|[CPL](assembly/CPL-G-SMA.csv)|23点中1点。表、左下原点、X4.10 Y12.40 mm、180°|
|LEMO または分割後の手付け|[BOM](assembly/BOM-G-LEMO-DNP-J1.csv)|[CPL](assembly/CPL-G-LEMO-DNP-J1.csv)|J1を除いた22点。分割してから表に挿入、裏からはんだ付け|

- [JLCPCB C496551](https://jlcpcb.com/partdetail/C496551) は 50 Ω、Extended、Wave Soldering。確認時は購入可能。両面 Standard PCBA で表に電池クリップと SMA、裏に21点を想定。電池は組立後に入れる。JLC の配置プレビューでは **J1のねじ先が左端から7.4 mm突き出す** ことを確認する。EasyEDA 部品の右向き基準から180°回転した。実装工場の回転基準は要確認。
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

- [BAT WIRELESS 図面 p.6](https://www.lcsc.com/datasheet/lcsc_datasheet_2310171703_BAT-WIRELESS-BWSMA-KWE-Z001_C496551.pdf#page=6) と [LEMO 図面](https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf) を参照。Rev G は C496551 のフットプリントに合わせ **中央5が OUT、四隅1〜4は SHIELD**。Rev D と番号が異なる。外側穴は5.10 mm角、全5穴の指定径1.40 mm、ランド径2.20 mm。SMA角ピン0.90 mmの対角は1.273 mm。めっき後の実効穴径と部品公差を確認する。LEMO の5.08 mm角とは各軸片側0.01 mmずれる。SMA脚先と底の公称隙間は0.40 mm。はんだ突起を確認して必要なら電池を外した状態で脚を整える。
- **LEMO は穴が大きい。** KiCad 標準の穴径0.85 mmに対し、共通穴では細いピンに遊びが出る。[任意の位置決め治具](cad/fit/guide-lemo.stl) を平面側を下に置き、基板表を下にして端面をストッパに当て、筒を溝に載せる。浮きと傾きを確認して対角2点を仮付け、治具を外して仕上げる。樹脂の耐熱性に注意。治具は穴の充填や強度を保証しない。試作で濡れ上がり、導通、挿抜強度を確認するまで量産保留。
- JLC3DP の PA12 を想定。[共通底](cad/fit/base-common.stl) と [共通高さのふた](cad/fit/lid-sma.stl) 各1個。LEMO 専用なら [低いふた](cad/fit/lid-lemo.stl) に変更可。ケース本体36 × 28 × 11.4 mm、端子部のみ高くした。軸高は基板上面から SMA 6.40、LEMO 3.50 mm。開口は共通。SMA は基板固定。ケーブルの締付け荷重に注意。
- 端子取付済み基板を上から入れ、CR2032 の＋を上にしてふたをかぶせる。樹脂用 M2 × 10 mm ねじ4本、下穴1.7 mm想定。造形公差、ボス割れ、ねじ長さ、ケーブル相手側、はんだ突起と電池交換は現物で確認する。**外導体は電池プラスと同電位。VEE は電池マイナスで、接地しない。**

## 費用と検証範囲

[概算表](assembly/budget.csv) は1ドル150円、12台で共通部約3,116円/台。C496551 の10〜29個時の掲載単価 $0.4042 と追加1品種分 $1.53/ロットを見込み、SMA約3,196円/台。[LEMO 10個時の参考 $16.662](https://www.digikey.com/en/products/detail/lemo/EPL-00-250-NTN/2786110) 込み約5,615円/台。Rev F の固定費モデルを流用し、ケース $4、ねじと電池 $1.50 を仮置き。追加送料、税、最低購入数、端子実装工賃、専用治具と面付け変更分は未計上。未見積もり。

- KiCad 10.0.9 で ERC、DRC、未配線、回路図との不一致は各0。59ピンのネット、実装座標と発注コードを照合。SMA は寸法図から作成した簡略モデル。LEMO の形状は [KiCad 公式3Dライブラリ](https://gitlab.com/kicad/libraries/kicad-packages3D) を使用し、配置と回転を変更。[ライセンス](https://www.kicad.org/libraries/license/)。電池クリップ、ねじ頭と裏面部品は包絡形状。各専用ふたでモデル間の体積干渉、挿入途中4高さ、STEP再読込とSTLの閉じを検査。
- 再生成時は pcb/J1.step を先に用意する（cad/build.py で生成）。このディレクトリから Python で design/schematic.py、design/board.py の順。kicad-cli pcb drc --refill-zones --save-board pcb/pulser-417.kicad_pcb の後に design/verify.py を実行。cadquery-ocp-novtk と KiCad 10 STEP ライブラリで cad/build.py、cad/fixture.py を実行し、FreeCAD で cad/fit.FCMacro を実行する。spice/analyze.py は NGSPICE 環境変数で実行ファイルを指定可。assembly/budget.py で概算を再計算できる。
