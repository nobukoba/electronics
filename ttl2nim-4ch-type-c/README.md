# TTL2NIM 4ch ｜ 3.3 V LVCMOS → Fast NIM

[JLCDFM・KiCad 共通手順](../JLCDFM.md) ｜ [パルサーの検査・修正例](../pulser-417/design/jlcdfm/)

**[MGR-LN 電源フィルター強化版](rev-m/MGR-LN/)** ｜ 試作候補。専用回路図・基板・BOM・CPL、電源リップルと負荷応答、抜き差し121条件。

**[MGR-TP＋MG57の3次元電磁界と受信波形](rev-m/MGR/em3d-tp/)** ｜ プローブなしで先頭は最長0.952 ns。3.439 GHzで隣接結合が目標を4.03 dB超過し、設計確定は保留。

**[Rev MGR 静電気保護・基板・専用BOMとCPL・波形比較](rev-m/MGR/)** ｜ 以下のMG組立図・解析と旧実装表は改版前の資料。

USB-C給電の4チャンネル変換器。連続した論理レベルと高速トリガーの両方を扱う。**試作候補は基板 Rev MGR とケース MG57**。実測・発注前。ここでは設計判断、図面、検査結果を共有する。

[MG57の補強と検査](rev-m/case/MG57/) ・ [MG56の電気・機械レビュー](rev-m/MG56-review/README.md) ・ [3Dビューア](rev-m/case/MG57/MG57.html) ・ [組立STEP一式](rev-m/case/MG57/MG57-STEP.zip) ・ [断面図](rev-m/case/MG57/MG57-section.pdf) ・ [旧MG基板](rev-m/pcb/ttl2nim-mg.kicad_pcb)

## [Rev M 系の設計資料](rev-m/)

| 項目 | 内容 |
|---|---|
| [MGR-TP回路図](rev-m/MGR/schematics/) | [A3横・1枚のPDF](rev-m/MGR/schematics/circuit.pdf)、KiCad編集用一式、全ピン接続表 |
| [基板](rev-m/pcb/) | KiCad基板、フットプリント、DRC |
| [ケース](rev-m/case/MG57/) | MG57の試作STL、断面図、寸法検査 |
| [部品表・実装](rev-m/assembly/) | BOM、CPL、手付け部品と調達候補 |
| [回路シミュレーション](rev-m/spice/) | 過渡応答、送端抵抗、エッジ時間 |
| [3次元電磁界解析](rev-m/em3d/MG56/) | MG56の全16ポート、材料・格子感度、Touchstoneと収束検査 |
| [デバッグ測定点](rev-m/MGR/bench/) ・ [旧版の初回測定](rev-m/bench/) | 測定点座標、記録用CSV、誤トリガーの切り分け |

[設計方針と引き継ぎ](docs/CODEX_HANDOFF.md) ・ [スリット比較](proposals/vents/)

![MG57の外観と内部](rev-m/case/MG57/views.png)
