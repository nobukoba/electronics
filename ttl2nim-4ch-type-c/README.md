# TTL2NIM 4ch ｜ 3.3 V LVCMOS → Fast NIM

USB-C給電の4チャンネル変換器。連続した論理レベルと高速トリガーの両方を扱う。**試作基準は基板 Rev M とケース M54F**。実測・発注前。ここでは設計判断、図面、検査結果を共有する。

## 設計資料

| フォルダ | 内容 |
|---|---|
| [docs](docs/CODEX_HANDOFF.md) | 設計方針、改版時の注意点、試作の確認項目 |
| [rev-m/spice](rev-m/spice/) | 電気設計、送端抵抗、波形とエッジ時間の解析結果 |
| [rev-m/cad-flush](rev-m/cad-flush/) | M54Fの寸法、板ばね断面図、端子とケースの検査結果 |
| [proposals/vents](proposals/vents/) | 未採用のスリット拡大案と現行形状の比較 |

![M54Fの外観と内部](rev-m/cad-flush/preview.png)
