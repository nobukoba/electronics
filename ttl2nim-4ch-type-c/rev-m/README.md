# Rev M ｜ 設計資料

**[M62F ｜ USB-C・DC 5 V 電源フィルター強化版](M62F/)** ｜ 正電源と反転ポンプの2段RC、起動電流と電源リップルの比較。

**[M62 ｜ USB-C・DC 5 V 理想ダイオードOR](M62/)** ｜ 49.5 × 53 mm、4層。回路図・基板照合済み。機構・電源の検証範囲と製造前の確認事項を収録。

**[MGR-LN 電源フィルター強化版](MGR-LN/)** ｜ 試作候補。専用回路図・基板・BOM・CPL、電源リップルと負荷応答、抜き差し121条件。

**[MGR-TP＋MG57の3次元電磁界と受信波形](MGR/em3d-tp/)** ｜ プローブなしで先頭は最長0.952 ns。3.439 GHzで隣接結合が目標を4.03 dB超過し、設計確定は保留。

**[Rev MGR 静電気保護・基板・専用BOMとCPL・波形比較](MGR/)** ｜ 以下のMG組立図・解析と旧実装表は改版前の資料。

[MG56の検査結果](MG56-review/) ・ [MG57の組立図・分解ビューア・STEP・STL](case/MG57/) ｜ 旧版M54Fは比較用。

**[Rev MG 基板と3.3 V LVCMOSの接続](pcb/ground.md)** ｜ LEMO間のGNDを強化した試作候補。

| 項目 | 内容 |
|---|---|
| [MGR-TP回路図](MGR/schematics/) | [A3横・1枚のPDF](MGR/schematics/circuit.pdf)、KiCad編集用一式、全ピン接続表 |
| [基板](pcb/) | KiCad基板、フットプリント、DRC |
| [ケース](case/MG57/) | MG57の試作STL、断面図、寸法検査 |
| [部品表・実装](assembly/) | BOM、CPL、手付け部品と調達候補 |
| [回路シミュレーション](spice/) | 過渡応答、送端抵抗、エッジ時間 |
| [3次元電磁界解析](em3d/MG56/) | MG56の全16ポート、結合比較、Touchstoneと収束検査 |
| [デバッグ測定点](MGR/bench/) ・ [旧版の初回測定](bench/) | 測定点座標、記録用CSV、誤トリガーの切り分け |

[設計方針と引き継ぎ](../docs/CODEX_HANDOFF.md) ・ [変更案](../proposals/vents/)
