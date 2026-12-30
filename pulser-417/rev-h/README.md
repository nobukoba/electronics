# Rev H · CR2032を維持した小型版

**試作前、未発注。** 50 Ωで約−100 mVのPMT模擬信号を想定。発注データはRev Hで統一する。Rev Gの基板やケースとの混用は不可。

[TIモデルによる波形解析と再現手順](../rev-g/ti/) ・ [Rev H単発モデル](../rev-g/ti/rev-h.cir)

![TI比較](../rev-g/ti/comparison.png)

[Rev G](../rev-g/)からC11を8.2 pFから18 pF（C1647）に変更した。TIの典型モデルで3 V、50 Ω、付加容量3 pFを仮定。振幅97.74 mV、絶対ピーク−99.30 mV、半値幅3.56 ns、負方向0.79 ns、復帰6.47 ns。電池2.7〜3.2 Vで振幅84.0〜105.5 mV。白は論文図から読み取った規格化波形。試作で負方向の時間と振幅を優先して確認し、C11は15、18、22 pFを比較する。外導体は電池プラス。高電圧が重畳された検出器端子には接続しない。

## 機構

電池中心を基板左端から19.9→18.5 mmに移し、右側の回路と取付穴を1.4 mm移動した。基板長32.5→31 mm、ケース長36→34 mm。前後壁厚1 mm、左右の長辺側も1 mm。造形と基板寸法の公差、強度を試作で確認する。電池クリップの幅方向のランドは端から端まで23.77 mmあり、24.8 mmの基板幅をほぼ使い切る。端子を一方に限定してもこの幅は変わらない。共通底と共通基板のまま、LEMOだけ低いふたを選べる。

|BAT WIRELESS BWSMA-KWE-Z001|LEMO EPL.00.250.NTN|
|---|---|
|![SMA](docs/closed-sma.png)|![LEMO](docs/closed-lemo.png)|
|![SMA内部](docs/open-sma.png)|![LEMO内部](docs/open-lemo.png)|
|[FreeCAD](cad/fit/PP417-fit-sma.FCStd) · [STEP](cad/fit/fit-sma.step)|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd) · [STEP](cad/fit/fit-lemo.step)|
|全長39.90 × 幅28 × 最大高さ16.50 mm|全長42.44 × 幅28 × 最大高さ13.95 mm|

[回路図 PDF](docs/circuit.pdf) ・ [KiCad 10 一式](docs/PP417-H-KiCad.zip) ・ [基板表](docs/top.png) ・ [基板裏](docs/bottom.png) ・ [単板 Gerber とドリル](gerber/PP417-H-single-DRAFT.zip)

## JLCPCB 実装データ

|仕上げ|部品表|座標|J1|
|---|---|---|---|
|標準 SMA|[BOM](assembly/BOM-H-SMA.csv)|[CPL](assembly/CPL-H-SMA.csv)|23点中1点。表、左下原点、X4.10 Y12.40 mm、180°|
|LEMO または分割後の手付け|[BOM](assembly/BOM-H-LEMO-DNP-J1.csv)|[CPL](assembly/CPL-H-LEMO-DNP-J1.csv)|J1を除いた22点。分割してから表に挿入、裏からはんだ付け|

- [JLCPCB C496551](https://jlcpcb.com/partdetail/C496551) は 50 Ω、Extended、Wave Soldering。確認時は購入可能。両面 Standard PCBA で表に電池クリップと SMA、裏に21点を想定。電池は組立後に入れる。JLC の配置プレビューでは **J1のねじ先が左端から7.4 mm突き出す** ことを確認する。EasyEDA 部品の右向き基準から180°回転した。実装工場の回転基準は要確認。
- PCB 31 × 24.8 × 1.6 mm、FR-4、2層、1 oz、電池接点は ENIG、ビア両面テント。単板 Gerber は確認用。実装前の面付けでは端子突き出しと治具に十分な空間を確保し、前端にタブを置かない。例として同方向2列3行、列間10 mm、行間2 mm、左余白10 mm、他辺各5 mmで87 × 88.4 mm。端子の通る部分はルータで抜く。工場の面付け、部品在庫、ウェーブはんだ・選択はんだ可否、費用の確認が必要。

## ナット干渉検査

[計算結果](cad/nut-check.csv) ・ [大きめのナット回転範囲を重ねた STEP](cad/fit/nut-sweep.step) ・ [検査コード](cad/build.py)

[Radiall SMA カタログ p.8-7](https://atta.szlcsc.com/upload/public/pdf/source/20250415/303CE94CA2681462DF4383F89177861E.pdf#page=7) の PLUG と JACK を基準にした。ケーブルは同資料の RG174 / RG316 用ストレートプラグ R125 172 000 などの標準形状を想定。対辺8 mmの六角の回転直径は 16 / √3 mm。ジャック先端からナット端までの入り込みを A 最大3.43 + Q 最大1.98 = 5.41 mm とした。ケース突出量は 14.5 − 3.0 − 4.1 − 1.50 = 5.90 mm。平らな前面だと軸方向の余裕は0.49 mm。

前面の幅12.4 mmを開け、ふたの端子カバーを前面から1.55 mm後退させた。軸高はケース底から11.50 mm。軸に沿って外から締結位置まで全回転角を含む円柱と、底・ふた・PCB・ねじ頭との交差体積と最短距離を Open CASCADE で計算した。

|ナット回転径|入り込み|底まで|ふたまで|PCBまで|最小隙間|
|---|---|---|---|---|---|
|9.238 mm|5.41 mm|1.805 mm|1.656 mm|2.671 mm|1.66 mm|
|10 mm|6 mm|1.356 mm|1.201 mm|1.980 mm|1.20 mm|

いずれも公称位置で干渉なし。ケーブル個別の防水ブーツ、トルクレンチ、斜め挿入、造形誤差と端子の傾きは含まない。ねじ山は表示用の環で、嵌合規格そのものは検査していない。実際のケーブルで手締めと取り外しを確認する。

## 共通端子とケース

- [BAT WIRELESS 図面 p.6](https://www.lcsc.com/datasheet/lcsc_datasheet_2310171703_BAT-WIRELESS-BWSMA-KWE-Z001_C496551.pdf#page=6) と [LEMO 図面](https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf) を参照。Rev H は C496551 のフットプリントに合わせ **中央5が OUT、四隅1〜4は SHIELD**。Rev D と番号が異なる。外側穴は5.10 mm角、全5穴の指定径1.40 mm、ランド径2.20 mm。SMA角ピン0.90 mmの対角は1.273 mm。めっき後の実効穴径と部品公差を確認する。LEMO の5.08 mm角とは各軸片側0.01 mmずれる。SMA脚先と底の公称隙間は0.40 mm。はんだ突起を確認して必要なら電池を外した状態で脚を整える。
- **LEMO は穴が大きい。** KiCad 標準の穴径0.85 mmに対し、共通穴では細いピンに遊びが出る。[任意の位置決め治具](cad/fit/guide-lemo.stl) を平面側を下に置き、基板表を下にして端面をストッパに当て、筒を溝に載せる。浮きと傾きを確認して対角2点を仮付け、治具を外して仕上げる。樹脂の耐熱性に注意。治具は穴の充填や強度を保証しない。試作で濡れ上がり、導通、挿抜強度を確認するまで量産保留。
- JLC3DP の PA12 を想定。[共通底](cad/fit/base-common.stl) と [共通高さのふた](cad/fit/lid-sma.stl) 各1個。LEMO 専用なら [低いふた](cad/fit/lid-lemo.stl) に変更可。ケース本体34 × 28 × 11.4 mm、端子部のみ高くした。軸高は基板上面から SMA 6.40、LEMO 3.50 mm。開口は共通。SMA は基板固定。ケーブルの締付け荷重に注意。
- 端子取付済み基板を上から入れ、CR2032 の＋を上にしてふたをかぶせる。樹脂用 M2 × 10 mm ねじ4本、下穴1.7 mm想定。造形公差、ボス割れ、ねじ長さ、ケーブル相手側、はんだ突起と電池交換は現物で確認する。**外導体は電池プラスと同電位。VEE は電池マイナスで、接地しない。**

## 費用と検証範囲

[概算表](assembly/budget.csv) は1ドル150円、12台で共通部約3,117円/台。C496551 の10〜29個時の掲載単価 $0.4042 と追加1品種分 $1.53/ロットを見込み、SMA約3,197円/台。[LEMO 10個時の参考 $16.662](https://www.digikey.com/en/products/detail/lemo/EPL-00-250-NTN/2786110) 込み約5,617円/台。Rev F の固定費モデルを流用し、ケース $4、ねじと電池 $1.50 を仮置き。追加送料、税、最低購入数、端子実装工賃、専用治具と面付け変更分は未計上。未見積もり。

- KiCad 10.0.9 で ERC、DRC、未配線、回路図との不一致は各0。59ピンのネット、実装座標と発注コードを照合。SMA は寸法図から作成した簡略モデル。LEMO の形状は [KiCad 公式3Dライブラリ](https://gitlab.com/kicad/libraries/kicad-packages3D) を使用し、配置と回転を変更。[ライセンス](https://www.kicad.org/libraries/license/)。電池クリップ、ねじ頭と裏面部品は包絡形状。各専用ふたでモデル間の体積干渉、挿入途中4高さ、STEP再読込とSTLの閉じを検査。
- 再生成時は pcb/J1.step を先に用意する（cad/build.py で生成）。このディレクトリから Python で design/schematic.py、design/board.py の順。kicad-cli pcb drc --refill-zones --save-board pcb/pulser-417.kicad_pcb の後に design/verify.py を実行。cadquery-ocp-novtk と KiCad 10 STEP ライブラリで cad/build.py、cad/fixture.py を実行し、FreeCAD で cad/fit.FCMacro を実行する。../rev-g/ti/run.py は NGSPICE 環境変数で実行ファイルを指定可。assembly/budget.py で概算を再計算できる。
