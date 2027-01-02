# ROUTE9 六角シルク版の再検査　2027-01-03 00時台 JST

[今回のJLCDFM](https://jlcdfm.com/viewer?pcbUploadFileId=662295209527803906) でPCBとSMTを実行。基板は f9c0915、75×50 mm。発注なし。

![実装面](top.png)
![裏面](bottom.png)

KiCad 10の正投影。手付けのJ1を含む完成イメージ。J1・J3・U1・Y1は簡略モデル。製造時のインク抜きと実際のはんだ形状は再現していない。[四隅の最終Gerber](../spacers.png)。再生成はこのディレクトリで python render.py、kicad-cli pcb render --side top --width 2100 --height 1620 --quality high --zoom 1.1 -o top.png display.kicad_pcb を実行。裏面はtopをbottomに置換。

## 入力 SHA-256

- SG32-FIT50-ROUTE9-DFM-ONLY.zip　d33b602c218591bfd06b5b0fb78742fbd0522e509a2a3c37bbf40540fdad8526
- BOM-without-J1.csv　5f6a56b839700186fe92baa330d02949b711abd293e0a7d8330f2c150412bb26
- CPL-FIT50.csv　a70db4086901287bf992cf2df8b229e91e0e95578850492037b5b22cde81bd62

銅箔は表、In1〜4、裏の順。検査用のPTHドリルと外形層に含めたNPTH 8穴。工場用の分離ドリル版とは別。BOM 39品種検出、39品種照合。CPL 138点、上面のみ。KELは除外。Save & Close後に同じジョブでSMT検査を実行。サイトの配置プレビューは画像取得タイムアウトで目視未確認。

## 画面転記

数字はDanger / Warning / Goodの表示件数。全ゼロ項目は省略。集計には表示件数の上限がある。

|PCB|Danger|Warning|Good|
|---|---:|---:|---:|
|BGA pad|0|50|0|
|Trace spacing（2行）|0|152|8|
|Trace width（2行）|0|300|0|
|Pad spacing（2行）|0|12|438|
|Plated through-hole to trace clearance|0|0|150|
|Annular ring|0|300|0|
|tht to smd|0|17|33|
|Soldermask bridge|0|0|50|
|Solder mask opening exposing trace|0|0|50|
|Silkscreen to pad|0|0|50|
|Silkscreen to hole|0|0|54|
|Silkscreen line width|0|0|100|
|Slot width check|0|4|3|
|計|0|835|936|

前回は0 / 835 / 898。シルク線幅のGoodが62→100。

|SMT|Danger|Warning|Good|詳細画面の総結果数|
|---|---:|---:|---:|---:|
|Component collision warning|0|0|2| |
|Component spacing|0|0|50| |
|Component to board edge distance|0|0|8| |
|Pin inner edge|50|0|0|202|
|Pin outer edge|50|0|0|196|
|Pin left edge|50|0|0|196|
|Pin right edge|50|0|0|196|
|Lead area overlapping pad|50|0|0|202|
|計|250|0|60| |

前回と同じ表示合計。各先頭50件はすべてU1、四方向0.05 mm、面積比0.64。総結果数には表示外の結果を含み、250個の不良端子を意味しない。前回のD1の指摘解消は確認できない。U1の推奨ランド寸法は維持し、実装可否は工場確認待ち。
