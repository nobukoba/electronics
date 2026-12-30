**[PMT模擬版の部品最適化・モンテカルロ解析と実装データ](fit/)**

# Rev F · PMTアナログ試験用の実装案

検出器と入力仕様が未指定のため、速いプラスチックシンチレータ＋光電子増倍管（PMT）からディスクリミネータの 50 Ω 入力へ送る負パルスを仮定。差し替えるのは実装部品のみ。元の [NIM版](../) と同じ基板、ケース、端子を使う。運転中の切り替えはできない。未試作・未発注。

![出力波形と規格化した比較](pulse.png)

左は出力電圧、右は基線からの振幅を揃えた形状比較。どちらも ngspice の計算値。[波形CSV](traces.csv) ・ [解析結果](metrics.csv) ・ [回路図](circuit.pdf) ・ [KiCad 10](PP417-F-PMT-KiCad.zip)

## 想定した信号

[Eljen EJ-200](https://eljentechnology.com/products/plastic-scintillators/ej-200-ej-204-ej-208-ej-212) の発光減衰時間2.1 nsと [浜松 R9800](https://www.hamamatsu.com/us/en/product/optical-sensors/pmt/pmt_tube-alone/head-on-type/R9800.html) の代表立上り時間1 nsを時間スケールの参考にした。R5、R6、50 Ω終端とC9による復帰時定数は概算で (575 Ω ∥ 56 Ω ∥ 50 Ω) × 82 pF ≈ 2.07 ns。約100 mVは設計上の仮定。発光波形と電気出力は異なる。特定検出器の測定波形、光輸送、光電子統計、暗電流やパイルアップはモデルに含めていない。

3 V、50 Ω、伝搬遅延5 nsでピーク−105.6 mV、静止時−1.43 mV、振幅104.2 mV、半値幅4.20 ns、負方向10→90%は2.64 ns、復帰90→10%は4.57 ns。負の部分の電荷の大きさは9.56 pC（0〜48 nsで基線より負の部分だけを積分し50 Ωで除算）。AC結合のため電荷注入校正には使わない。電池2.7〜3.2 Vでピーク−95〜−113 mV。ゲート遅延を2.5〜4.5 nsと仮定すると半値幅3.47〜5.03 ns。10 kHzは入力条件。ゲートは簡易モデル。

## 製造と試験

[Rev F共通Gerber](../gerber/PP417-F-single-DRAFT.zip) と以下の組を使用。C2は未実装で、ステンシルからC2の開口を除くよう製造側に指示。J1は一方だけを装着する。

|仕様|BOM|CPL|
|---|---|---|
|SMA C496551込み19点|[BOM](BOM-F-PMT-SMA.csv)|[CPL](CPL-F-PMT-SMA.csv)|
|LEMO後付け18点|[BOM](BOM-F-PMT-LEMO-DNP-J1.csv)|[CPL](CPL-F-PMT-LEMO-DNP-J1.csv)|

- R2、R6は [56 Ω](https://jlcpcb.com/partdetail/C25196)、R5は [560 Ω](https://jlcpcb.com/partdetail/C23204)、C9は [82 pF](https://jlcpcb.com/partdetail/C1683)。C2を外してパルスを短くし、C9で尾を形成。発注前に在庫、J1の向きと分割方法を確認する。
- 50 Ω終端のオシロスコープに単独接続し、−50 mVの負エッジでトリガする。実機比較では同じ終端、帯域、ケーブルを使う。外導体は電池プラス。高電圧が重畳された検出器端子に接続しない。標準NIM入力の動作は想定しない。
- [build.py](build.py) で親ディレクトリのKiCad設計から再生成。[simulate.py](simulate.py) は Python、NumPy 2、Pillow、ngspice を使用。[回路モデル](pmt.cir) と元のRev Fを比較する。
