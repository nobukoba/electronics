# Pocket Pulser 417 ・ Rev B

**交換式の試作設計。製造承認前。** 共通PCB 1枚、ケース上下、出力パネル1枚。SMAまたはLEMO 00のどちらかを装着する。外付け変換器、信号の分岐、パネル専用の基板やねじは使わない。

![組立状態（蓋を外した概略形状）](docs/assembly.png)

[KiCad 10 一式](docs/PP417-B-KiCad.zip) ｜ [回路図 PDF](docs/circuit.pdf) ｜ [PCB](pcb/pulser-417.kicad_pcb) ｜ [表](docs/top.png) ｜ [裏](docs/bottom.png) ｜ [単板 Gerber](gerber/PP417-B-single-DRAFT.zip)

|項目|固定 SMA [Rev A](../)|交換式 Rev B|
|---|---|---|
|基板|31.9 × 24.8|29.5 × 24.8 × 1.6 mm、面積 −7.5%|
|筐体、突起除く|36 × 28 × 13.7|45.5 × 28 × 13.6 mm|
|ねじ頭・端子込み概算|43.4 × 28 × 15.3|SMA 55.1 × 28 × 15.2、LEMO 48.7 × 28 × 15.2 mm|
|基板実装部品の参考額|$1.3404|$1.0367、外部端子代別|

端子の奥行きと結線空間を追加したため筐体は長くなった。共通部品をまとめて発注し、必要な出力パネルのみ製作する。交換しない場合は固定 SMA 版の方が小さく安い。

## 部品と組立

|共用・選択|用意するもの|
|---|---|
|共用|[PA12 本体](cad/base-draft.stl)、[蓋](cad/lid-draft.stl)、M2 × 12 樹脂用ねじ4本（下穴 φ1.7 試案）、CR2032 1個、[基板部品](assembly/parts-B.csv)|
|SMA|[パネル](cad/panel-sma-draft.stl)、[Amphenol 901-9889-RFX](https://www.amphenolrf.com/en-us/part/901-9889-rfx/4105/)、専用同軸。[組立 STEP](cad/fit-sma.step)|
|LEMO 00|[パネル](cad/panel-lemo-draft.stl)、[LEMO ERA.00.250.CTL](https://www.lemo.com/int_en/solutions/specialties/00-nim-camac/era-00-250-ctl.html)、専用同軸。[組立 STEP](cad/fit-lemo.step)|

1. 各パネルは厚さ1.6 mm。端子を付属のナットで締結する。D穴は [SMA 図面](https://www.amphenolrf.com/en-us/assets/file/4065788977/) と [LEMO 図面](https://www.lemo.com/int_en/pdf/ERA.00.250.CTL.pdf) を基に造形余裕を仮定。SMA は径6.8、平取り後6.3、LEMO は径7.3、平取り後6.6 mm。先にパネル単体で回り止め、ねじの掛かり、相手プラグの挿抜を確認する。
2. [Hirose U.FL](https://www.hirose.com/en/product/document?clcode=CL0331-2401-0-00&documentid=ed_U.FL_CAT&documenttype=Catalog&lang=en&productname=U.FL%28A%29-LP-IN.OUT&series=U.FL) 片端加工済み50 Ω、外径1.13 mmのケーブルを候補とする。芯線をジャック中心、編組をシェルへ最短で接続し絶縁。組立治具上で位置を合わせて加工する。パネル外面からJ1中心まで16.75 mm。モデルの直線空間は SMA 7.15 mm、LEMO 3.05 mm。これは切断長ではない。ケーブル保持部、編組の結線、はんだ、被覆、軸高さの実寸を確認する。引っ張らずに接続できない場合は筐体延長が必要。
3. 電池を外し、ケース外で基板とパネルを位置決めしてJ1を垂直に嵌合する。基板とパネルを一緒に上から下ろす。パネルは溝と蓋で固定。電池はプラスを上に取り付ける。電池の横挿入が必要ならケース外で先に装着し、金属部との接触を避ける。蓋を4本で固定。下穴、ねじ頭、締付けと耐久は要試作。
4. 交換時は蓋を外し、電池を抜いて専用工具でJ1を垂直に外す。ケーブルを引かない。交換用パネルは端子とケーブルを結線済みで用意する。頻繁な交換を前提にせず、嵌合寿命を確認する。

**電池正極 = SHIELD = 測定基準。負極 VEE に接地クリップを付けない。** 受信側は直流50 Ω終端を1か所だけ使用。[回路と測定手順](../README.md#接続と評価) はRev Aと共通。

## JLC 実装と費用

[BOM](assembly/BOM-B.csv) ｜ [CPL](assembly/CPL-B.csv) ｜ [部品参考単価](assembly/prices-B.csv) ｜ [試算表](assembly/budget.csv)

- 両面 Standard PCBA、FR-4 2層 1 oz、ENIG、両面ビアテント。表は電池クリップと [J1 C88374](https://jlcpcb.com/partdetail/HRS_Hirose-U_FL_R_SMT_1_80/C88374)、裏17点。中央の電池接点はペーストなし。J1の信号1は基板を表から見て左、2と3はシールド。CPL は左下原点、J1中心 (3.95, 12.4) mm。実装プレビューでJ1とU1〜3の回転を照合する。
- 単板確認用。6面なら2列3行、間隔2 mm、外周5 mmで71 × 88.4 mmを想定。旧案の端子用中央溝が不要。[JLC 実装条件](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) と分割、タブ、電池端子の縁距離を確認してから面付けデータを作る。
- [試算スクリプト](assembly/budget.py) は1ドル150円、Rev A中央条件の固定費 $153.32、48接合、部品予備 $1、筐体とパネル $5、電池ねじ $1.50、同軸 $2 を仮定。端子は同一型番10個以上の参考単価 [SMA 1,235.60円](https://www.digikey.jp/en/products/detail/amphenol-rf/901-9889-RFX/272185)、[LEMO 2,362.40円](https://www.digikey.jp/ja/products/detail/lemo/ERA-00-250-CTL/3597395)。混載で各10個未満なら要再計算。12台で共通部分約3,509円、SMA約4,744円、LEMO約5,871円。追加送料、税、端子結線・最終組立工賃は別。外部端子と短尺同軸のJLC調達、結線作業は未確認。

## 検証と再生成

KiCad 10.0.9 で ERC、DRC、未接続、回路図不一致は各0件。49端子、19部品、12品番照合。CADは閉じたSTL、STEP再読込、簡略形状間の体積干渉と垂直組込途中4位置を確認。CAD上の端子は占有領域で、はんだやねじ山、公差を含まない。LEMOナット周辺は上下余裕が約0.35 mmのため要実測。

[ngspice 41](spice/revb-edge.cir) は [Rev Aの発振モデル](../spice/reva-rate.cir) と別の出力モデル。両端各1 pF、直列1 nH、50 Ω線路80 psを仮定し、3 V時 −0.781 V、半値幅7.89 ns。[感度計算](spice/results/revb-edge.csv) は実コネクタの測定値を使っていない。両仕様で立上り、反射、振幅、負荷検出、電池低下時の動作を実測する。

このディレクトリで [KiCad再生成手順](../design/README.md) の最初の4コマンドを実行する。出力は上書きされる。CAD は cadquery-ocp-novtk 8.0.1.2.0、図は Pillow と NumPy、解析は NGSPICE に実行ファイルを指定。

~~~sh
python cad/build.py
python cad/preview.py
python spice/revb.py
python assembly/budget.py
~~~
