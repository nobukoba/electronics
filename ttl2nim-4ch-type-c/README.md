# TTL2NIM 4ch ｜ 3.3 V LVCMOS → Fast NIM

USB-C給電の4チャンネル変換器。連続した論理レベルと高速トリガーの両方を扱う。**試作基準は基板 Rev M とケース M54F**。実測・発注前。ここでは設計判断、図面、検査結果を共有する。

## [Rev M の設計資料](rev-m/)

| 項目 | 内容 |
|---|---|
| [回路図](rev-m/schematics/) | 信号・電源の簡略図、全ピン接続表 |
| [基板](rev-m/pcb/) | KiCad基板、フットプリント、DRC |
| [ケース](rev-m/case/) | M54Fの試作STL、断面図、寸法検査 |
| [部品表・実装](rev-m/assembly/) | BOM、CPL、手付け部品と調達候補 |
| [回路シミュレーション](rev-m/spice/) | 過渡応答、送端抵抗、エッジ時間 |
| [3次元電磁界解析](rev-m/em3d/) | M54Fの全16ポート、電磁界断面、Touchstoneと収束検査 |
| [初回測定](rev-m/bench/) | 測定点座標、記録用CSV、誤トリガーの切り分け |

[設計方針と引き継ぎ](docs/CODEX_HANDOFF.md) ・ [未採用のスリット拡大案](proposals/vents/)

![M54Fの外観と内部](rev-m/case/preview.png)
