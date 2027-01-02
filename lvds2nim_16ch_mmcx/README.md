# 16CH LVDS to Fast NIM

**[最新の試作検討版 Trial S / ケースR18](trial-S/README.md)** ・ [設計ZIP](trial-S/TrialS-review.zip) ・ [旧Trial Lの記録](handoff/README.md)　以下は旧版 Stock F の資料です。

基板 Rev L-F（Stock F）と背面の電源端子周りを改良したケース R2。試作用設計で、実機未評価です。

![背面の34ピン入力、USB-C、DCジャック](rear.png)
![正面のMMCX出力16個](front.png)
![実装面とRCNPロゴ](inside.png)

## 設計と製造

- [KiCad 10 プロジェクト](lvds16.kicad_pro) ・ [回路図](lvds16.kicad_sch) ・ [基板](lvds16.kicad_pcb) ・ [回路図解説 PDF](reading.pdf)。編集にはこのフォルダ全体を取得してください。
- [製造用Gerberとドリル](LVDS16-StockF.zip) ・ [BOM](BOM-stock-review.csv) ・ [実装座標](CPL-E3.csv)。実装座標は E3 と共通。表シルクは [製造時の仕上がり](silk.png) を参照。再出力は Windows で gerber、silktrim フォルダを用意して make.ps1 を実行します。
- [ケース R2 一式と組立STEP](StockF-Case-R2.zip) ・ [ふたSTL](case/jlc3dp/cover.stl) ・ [底STL](case/jlc3dp/tray.stl)。寸法は 122.2 × 54.35 × 21.8 mm。必ず同じ版の上下を組み合わせます。
- [ケース寸法とプラグの想定](case/notes.md) ・ [干渉検査82項目](case/checks.csv)。ケースの再生成には Python、OCP、VTK、Shapely 2 が必要です。case 内で housing.py を実行すると造形データを上書きします。linked.step は干渉確認用の基板形状です。

## 評価と試作前の確認

[総合評価 PDF](review.pdf) ・ [解析コードと結果](StockF-analysis.zip) ・ [ERC](erc.txt) ・ [DRC](drc.txt) ・ [ピン照合表](pincheck.csv)

50 Ω終端、1 m同軸の16ch同時動作モデルで、出力約 −0.784 V、立ち下がり約 0.99 ns。10 ps RMS 以下は目標で、まだ実測していません。3D電磁界解析は CH8 を励振した出力部のモデルです。全列モデルは収束目標未達です。ケース R2 は機構の干渉を再確認し、電磁界の再解析は行っていません。

JLCDFM の記録は表シルク変更前のものです。製造前に最新GerberのDFM、USB-C長穴、実装方向、部品在庫を再確認してください。34ピン入力は汎用IDC C79866で、ヒロセケーブルの現物嵌合と極性は未確認です。電源プラグも現物で確認してください。

解析用のTIモデルは別途必要です。解析ZIP内のREADMEにある旧版比較用のディレクトリ、検査原票、旧版設計は本スナップショットに含めていません。

[ファイルのSHA-256一覧](SHA256SUMS)

## JLCDFM と KiCad

[共通手順](../JLCDFM.md) ・ [パルサーの検査・修正例](../pulser-417/design/jlcdfm/) ・ [適用済みのルール](lvds16.kicad_dru) ・ [現在の DRC](drc.txt)。追加後はエラー 0、J3 シールド脚と C14・R12 の間隔警告 4 件。評価 PDF の DRC はルール追加前。
