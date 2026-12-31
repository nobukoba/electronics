# PP417 受信容量5 pF用の試作案 Y1H

[Rev Y1Sの試験結果と図面](../short5/)は5 pF・50 Ωで−800.3 mV、半値幅3.44 nsの試作候補。実測前。

1 m・50 Ωの理想無損失線路、受信端50 Ωに5 pFを追加、25 ℃、電池3 V。ディスクリミネータのヒステリシスは0。主パルス後に−10 mVを再び負方向へ横切る回数を評価。全てシミュレーションで、実測の二重計数率は未確認。

![SMAの受信端波形](comparison.png)

|形状と定数|波高 mV|半値幅 ns|正最大 mV|ピーク後10.5〜25 nsの最小 mV|再通過した公差例|
|---|---:|---:|---:|---:|---:|
|SMA Y1M|−798.15|3.64|22.03|−13.52|36/36|
|SMA Y1H|−800.36|4.17|19.56|−4.62|0/36|
|LEMO近似 Y1M|−798.94|3.63|22.37|−13.55|36/36|
|LEMO近似 Y1H|−800.75|4.17|19.65|−4.57|0/36|

[公称・終端試験](compare.csv)は160 ns、[公差試験](matched-mc.csv)は55 nsの過渡計算。HはY1Hを示す。公差試験は元の固定シード36例を対にして使用、R・C・配線寄生、L1のインダクタンス、後半24例ではQ1と電源と終端抵抗も変更。コイルの周波数依存損失と並列容量は固定した。SMAでY1Hの波高範囲は−818〜−778 mV、10.5〜25 nsの最小値は最悪−8.89 mV。公称部品・52 Ω終端では−9.22 mVまで近づき、10 pF・50 Ωでは再通過する。ノイズ・帯域・ケーブル損失・繰り返しパルスは未評価。実機では[試験手順](../tests/)を使い単発波形と実計数を照合する。

## 試作時の選び方

2 pF前後で半値幅3.4 nsに近づける場合は[Y1M](../match/)、5 pFの負荷で再通過抑制を優先する場合は[Y1H](Y1H/)を試す。Y1HはQ1ピーク約25.6 mA、半値幅は目標より約23%長い。R9を18 Ω、R6を[91 Ω](https://www.lcsc.com/product-detail/C25199.html)、C10を[43 pF](https://www.lcsc.com/product-detail/C1670.html)へ変更。82 nHのL1は1個、L2位置は10 Ω。銅箔、穴、部品配置の同一性とKiCad DRCを確認した。[回路図](Y1H/circuit-Y1H.pdf)、[BOM](Y1H/Y1H-BOM.csv)、[SMA用試作ファイル](Y1H/PP417-Y1H-shared-SMA-Standard-DRAFT.zip)。JLC在庫・実装承認は未確認。LEMOの実装には別の部品とケースが必要。

## 電磁界モデル

- [SMA 7ポート](seven.s7p)はOUT、ジャック、MATCH、MID、AC、DRV、PINの順。基板両面、電池・ねじの近似金属、上下SLA、簡略コネクタが対象。0.20 mm格子、1020 ps、各ポート50 Ω。DRVの対角格子点を補正し、追加5ネットの導通を検査。SMA出力のLC回路と、5ノード間および出力への非負容量を同定した。従来の該当5ノードの自己・相互容量は置換し、BASEとLOGIC関連は従来値を残した。
- [LEMO 2ポート](lemo.s2p)は別のSTL、[EPL.00.250.NTN](https://www.lemo.com/int_en/solutions/specialties/00-nim-camac/epl-00-250-ntn.html)を想定した高さ3.5 mm、中心導体径0.7 mmの理想化した直角同軸と4本の接地脚。内部接点・ラッチ・ケーブルナットは省略。基板側5ノードは旧静電容量モデル。両コネクタの小さな波高差を製品の性能差とは解釈できない。
- [SMA誤差](seven-fit.csv)と[LEMO誤差](lemo-fit.csv)は複素Sの絶対差。1 GHz以下の最大は0.034と0.036、3 GHzまで広げると0.375と0.084。有限時間の生Sは最大特異値が1を超え、過渡計算には正の素子の受動モデルだけを使用。SMAの高域を別のLC近似でも[再検証](wide-mc.csv)した。これらは端子ごとの電磁界・回路連成で、IC内部・はんだ・全ケーブルの3D一括計算ではない。格子収束は未確認。
- TIのロジックモデル、推定Q1、簡易LDOを使用。[村田の公式ライブラリ](https://www.murata.com/en-us/tool/data/sparameterdata/sparameter-inductor)のLQW18AN_00からLQW18AN82NG00.s2pをX_MODELS直下へ置く。50 MHz〜4 GHzの範囲で直列RL、周波数依存損失、並列RCの受動回路に近似。最大複素S誤差0.00572以下。データと同定定数は公開しない。公開cirは推定コイル入りの基準回路。multi_run.pyが実行時にローカルモデルを挿入する。旧モデルだけの探索はsweepとfine、旧基板モデルでコイルを変えた比較はlegacy-nomとcoil-nom。

## 再計算

Rev Y直下で既存のPython、ngspice、TIモデルとKiCad環境を使用。compact/fitに両ケースのSTLが必要。生波形は同梱しており、電磁界を再計算しなければmulti_fitから開始できる。

```powershell
zig cc -O3 -ffast-math -march=native -shared em/seven.c -o seven.dll
zig cc -O3 -ffast-math -march=native -shared em/scatter.c -o scatter.dll
python em/seven.py ./seven.dll 0.2
python em/ports.py ./scatter.dll 0.2 --lemo
python spice/multi_fit.py seven wide lemo
python spice/load5.py
python spice/multi_run.py lemo coil legacy
python spice/multi_compare.py
python spice/multi_plot.py
python design/timing_variant.py --load5
```
