# M62M　ステンシル比較とJLCDFM再検査

**100 µm分割案は不採用。** 採用候補は [原版](M62M-gerber.zip) の開口。発注前にJLCPCBでの版厚と実装工程の確認が必要。原版と別版を混ぜないこと。

|同一BOM・CPLで検査|PCB Danger|PCB Warning|SMT Danger|SMT Warning|
|---|---:|---:|---:|---:|
|原版|0|51|0|2|
|100 µm分割案|0|51|74|2|

両方とも31/31品種照合。11ファイルのうち差はF.Pasteのみ。[各層のハッシュ](layers.csv)。別版はDPYとRPWの開口を縮小、RPW中央を2分割し、J9シールド開口を除いた。実装検査画面で内側端14件、左端28件、右端28件、重なり4件。U2・U3の重なり表示は0.41。銅箔・マスク・穴位置が同一でも、開口の変更で自動判定が変わった。警告と実際の印刷不良の対応は不明。判定除外はしていない。

## 工場確認の候補

原版のD2～D13・U2・U3の44開口を局所80 µm、残り212開口を100 µmとする案を優先。段差の加工余白を確認できていないため工場承認が必要。全面80 µmだと他の部品も供給量が20%減るので自動で切り替えない。[JLCPCB単体ステンシルの仕様](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)では80 µmは有償。PCBA工程で使用できるかは未確認。JLCDFMでは版厚・転写率は検証できない。

|原版の1開口当たり|設計80 µm|設計100 µm|TI例100 µm|
|---|---:|---:|---:|
|DPY|14.52 nL|18.15 nL|14.79 nL|
|RPW角|23.85 nL|29.81 nL|24.72 nL|
|RPW側面|13.63 nL|17.04 nL|14.79 nL|
|RPW中央|62.76 nL|78.45 nL|58.93 nL|

[群別体積](volume.csv) と [全開口](paste.csv)。面積×版厚の幾何体積。転写率80%の例では局所80 µmでTIの幾何体積の約74～85%まで低下する。初品はSPIで各電極の供給量を確認。J9のシールド脚4本は原版100 µmで各172 nLだが穴の充填を保証できない。J10の5本を含め追加はんだの可否と、J1～J8の穴を塞がない工程が必要。

## 工場への確認文案（未送信）

Please review the original M62M-gerber.zip with the matching BOM and CPL. Can you retain the original apertures and use 80 µm locally at D2–D13 and U2/U3, with 100 µm elsewhere? If the step clearance is insufficient, please propose a print process and send the final aperture drawing and thickness for approval. Please confirm SPI coverage and inspection of the central U2/U3 joints, supplemental solder for the four J9 shield tabs, assembly of all five J10 pins, and protection of J1–J8 holes for later manual soldering. Please confirm plated-slot fit, panel clearance for the overhanging connectors, and any added cost before production.
