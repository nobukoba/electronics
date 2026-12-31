# Rev M ｜ 設計資料

**[Rev MGQ 抜き差し保護・基板・専用BOMとCPL・電源解析](MGQ/)** ｜ 以下のMG組立図・解析と旧実装表は改版前の資料。

[MG56の検査結果](MG56-review/) ・ [MG57の組立図・分解ビューア・STEP・STL](case/MG57/) ｜ 旧版M54Fは比較用。

**[Rev MG 基板と3.3 V LVCMOSの接続](pcb/ground.md)** ｜ LEMO間のGNDを強化した試作候補。

| 項目 | 内容 |
|---|---|
| [回路図](schematics/) | 信号・電源の簡略図、全ピン接続表 |
| [基板](pcb/) | KiCad基板、フットプリント、DRC |
| [ケース](case/MG57/) | MG57の試作STL、断面図、寸法検査 |
| [部品表・実装](assembly/) | BOM、CPL、手付け部品と調達候補 |
| [回路シミュレーション](spice/) | 過渡応答、送端抵抗、エッジ時間 |
| [3次元電磁界解析](em3d/MG56/) | MG56の全16ポート、結合比較、Touchstoneと収束検査 |
| [初回測定](bench/) | 測定点座標、記録用CSV、誤トリガーの切り分け |

[設計方針と引き継ぎ](../docs/CODEX_HANDOFF.md) ・ [変更案](../proposals/vents/)
