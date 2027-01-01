# 基板単体の見積もり

[QUOTE-11.zip](SG32-RevA-QUOTE-11.zip) ・ [照合用SHA256](SG32-RevA-QUOTE-11.sha256) ・ [FPGA設計確認](../design/README.md#fpga-review)

90 × 72 mm、6層、1.6 mm。Gerber 11枚とExcellon 1本。PTHは長穴を含む459レコード、NPTHは外形GM1の閉円8個。BOM、CPL、ペースト、ネットリストを含めない。[第11版の3Mコネクタ実装・見積](quote-11.md)　J1調達・DFM確認待ち。発注保留。

旧QUOTE-01はXH仕様。基板直付け版はQUOTE-11を使用する。[J3のJLCPCB候補](https://jlcpcb.com/partdetail/C3096093)は見積に含む。実在庫、端子番号、めっき長穴2.0 × 1.0 mmの加工公差、実装方向を確認する。

## 修正と再見積もり

1. JLCPCBから指摘が来たら、対象のQUOTE番号、層、座標、指摘値、必要値、スクリーンショットを同じ番号のフォルダに保存。外形と長穴、0.20/0.40 mmビア、BGAレジスト、内層の線幅・間隔、両面のシルクを確認する。
2. 積層と銅厚を確定し、L4とL6を別々に差動100 Ωで再計算。線幅変更は引き出しとペア間隔へ反映。設計元を修正し、[再生成手順](../design/README.md)を実施。LVDS経路、積層、部材が変われば受端波形を再検証。
3. rev-aから下記を実行。保存した設計を検査し、次の連番に出力する。外形検査は現行の四辺・寸法を前提とする。既存のZIPは残す。

~~~powershell
& 'C:/Program Files/KiCad/10.0/bin/python.exe' design/quote.py
~~~

# JLCPCB実装ゲート　未承認

- [BOM](../assembly/BOM-A-DRAFT.csv)は36種類126点。全点に候補コードを設定。候補コードは在庫、互換性、価格、実装承認を意味しない。抵抗・コンデンサの一部はttl2nim-4ch-type-cの部品表を流用。電圧、精度、実効容量、温度特性を再照合する。
- J1は3M P50E-068P1-SR1-EA（C17320603）。欠品のため[後付け用のBOMとCPL](quote-11.md)も用意。正規品と[支給条件](https://jlcpcb.com/help/article/consignment-part-terms-conditions)、TH実装、固定治具と波はんだ／手付けの可否を一括確認。別シリーズの同極数品に置換しない。J3もTH、J2はシールド脚を要確認。
- [CPL](../assembly/CPL-A-DRAFT.csv)は左下原点、mm、部品面、KiCad角度の暫定値。フットプリント原点を使用しており、J1は実装中心と異なる。J3は樹脂本体中心を原点とし、0°で背面向き。QUOTE-11ではGerber、ドリル、[JLC用CPL](../assembly/CPL-JLC-DRAFT.csv)を左下原点に統一し、J3とICのライブラリ差を補正した。JLC側で必ず1番ピン、角度、中心、極性を突合する。TPと固定穴は除外。
- J2は[KiCadライブラリ](https://gitlab.com/kicad/libraries/kicad-footprints)のConnector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontalから派生。[CC BY-SA 4.0とKiCad例外](https://www.kicad.org/libraries/license/)を適用。NPTHから0.1944 mmだった重複GNDパッドA1/B12とB1/A12をローカルY -3.68から-3.76 mmへ移動。寸法維持。推奨ランドとの差と接合余裕、重複開口のCAM処理を確認。
- [基板製造条件](https://jlcpcb.com/capabilities/pcb-capabilities)に合わせ積層、インピーダンス、穴公差、ビアとソルダーマスク、BGA X線検査を確認。配線変更のたびにERC、DRC、端子照合を再実行し、表示確認済みのGerber、ドリル、BOM、CPLのみ発注候補とする。


## FPGAの調達候補

現行BOMはXC7S15-2FTGB196C。代替候補[XC7S6-2FTGB196C / C5367455](https://jlcpcb.com/partdetail/AMDXILINX-XC7S62FTGB196C/C5367455)はJLCPCBのExtended品でX線検査対象。実装時の在庫と単価は未確認。発注前にBOM・基板の型番・書込ファイルを一致させる。J1は入庫後にモデルを再照合。
