# Spartan-7 32 ch LVDS試験設計 Rev A

**基本モデルの全32対で1 nsと2 nsを分離。重負荷例の1 nsは−100 mVに到達しない。** [Vivadoでの配置配線結果](fit.md)を参照。実機ではまず2 ns、次に1 nsの順で実ケーブル受端を測定する。

[端子表](pinout.csv) ・ [予約ピン](reserved.csv) ・ [XDC](sg32.xdc) ・ [RTL](sg32.sv) ・ [配置配線Tcl](implement.tcl) ・ [試験集計](summary.csv) ・ [全ch判定](channels.csv) ・ [ngspice照合](spice.csv)

## ピンと電源

![BGAピン候補](pins.png)

図は基板上面でA1を左上に置いた論理配置。灰色は電源・専用端子を含み、使用可能な空きピンを表さない。端子番号はFPGA側。KEL側のP/N、ケーブル向き、実配線の適合性は未確定。[Rev Aの配線図](../rev-a/pcb/lvds.pdf)と[基板モデルの再解析](../rev-a/spice/README.md)を参照。以下は従来の線路モデル。

[AMD公式パッケージデータ](https://www.amd.com/en/developer/resources/adaptive-socs-and-fpgas/package-pinout-files/spartan-7-package-device-pinout-files.html)のxc7s15ftgb196pkg.txtで196球を読込み、Bank 14にch 0〜15、Bank 34にch 16〜31を割当。各対は同一バンク、同じL番号のP/N。64端子の重複と予約信号との衝突なし。配置配線後のDRCではない。

- G11に2.5 V LVCMOS 125 MHz。MMCMを8倍、VCO 1 GHz、2分周と8分周で500/125 MHzを作り各BUFGへ。VCCO_14、34、0は2.5 V案。N7のCFGBVSはVCCO側。SPI FlashのI/O電圧とコア電源、端子のプル、起動モードを回路設計時に照合。
- P5にarm（外部プルダウン必須）、N4にgap2（Lowで1 ns、Highで2 ns）。入力を安定させてからarmを上げる。切替時はarmを下げ1フレーム以上待つ。出力非選択時は論理Low。起動中のHi-Zは別途DAQでマスク。
- このトップは試験専用。出力幅10 ns、周期128 ns、立ち上がり間隔は11/12 ns。MASKは合成時定数で既定値は全ch。コア側では周期境界でマスクを一括更新。M5/M4を[UART](uart.sv)の受信/送信に使用。起動後は最初のマスク書込みでarmから、最初のGAP書込みでgap2端子から、それぞれリセットまでUART設定が優先される。armは強制停止端子ではない。[合成・試験結果](fit.md)。3.3 V信号の直接接続は避ける。

## RTLと電気モデル

[DS189](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Performance-Characteristics) の−2でDDR LVDS送信上限1250 Mb/s。500 MHz DDR、1 Gb/s、D1先頭で8 bitを直列化。[クロック上限](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Clock-Buffers-and-Networks)の範囲内でもタイミング合格は未確定。

Icarus Verilogで[tb.sv](tb.sv)からpulse32を駆動。[Xilinx公開ライブラリ](https://github.com/Xilinx/XilinxUnisimLibrary/tree/1c8e05fd1e9a79ceb8b996a0996674122eed086f)のOSERDESE2ラッパーとOBUFDSを使用し、公開物に含まれないB_OSERDESE2のみ[理想8:1モデル](ref.sv)に置換した。理想クロックでMMCMを省略。90フレーム×128 bit×32対の全サンプルで正負相補と期待ビットを照合した。各隙間で全ONの開始位置を8通りにずらし、8 bit境界、全OFF、偶数・奇数、両端、全32本の単独ONを検査。1 nsごとの評価で、実際のクロックジッタや遅延は含まない。

![差動波形](waveforms.png)

[1 ns波形](trace-1ns.csv) ・ [2 ns波形](trace-2ns.csv) ・ [計算コード](analyze.py)

RTLのP/N論理出力から各対の電流源を生成。[LVDS_25のDC規格](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/LVDS-DC-Specifications-LVDS_25) の100 Ω時247/350/600 mVを参照。電流振幅は指定電圧×(1/100+1/Rs)。[FTGB196の最大パッケージスキュー65 ps](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Additional-Package-Parameter-Guidelines)をch番号順に割り振った仮定で実ピン別遅延ではない。V/T表・IBIS未使用。AMDの[Spartan 7 IBIS](https://www.amd.com/en/support/downloads/adaptive-socs-and-fpgas/device-models/simulation-models.html)はダウンロードがタイムアウト・再試行で接続リセット。受端差動の予備計算であり、同相ノイズ、KEL部、実ケーブルの損失、電源・温度・同時切替の実機挙動は含まない。

|ケース|100 Ω時mV|20〜80%時間ns|送端Rs Ω|線路/受端 Ω|受端/隣接結合pF|第2立上りの前倒しns|
|---|---:|---:|---:|---|---|---:|
|base|350|0.30|500|100/100|2/0.05|0|
|short_eye|247|0.45|500|100/100|3/0.10|0.15|
|heavy|247|0.60|1000|110/95|5/0.25|0.20|
|strong|600|0.20|500|90/105|2/0.15|0|
|source100|350|0.30|100|100/100|2/0.05|0|

全条件で送端寄生1 pF、片道1.5 nsの無損失線路、隣接ch間の受端結合を仮定。これらは感度試験でメーカーのPVT条件ではない。負荷と遅延など複数項目を同時に変えており、単独要因の限界値ではない。差動電圧の−100/0/+100 mVを各4回交差することを2パルスの判定条件とした。未達をNaN表示。−100 mVは便宜的な評価基準でHR-TDCの検出仕様ではない。

|全ON|1 ns設定のLow時間|2 ns設定のLow時間|
|---|---:|---:|
|基本・0 V交差間|0.999 ns|1.999 ns|
|基本・−100 mV未満|0.843 ns|1.843 ns|
|short_eye・−100 mV未満|0.486 ns|1.517 ns|
|heavy・−100 mV未満|全ch未達、0 Vは交差|1.394 ns|

基本条件の偶数ON時、OFF側ピークは約−344 mV。全ONの時間刻みを10 psから5 psにして合否変化なし。基本条件は[ngspice 47](spice_check.py)でも32対×2組の別回路で再計算し、同一等価回路の周波数領域解と最大0.045 mV以内で一致。モデルそのものの正しさや実機精度を保証する差ではない。

## 再実行

Windowsでspartan7を作業ディレクトリにする。Icarus Verilog 11、Python 3.13、NumPy、SciPy、Matplotlib、KiCad 10のngspice.dllを使用。ローカルのwork以下はツールと中間ファイルでGit管理外。

~~~powershell
py pins.py
./run.ps1
../sim/.venv/Scripts/python analyze.py
../sim/.venv/Scripts/python spice_check.py
../sim/.venv/Scripts/python draw.py
~~~

Vivado ML Standard 2025.2でのILA付き比較は `./compare-parts.ps1` を使う。以下はILAなしの手順。テスト用ref.svを合成に含めない。

~~~powershell
vivado -mode batch -source implement.tcl
~~~


[内部観測とSPI起動の構成案・手順](debug-boot.md)

