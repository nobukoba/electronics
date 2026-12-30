# Rev C ・ SMA 実装仕様

**J1 を実装、J2 は DNP（未実装）。** [共通版](../) と同じ基板。J2 の穴は残す。SMA 版の実装にはこのフォルダの BOM と CPL を対で使用する。試作前のデータで、製造審査・実測・発注は未実施。

![SMA 仕様](closed.png)
![信号ピンがある裏面](assembly.png)

## 設計と組立

[KiCad 10 プロジェクト](PP417-C-SMA-KiCad.zip) ・ [回路図](circuit.pdf) ・ [表面](top.png) ・ [裏面](bottom.png) ・ [基板 STEP](board.step) ・ [組立 STEP](PP417-C-SMA.step) ・ [FreeCAD](PP417-C-SMA.FCStd) ・ [内部](open.png)

- [下ケース](../cad/fit/base-draft.stl) と [SMA 専用蓋](../cad/fit/lid-sma.stl) を使用。J1 は [BAT WIRELESS BWSMA-KE-P001](https://jlcpcb.com/partdetail/BatWireless-BWSMA_KEP001/C496550)、標準極性、50 Ω メス。[機械図 p.6](https://datasheet.lcsc.com/datasheet/pdf/7c879a63da0ce2c4dfeca5bcba605d6f.pdf#page=6) を基に形状を簡略化。ねじ山、BT1、電池、ねじ頭は位置確認用。
- 基板左端から9.5 mm、ケースから7.7 mm突出。信号5を裏面の OUT、外導体1〜4を両面の SHIELD に接続。SHIELD は電池正極で、VEE とは絶縁する。基板厚公称1.6 mm、端子溝1.7 mm。実装前に板厚と端子溝の公差を確認。
- KiCad の ERC・DRC・未配線・回路図不一致各0件。共通版との配線・穴・パッド・外形照合済み。FreeCAD 26.3 で45立体を再読込し、実装基板とケースの体積干渉なし。端子から下ケースまで0.325 mm、蓋まで0.475 mm。造形公差・はんだ・プラグの締結は試作で確認。
- 電池を外して J1 の取付けと導通、外導体と中心間の短絡の有無を確認。通電後は受信器側を50 Ωで終端し、負荷検出、波形、反射を評価する。[解析モデルと試験条件](../README.md#評価と費用) は共通版の J1 条件。

## JLCPCB 確認用

[基板・実装データ一式](PP417-C-SMA-review.zip) ・ [単板Gerber](PP417-C-SMA-single-DRAFT.zip) ・ [BOM](BOM-C-SMA.csv) ・ [CPL](CPL-C-SMA.csv) ・ [品番一覧](parts-C-SMA.csv)

部品は12種類19点、電池本体は別。Standard PCBA 両面。J1 はウェーブはんだ登録。ペースト開口なし。CPL は表から見た左下原点、J1 はランド中心 X=2.300、Y=12.400 mm、Bottom、KiCad 0°。JLC側で機械原点や回転が異なる可能性あり。プレビューで端子の向き、裏面の信号ピン、部品の重心、J1用の面付け間隔、分割手順を確認。共通版の2 mm間隔の面付けで先にはんだ付けすると隣の基板と干渉する。JLCに分割後の取付け可否を確認し、不可なら共通版の18点のみ実装し分割後にJ1を手付けする。レビュー用ZIPは展開し、中のGerber ZIP・BOM・CPLをそれぞれ使用する。

## 再生成

Rev C ディレクトリで python design/sma.py を実行し、FreeCAD で [sma.FCMacro](sma.FCMacro) を実行。既存の生成物を上書きする。KiCad 10 公式3Dライブラリの R、C、SOT-23-5 モデルを使用。[KiCad ライブラリ](https://www.kicad.org/libraries/license/) 参照。J1、BT1の位置確認用モデルはプロジェクトZIPに同梱。
