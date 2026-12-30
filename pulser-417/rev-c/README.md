# Pocket Pulser 417 ・ Rev C

**[選定済みの SMA 実装版（J1 実装・J2 未実装）](sma/) はこちら。** 実装用 BOM と CPL は SMA 版のものを使用。

**はんだ付けで選ぶ1出力。試作前、未発注。** 同じ基板で J1 SMA または J2 LEMO 00 の片方だけを取り付ける。U.FL、内部ケーブル、交換パネルを省いた。両方を結線すると負荷と波形が変わる。電池を抜いてから端子を交換する。

[ブラウザ3D](cad/viewer.html) はダウンロードして Edge / Chrome で開く。蓋の取り外し、回転、拡大、Rev B との比較が可能。

|SMA|LEMO 00|
|---|---|
|![SMA](docs/closed-sma.png)|![LEMO](docs/closed-lemo.png)|
|![SMA 内部](docs/open-sma.png)|![LEMO 内部](docs/open-lemo.png)|
|[FreeCAD](cad/fit/PP417-fit-sma.FCStd) ・ [Fusion 用 STEP](cad/fit/fit-sma.step)|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd) ・ [Fusion 用 STEP](cad/fit/fit-lemo.step)|
|[標準下ケース](cad/fit/base-draft.stl) ＋ [上側の隙間を塞ぐ蓋](cad/fit/lid-sma.stl)|[下側の隙間を塞ぐケース](cad/fit/base-lemo.stl) ＋ [標準蓋](cad/fit/lid-draft.stl)|

両端子に対応する共通筐体を1組だけ用意するなら **標準下ケース＋標準蓋**。上下に隙間が残る。専用の下ケースと専用の蓋を同時に使わない。端子の高さが異なるため開口が塞がる。

## 基板と組立

[KiCad 10 プロジェクト](docs/PP417-C-KiCad.zip) ・ [回路図PDF](docs/circuit.pdf) ・ [基板](pcb/pulser-417.kicad_pcb) ・ [単板Gerber](gerber/PP417-C-single-DRAFT.zip) ・ [BOM](assembly/BOM-C.csv) ・ [CPL](assembly/CPL-C.csv) ・ [部品リスト](assembly/parts-C.csv) ・ [選択端子](assembly/select-one.csv)

- PCB 35.7 × 24.8 mm、FR-4 1.6 mm、2層、1 oz、ENIG、ビア両面テント。両面 Standard PCBA。CPL は表から見た左下原点。JLC 実装は表の電池クリップ1点と裏面17点の計11種類。KiCadの回路図・基板には選択端子を両方記載し、実装用 BOM/CPL からは両方を除外した。KiCad標準の一括出力で置き換えない。
- J1 は [BAT WIRELESS BWSMA-KE-P001 / C496550](https://www.lcsc.com/product-image/C496550.html)。[取付図 p.6](https://datasheet.lcsc.com/datasheet/pdf/7c879a63da0ce2c4dfeca5bcba605d6f.pdf#page=6) 参照。左端を挟み、裏面の5が信号、表裏4本はシールド。仕上がり板厚と端子溝1.7 mmの公差に注意。ペーストなし。
- J2 は [EPL.00.250.NTN](https://www.lemo.com/int_en/solutions/specialties/00-nim-camac/epl-00-250-ntn.html)。表から挿入。中心 (8.0,12.4) mm は信号1、周囲の5.08 mm角の4穴はシールド。穴径0.85 mm、ランド1.4 mm。周囲は設計内の識別用に2〜5と採番。KiCad 10 の LEMO-EPL.00.250.NTN の配置を基に180度回転し、ランド径を変更した。3D形状は [KiCad公式ライブラリ](https://gitlab.com/kicad/libraries/kicad-packages3D) の同名STEPを使用。[ライセンス](https://www.kicad.org/libraries/license/)。
- 単板データは確認用。2列3行、間隔2 mm、外周5 mmで83.4 × 88.4 mmの想定。端子を実装する前に分割する。J1の基板端には分割タブを配置しない。面付け、在庫、回転、銅箔端距離、端子の実装サービスは未承認。LEMOは別調達を想定。
- 筐体 39.2 × 28 × 15.7 mm。端子・ねじ頭込みで概算 SMA 46.9 × 28 × 17.3 mm、LEMO 43.44 × 28 × 17.3 mm。PA12 と M2 × 14 樹脂用ねじ4本を仮定。下穴径1.7 mm。基板・端子を上から入れ、蓋のボスで挟む。はんだフィレット、ねじ、造形収縮、挿抜時の負荷と電池交換は実機確認が必要。

## 評価と費用

KiCad 10.0.9 で ERC、DRC、未配線、回路図不一致各0件。56端子を照合。FreeCAD 26.3 で SMA 29立体、LEMO 26立体を再読込。簡略立体間の干渉、垂直挿入途中4位置、STL閉鎖を確認。電池ホルダーやSMA、ねじ頭は占有領域。KiCad 3D表示には J2 のみが現れる。

[ngspice 41](spice/revc-edge.cir) で J2 から J1 までを35 ps・80 Ωの線路と仮定。LEMO 時にはこの先が開放端になる。[18条件の解析](spice/results/revc-edge.csv) で3 V・50 Ωの中央条件は両方とも約 −0.781 V、半値幅7.89 ns。部品や基板の実測モデルではない。反射と端子の寄生を実測する。発振・検出は [Rev A](../README.md#接続と評価) と同じ。電池プラスが外導体。**VEEに接地クリップを接続しない。**

[参考試算](assembly/budget.csv) は1ドル150円、[旧予算](../assembly/) の固定費を11種類分に変更。部品参考額 $0.9362、予備 $1、ケース $4、ねじと電池 $1.50。SMA は旧参考値 $0.4042、[LEMOの10個単価](https://www.digikey.com/en/products/detail/lemo/EPL-00-250-NTN/2786110) は $16.662。12台同一仕様でSMA約3,084円、LEMO約5,523円／台。税、追加送料、手はんだ・組立工賃を除く。実見積もりではない。

## 再生成

このディレクトリから [KiCad手順](../design/README.md) の最初の4コマンドを実行する。その後 Python で cad/build.py、cad/exterior.py、spice/revc.py、assembly/budget.py を実行する。FreeCAD から cad/fit.FCMacro を実行。生成物は上書きされる。必要な環境は cadquery-ocp-novtk 8.0.1.2.0、KiCad 10 3Dライブラリ、ngspice。標準パス以外は KICAD10_3DMODEL_DIR、KICAD_CLI、NGSPICE を指定。組立モデルは形状確認用。編集元は design と cad/build.py。

## 参考・初期外観案（旧寸法、製造不可）

下記の39 mmモデルは初期の外観案。現行の組立データにはページ先頭のリンクを使用する。


![Rev C と Rev B の同一縮尺比較](cad/exterior.png)

[回転できる3Dビューア](cad/viewer.html) はファイルをダウンロードして Edge または Chrome で開く。ドラッグで回転、ホイールで拡大縮小。表示データは埋め込みで外部通信なし。

|モデル|SMA|LEMO 00|
|---|---|---|
|Rev C 外観検討|[STEP](cad/concept-sma.step)|[STEP](cad/concept-lemo.step)|
|Rev B 概略組立|[STEP](../rev-b/cad/fit-sma.step)|[STEP](../rev-b/cad/fit-lemo.step)|

Rev C は外形 39 × 28 × 14 mm を仮定。端子やねじ頭を除いた値。共通ケースから一方の端子だけを出す。外観用のねじ頭と端子は簡略形状。端子のねじ山は表示用の環。色はビューア上の配色。基板・端子後端・電池・ねじボスは含まない。フットプリント共存、開口、固定、内部干渉は未検証。製造には使わない。

Autodesk Fusion は [STEP 読込に対応](https://www.autodesk.com/jp/support/technical/article/caas/sfdcarticles/sfdcarticles/JPN/File-formats-supported-by-Fusion-360.html)。ファイルの「開く」から対象の STEP を選択。ソリッドとして形状を確認できる。Fusion のフィーチャ履歴は含まれない。Fusion 実機では未確認。

再生成は cadquery-ocp-novtk 8.0.1.2.0、NumPy、Pillow をインストールし、このディレクトリで python cad/exterior.py --concept を実行。Rev B の STEP も使用。生成時に Rev C の書出し前後でソリッド数と体積を照合する。

### 初期外観の FreeCAD 26.3

[SMA 版](cad/PP417-C-sma.FCStd) ｜ [LEMO 00 版](cad/PP417-C-lemo.FCStd)

FCStd は単独で開ける。ツリーの「01 寸法」で CaseLength、CaseWidth、PortDiameter を mm 単位で変更すると、ケース、蓋、開口やねじ位置に反映する。端子自体の形は固定。部品を選択してスペースキーで表示を切り替える。39 × 28 mm から 41 × 29 mm に変更して再計算し、元の寸法に戻して保存・再読込を確認した。外観検討用である。

[再生成マクロ](cad/pulser.FCMacro) は同じフォルダの2つの概念 STEP を参照し、FCStd を上書きする。編集したモデルは別名で保存してから実行する。
