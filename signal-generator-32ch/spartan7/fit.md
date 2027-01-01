# XC7S6-2 はILA込みで配置配線完了

現行の部品表はXC7S15-2FTGB196C。コスト削減候補のXC7S6-2FTGB196Cでも現在の回路を収容できた。調達条件の確認まで部品表は維持する。

## Vivado ML Standard 2025.2 実行結果

2027-01-01、Windows x64、Build 6299465。UART、ILA 46 bit × 1024、デバッグハブを含む。型番別に合成から配線まで実行し、各 timing.rpt のデバイス欄を確認した。

|項目|XC7S6-2|XC7S15-2|
|---|---:|---:|
|LUT|1533 / 3750 (40.88%)|1533 / 8000 (19.16%)|
|FF|2297 / 7500|2297 / 16000|
|BRAMタイル|1.5 / 5|1.5 / 10|
|配線完了|3529 / 3529|3529 / 3529|
|セットアップ最小余裕|0.704 ns|0.704 ns|
|ホールド最小余裕|0.060 ns|0.060 ns|
|パルス幅関連の最小余裕 (WPWS)|0.408 ns|0.408 ns|

両型番ともOSERDESE2とOBUFDSは各32個、LVDS_25端子は64本。未制約の内部終点は0件。500 MHzのDDRで1 bitが1 ns。WPWSの最悪値はBUFG入力の周期制約で、受信側のLow幅の余裕ではない。配線後のDCPで追加確認したシリアライザD入力への最悪セットアップ余裕は3.355 ns。デバッグハブのバススキュー制約4件の最小余裕は7.366 ns。

DRCエラーは0件。各型番でPDCN-1569が3件、RTSTAT-10が1件あり、指摘例はデバッグハブ内。ILA単体合成の周期10 nsと実クロック8 nsの差、IP内のCDC除外指定に関する警告も残る。配置配線後は8 nsで解析した。非同期入力3本とUART送信にはfalse path指定あり。LVDS出力32本は外部遅延未指定で、check.rptにHIGHの指摘あり。ケーブルと受信器を含む1 ns分離、電源投入時の動作、JTAGでの観測は実機未確認。

## 本体の予備合成

Yosys 0.72、xc7向け、sg32_top、UARTあり、ILA・デバッグハブなし。作業場所はspartan7。再現用コマンドは次のとおり。

~~~powershell
yowasp-yosys -p "read_verilog -sv uart.sv sg32.sv; synth_xilinx -family xc7 -top sg32_top; check -assert; stat -tech xilinx"
~~~

|要素|結果|
|---|---:|
|LUT2/3/4/5/6|320 / 81 / 73 / 78 / 137|
|LUT合計|689|
|FDPE / FDRE / FDSE|4 / 369 / 19|
|FF合計|392|
|OSERDESE2 / OBUFDS|32 / 32|
|MMCME2_BASE / BUFG|1 / 3|
|本体BRAM|0|

MMCMの実数パラメータ2個の文字列化とABC9内部ファイルの字句警告あり。構造チェックは通過。クロックの成立性はVivadoで判定する。ILAの観測データだけで46 × 1024 = 47,104 bit必要。これにトリガ、デバッグハブ、メモリの幅・深さの制約が加わるので、この見積もりから実装可否は決められない。[AMD公開のILA例](https://download.amd.com/docnav/documents/ip_attachments/ila.html)も別デバイス・別構成のため合計には加えていない。

## 比較手順

Vivado環境で[compare-parts.ps1](compare-parts.ps1)を実行する。両デバイスを別ジョブで処理し、work/ila-型番 以下に結果を作る。JTAGへの書き込みは行わない。自動判定に加えて以下を確認する。

1. hierarchy.rptでUART、ILA、デバッグハブを確認し、利用率、BRAM、クロック領域と配線混雑を比較する。
2. route.rptで配線完了、drc.rptで端子・バンクとクロックの合法性、timing.rptでセットアップ、ホールド、パルス幅の余裕を確認する。check.rptと非同期端子の例外もレビューする。
3. 合格した型番で[Flashデータ生成と実機評価](debug-boot.md)を行う。XC7S6のタイミングと調達の両条件を満たすまで部品表を変えない。

## 通信試験

[run.ps1](run.ps1)で実行。Icarus Verilogにより115200 baud 8N1の21トランザクション、異常入力とリセット、偶数chの2 nsと全chの1 nsを検証。受信後に試験用のシリアライザを同期して各128 bitを照合した。別に90フレーム × 128 bit × 32ch分を出力し、Pythonのanalyze.logic()で368,640点を照合した。OSERDESE2内部は理想モデル。USB実機通信試験ではない。
