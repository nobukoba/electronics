# Pocket Pulser 417 · Rev D

**試作前、未発注。** 同じ基板の J1 に直角 SMA または LEMO 00 を1個だけ表から挿し、裏ではんだ付けする。差し替え時は5か所のはんだ除去が必要。出力の分岐と交換パネルは廃止した。既定の KiCad 表示は SMA。

|Molex 73251-2200|LEMO EPL.00.250.NTN|
|---|---|
|![SMA](docs/closed-sma.png)|![LEMO](docs/closed-lemo.png)|
|![SMA内部](docs/open-sma.png)|![LEMO内部](docs/open-lemo.png)|
|[FreeCAD](cad/fit/PP417-fit-sma.FCStd) · [STEP](cad/fit/fit-sma.step)|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd) · [STEP](cad/fit/fit-lemo.step)|
|全長46.65 × 幅28 × 最大高さ17.40 mm|全長44.19 × 幅28 × 最大高さ13.95 mm|

[回路図 PDF](docs/circuit.pdf) ・ [KiCad 10 一式](docs/PP417-D-KiCad.zip) ・ [基板表](docs/top.png) ・ [基板裏](docs/bottom.png) ・ [単板 Gerber とドリル](gerber/PP417-D-single-DRAFT.zip)

## 発注の切り分け

1. 標準案は [BOM-D](assembly/BOM-D.csv) と [CPL-D](assembly/CPL-D.csv)。J1を除く11種類18点で両面 Standard PCBA を想定。表に BT1、裏に17点。電池は後入れ。CPL は表から見た左下原点、mm。KiCad 標準出力には J1 が入るため置換しない。
2. [JLCPCB C7471467](https://jlcpcb.com/partdetail/C7471467) は 73251-2200、50 Ω、Wave Soldering の登録あり。確認時は購入不可、予約可能数0。メーカーの生産終了を意味するとは限らない。[別途調達の可否](https://jlcpcb.com/help/article/pcba-parts-sourcing-instruction)とスルーホール実装、回転、分割前の突き出しをJLCに確認できた場合に限り [BOM-HOLD](assembly/BOM-D-Molex-HOLD.csv) と [CPL-HOLD](assembly/CPL-D-Molex-HOLD.csv) をペアで検討する。LEMO の JLC 調達も未確認。
3. 32.5 × 24.8 mm、FR-4 1.6 mm、2層、1 oz、電池接点は ENIG、ビア両面テント。Rev C より面積約9%減。単板はレビュー用。2列3行、間隔2 mm、外周各5 mm なら 77 × 88.4 mm。前端にタブを置かず、分割後に端子を装着する。面付け、銅箔端距離、部品在庫と向きは工場未承認。

## 端子とケース

- [Molex 図面](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/732/73251/732512200_sd.pdf) と [LEMO 図面](https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf) を参照。J1 中心は左端から4.10 mm、幅の中央12.40 mm。中央1が OUT、5.08 mm角の四隅2〜5は SHIELD。5穴ともランド径2.30、PTH径1.60 mm。SMAの最小穴径1.50 mmがめっき後も確保されるか確認する。
- **LEMO は穴が大きい。** KiCad 標準の穴径0.85 mmに対し、共通穴では細いピンに遊びが出る。[任意の位置決め治具](cad/fit/guide-lemo.stl) を平面側を下に置き、基板表を下にして端面をストッパに当て、筒を溝に載せる。浮きと傾きを確認して対角2点を仮付け、治具を外して仕上げる。樹脂の耐熱性に注意。治具は穴の充填や強度を保証しない。試作で濡れ上がり、導通、挿抜強度を確認するまで量産保留。
- JLC3DP の PA12 を想定。[共通底](cad/fit/base-common.stl) と [共通高さのふた](cad/fit/lid-sma.stl) 各1個。LEMO 専用なら [低いふた](cad/fit/lid-lemo.stl) に変更可。ケース本体36 × 28 × 11.4 mm、端子部のみ高くした。軸高は基板上面から SMA 6.35、LEMO 3.50 mm。開口は共通。SMA は付属ナットなしの基板固定。ケーブルの締付け荷重に注意。
- 端子取付済み基板を上から入れ、CR2032 の＋を上にしてふたをかぶせる。樹脂用 M2 × 10 mm ねじ4本、下穴1.7 mm想定。造形公差、ボス割れ、ねじ長さ、ケーブル相手側、はんだ突起と電池交換は現物で確認する。**外導体は電池プラスと同電位。VEE は電池マイナスで、接地しない。**

## 費用と検証範囲

[概算表](assembly/budget.csv) は1ドル150円、12台で共通部約3,024円/台。[Molex 単品参考 $5.71](https://www.mouser.com/en/ProductDetail/Molex/73251-2200?qs=UWfdUHhsSi7qHsCRqCfVnw%3D%3D) 込み約3,880円、[LEMO 10個時の参考 $16.662](https://www.digikey.com/en/products/detail/lemo/EPL-00-250-NTN/2786110) 込み約5,523円。Rev C の参考部品費・固定費を流用し、ケース $4、ねじと電池 $1.50 を仮置き。追加送料、税、治具、手作業、特別調達を除く。見積もり未取得。

- KiCad 10.0.9 で ERC、DRC、未配線、回路図との不一致は各0。51ピンのネット、実装座標と発注コードを照合。端子の形状は [KiCad 公式3Dライブラリ](https://gitlab.com/kicad/libraries/kicad-packages3D) を使用し、配置と回転を変更。[ライセンス](https://www.kicad.org/libraries/license/)。電池クリップ、ねじ頭と裏面部品は包絡形状。各専用ふたでモデル間の体積干渉、挿入途中4高さ、STEP再読込とSTLの閉じを検査。
- [ngspice 結果](spice/results/revd-edge.csv) は3 V、50 Ω、仮定2 nH・1 pFで約−0.781 V、半値幅7.89 ns。単一端子の簡易モデル。発振周期は入力で与えており、端子固有特性、起動、消費電流、実機波形は未検証。
- 再生成はこのディレクトリから Python で design/schematic.py、design/board.py の順。kicad-cli pcb drc --refill-zones --save-board pcb/pulser-417.kicad_pcb の後に design/verify.py を実行。cadquery-ocp-novtk と KiCad 10 STEP ライブラリで cad/build.py、cad/fixture.py を実行し、FreeCAD で cad/fit.FCMacro を実行する。spice/revd.py は NGSPICE 環境変数で実行ファイルを指定可。assembly/budget.py で概算を再計算できる。
