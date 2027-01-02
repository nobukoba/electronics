# SG32 Rev A　設計中・発注不可

**[Q20 実装検査と修正候補](jlcpcba/q20/)**　L4のビア、J2・J3の実装位置を修正。PCB Danger 0、SMTのU1・J2は工場確認待ち。下のQ19は旧見積もり。

**[第19版・5 V起動対策、KEL取付条件と2台の見積もり](jlcpcba/quote-19.md)**　[基板とケースの原寸図](assembly/KEL-fit-A4.pdf) ｜ [ケース](case/) ｜ [波形](si32/)。J1は手持ち品。工場実装はその他133点。発注保留。旧版よりこの指定を優先。

[32ch同時駆動の回路解析・J1の3D FDTD・全波形判定](si32/README.md)　重負荷では1 nsが全ch未達。実測は2 nsから。

[基板直付けDCジャックの背面図](case/rear.svg) ｜ [見積もり第13版](jlcpcba/SG32-RevA-QUOTE-13.zip)

AMANEQ HR-TDCメザニン試験用。32対は共通パターン、出力許可は32 bit。目標は第1パルスの下降から第2パルスの上昇までのLow幅1 nsまたは2 ns。PCは事前設定のみ。[UART受信とマスク更新の論理試験済み](../spartan7/fit.md)。

[32対の受端波形と解析条件](spice/README.md) ・ [層別配線図PDF](pcb/lvds.pdf) ・ [配線長](pcb/lengths.csv) ・ [部品配置検討図](pcb/placement.svg)

![LVDS配線](pcb/lvds.png)

|場所|内容|
|---|---|
|[design](design/README.md)|設計判断、生成スクリプト、検証条件|
|[schematics](schematics/sg32.kicad_sch)|[回路図PDF](schematics/sg32.pdf)、[論理端子表](schematics/connections.csv)、[ERC](schematics/erc.txt)|
|[pcb](pcb/sg32.kicad_pcb)|[表層銅箔・シルクPDF](pcb/top.pdf)、外形、配置、[電源配線図](pcb/power.pdf)、[DC概算](pcb/drop.csv)、[DRC](pcb/drc.txt)|
|[assembly](assembly/BOM-without-J1.csv)|J1除外BOMと[JLC用CPL](assembly/CPL-without-J1.csv)|
|[jlcpcba](jlcpcba/README.md)|部品手配、実装、製造可否の確認リスト|
|[case](case/README.md)|従来のMG57を参考にした新規筐体の寸法検討|
|[spice](spice/README.md)|受端波形の検証条件|
|[bench](bench/README.md)|通電と信号試験計画|

KiCad 10.0.9。回路図と基板は別フォルダのため個別に開く。各フォルダのライブラリ表も必要。通常のF8での自動同期は未設定。生成元と検証手順はdesignを参照。初版の機構と電源はこのフォルダを優先し、上位のcase.svg、budget.csvは過去の比較資料とする。

## 判定

667個の論理端子番号について回路図、PCB、接続表が一致。実装対象は126点、別に固定穴4個とテストパッド14個。ERC 0件は受動端子としての接続検査で、端子方向・電源条件は保証しない。LVDSは全32対の導通を設計データ上で確認。KiCadの未接続・DRC違反・フットプリントエラーは各0件。[新しい配線間隔とDC計算条件](design/README.md)を参照。FT2232HLのD+/D−、CC、EEPROM、JTAG、UART、SPI Flashの信号を配線済み。[書き込みと起動](../spartan7/debug-boot.md)を参照。125 MHzと起動制御線も配線済み。電源・GNDの導通は設計データ上で確認。電圧、熱、保護回路は未検証。[見積専用ZIPと再出力手順](jlcpcba/README.md)を用意。製造承認は保留。

最優先の確認はGN-1644-1の入力コネクタ回路図と実ケーブルの両端導通表。現状のJ1番号は仮。受信器に接続しないこと。
