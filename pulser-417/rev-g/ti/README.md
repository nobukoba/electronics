# TI公式PSpiceモデルとngspice 41

[TI SN74LVC1G132](https://www.ti.com/product/SN74LVC1G132) 用 [SCEM636](https://www.ti.com/lit/zip/SCEM636) をU1とU2に、[TI SN74LVC1G38](https://www.ti.com/product/SN74LVC1G38) 用 [SCEM629](https://www.ti.com/lit/zip/SCEM629) をU3に用いた。TIの標準ロジック動作モデル（typical、25 ℃）を無改変で読み込んだ。IBIS、トランジスタモデル、実配線抽出は使っていない。

![TI比較](comparison.png)

白は Wieczorek et al. (2017) [Fig. 9](https://doi.org/10.1371/journal.pone.0186728.g009) のPM4平均波形を[数値化](../../rev-f/pmt/fit/measured/)して振幅100 mVへ換算したもの（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。各波形の静止値を引き、負方向半値で時刻をそろえた。橙と緑はシミュレーション。出力ノードの付加容量を3 pFと仮定し、基板ごとの配線寄生の差は含めていない。

|3 V、50 Ω|PM4|Rev Gの旧簡易モデル|Rev G TI|Rev H TI|
|---|---:|---:|---:|---:|
|C11 pF|—|8.2|8.2|18|
|振幅 mV|100|101.39|107.52|97.74|
|負方向10→90% ns|1.36|1.40|0.60|0.79|
|半値幅 ns|3.45|3.47|3.14|3.56|
|復帰90→10% ns|6.22|6.19|6.35|6.47|
|波形RMSE mV|—|2.65|5.82|4.30|

[時系列](profiles.csv) ・ [C11と付加容量の比較](initial.csv) ・ [電圧別](supply.csv) ・ [発振段の比較](feedback.csv)

旧モデルの24 mA制限と異なり、TIのU3は3 Vで25 Ω相当のプルダウンを使う。実際のピーク電流、エッジ、パッケージ寄生を保証するものではない。付加容量0.001、3、6 pFで比較した。0.001 pFは事実上ゼロ。C11は3 pF仮定で波形全体と振幅が近い18 pFを試作値に選んだ。立ち下がりは依然速い。ゲート遅延の測定には使用しない。

強制入力ではU1のタイミング端子に単発の変化を与え、負荷検出ENは回路で決める。feedback行はR1とC1を戻し、しきい値近辺から初期条件を与えた。3 Vで一発の出力形状を照合した。自由発振の起動、繰り返し、電池消耗、電源ノイズ、温度、個体差は未検証。電池マイナスをSPICEの0、シールドをvpとした。観測値はscopeとvpの差。

## 再現

TIモデル本体はリポジトリに含めていない。公式ZIP内の SN74LVC1G132.cir と SN74LVC1G38.cir を改行変換せず models フォルダか TI_MODELS 環境変数のフォルダに置く。SHA-256は run.py が照合する。この作業環境では作業ルートの .eda/ti417 に展開済み。

ngspice 41、PythonとNumPy 2、Pillowで python run.py、python plot.py を実行。NGSPICE で実行ファイルを指定できる。一時作業フォルダの .spiceinit に set ngbehavior=ps を書き、PSpice互換モードで実行する。-n を付けると設定が無視される。[Rev Gテンプレート](ti.cir) は付加容量ほぼゼロ。[Rev H単発モデル](rev-h.cir) は18 pFと付加容量3 pF。いずれも単独実行時はTIモデル2ファイルと上記 .spiceinit のあるディレクトリで実行する。出力ファイルは samples.tsv。
