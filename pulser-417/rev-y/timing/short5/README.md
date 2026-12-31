# PP417 Rev Y1S | 5 pF負荷で半値幅3.4 nsを狙う試作案

[再通過と電磁界の感度試験](stability/)でC9だけを2.2 pFにしたY1Gも比較した。線路と終端がともに公称からずれる場合は追加試験を参照。

共通基板31.15 × 25.5 mmとケースを維持。L1は68 nHの1個。L2の位置には22 Ω抵抗を実装する。[回路図](Y1S/circuit-Y1S.pdf)・[KiCad](Y1S/PP417-Y1S-KiCad.zip)・[BOM](Y1S/Y1S-BOM.csv)・[SMA試作一式](Y1S/PP417-Y1S-shared-SMA-Standard-DRAFT.zip)。KiCad DRC、回路図照合、Gerber層・穴・CPLが従来と同一であることを確認した。部品在庫と実装承認は未確認。

![5 pFでの公称比較](comparison.png)

### 受信端予測

[公称試験](nominal.csv)は1 mの理想50 Ω線路、受信端50 Ωと並列5 pF、3 V、25 ℃、ヒステリシスなし、単発。負方向へ−10 mVを再び通過する回数で判定する。

|SMA|Y1H|Y1S|
|---|---:|---:|
|波高 mV|−800.36|−800.29|
|半値幅 ns|4.174|3.444|
|正最大 mV|19.56|13.90|
|ピーク後7.6〜25 nsの最小 mV|−4.62|−2.73|
|ピーク後25 nsの電圧 mV|8.56|11.72|
|Q1最大電流 mA|25.59|28.11|

正最大は約29%減るが、遅い正側の裾と駆動電流は増える。Q1は推定モデルであり、実測でコレクタ波形、温度と連続動作時の基線を確認する。測定時の基準はSHIELD。VEEへの接地クリップ併用を避ける。

- [公差試験](corrected.csv)は同じ固定シードの36条件をSMA、LEMO近似、SMA別近似に適用。全モデルで0/36。SMAの波高は−815〜−770 mV、半値幅3.33〜3.63 ns、正最大11.71〜15.42 mV。製造歩留まりや実際の計数率の推定には使えない。
- 公称部品で48・50・52 Ω終端の5 pFは再通過なし。10 pF・50 Ωでは再通過あり。LEMO近似は5 pF・50 Ωで−800.65 mV、3.442 ns、+13.98 mV。実機の保証値ではない。
- [2 ps指定](extra.csv)でもSMAは−800.28 mV、3.444 ns。公差試験は55 ns、公称は160 ns。初期探索はfirst、second、split、tune、bias。時刻は負ピーク基準。公差試験では旧モデルのCparとRlossの上書きを除き、68 nHの周波数依存損失モデルを維持。コイル本体のLは±2%を想定した。

[長時間解析](late.csv)は10 ps指定の未収束結果を除外し、5 psで再計算した。SMA公称でピーク後約1.475 µsまで追加通過なし。100 ns以降の正最大は9.13 mV。

### 定数と再現

Y1HからR2を750 Ω、R7を10 kΩ、R9を4.7 Ω、R6を75 Ω、L2位置を22 Ω、L1を[68 nH](https://www.lcsc.com/product-detail/C86135.html)、C9を3.9 pF、C10を39 pF、C12を4.7 pFへ。抵抗と容量は0603。配線は変えず[既存の電磁界解析](../multi/)のSMA 7ポートおよびLEMO近似2ポートを再利用した。部品内部を含む3D再計算はしていない。

同解析のTIモデルとngspice環境を使用。[村田製作所のLQW18AN_00](https://www.murata.com/en-us/tool/data/sparameterdata/sparameter-inductor)からLQW18AN68NG00.s2pとLQW18AN82NG00.s2pをX_MODELSへ置く。探索も再現する際は同じライブラリの47、56、72 nH品も必要。データと近似定数は公開しない。short_final.pyがローカルで近似コイルを挿入し、公開cirのcoil68.inc参照もメモリ上で置換する。ファイル単体の実行にはローカルのincludeが必要。

rev-yから次を実行する。描画はPillowとArialを使用。

```
python design/timing_variant.py --short5
python spice/short_final.py
python spice/short_plot.py
```
