# STM32G474の外部OR合成とLVDS出力の予備解析

10 nsのパルス2本の間で、電圧が一度Lowに戻るかを1 chで評価。横軸の原点はPA8の下降50%点。GはPA8下降50%点からPA9上昇50%点までの設定時間。USBやCPUでエッジを直接制御する想定ではない。

![設定1 nsと2 nsの比較](waveforms.png)

[全条件](results.csv) ・ [1 ns波形](trace-1ns.csv) ・ [2 ns波形](trace-2ns.csv)

## 条件と再現範囲

1. STM32G474のPA8、PA9を0〜3.3 Vの台形波で近似。幅10 nsは50%点間。100%までのランプ時間を1、2、3 ns、PA9の相対ずれを−0.25、0、+0.25 nsと仮定。設定Gは0.75〜4 nsの10点。各試行を40 nsずつ離して1回の過渡解析にまとめた。実際のタイマー周期とは独立。[STのHRTIM](https://www.st.com/resource/en/product_training/STM32G4-WDG_TIMERS-High_Resolution_Timer_HRTIM.pdf) の125 MHz・32分割想定で0.25 ns刻みに対応する。PA8/PA9の電気特性やDLL、タイマー制限、実際の端子間ずれはモデル化していない。指定時刻どおりに端子が動くことが前提。
2. [TI SN74AUC1G32](https://www.ti.com/product/SN74AUC1G32) のSCEM720典型動作用PSpiceモデルをngspice 47で計算。25°C、2.5 V固定、出力容量5 pF（ドライバ入力3 pFと仮の配線2 pF）。電源参照のTABLEを2.5 Vで線形補間し範囲外は端値、電源状態にのみ依存するスイッチをON/OFF抵抗に固定。電源過渡は対象外。遅延部が短い変化を減衰させるため、このモデルで消失しても実ICでの消失が確定するわけではない。
3. [TI DS90LV031A仕様](https://www.ti.com/lit/ds/symlink/ds90lv031a.pdf) と[SNLM020](https://www.ti.com/lit/zip/SNLM020)のTMTＣ版IBISを使用。VIL上限0.8 V、VIH下限2 V。OR出力が0.8 V未満になる時間を別記。入力判定を0.8、1.4、2.0 Vの各1値と仮定して感度を比較。1.4 Vは仮の中央値。規格の不定領域だけで反転するケースを成功と判断しない。
4. IBISの典型V/T表（各脚50 Ω、1.2 V基準）からP上昇とM下降の差を正規化。立ち上がりと反転した立ち下がりを重ね、±350 mV、遅延1.25/1.18 nsとした。理想整合100 Ω相当。LVDS差動電圧が−100 mVを下回る時間を便宜的なLowとする。これは実受信器の判定時間ではない。入力を認識すれば毎回出力が切り替わる楽観的な近似であり、ドライバ内部の最小パルス制限を含む完全なIBIS・トランジスタ解析ではない。
5. 32 ch分配、個別ゲート、KEL、ケーブル、基板反射、電源ノイズ、温度ばらつき、HR-TDCは未解析。試作では同じ負荷でPA8/PA9、OR出力、受端差動波形を順に確認し、Gを4 nsから縮める。差動ゼロ交差と−100 mV以下の時間を区別する。実際の2ヒット効率はDAQで別に記録する。

## 再実行

Windows、KiCad 10のngspice.dll、Python 3.13で確認。TIのモデルは再配布対象外。sim内で下記を実行。モデルはすでにローカル取得済み。別環境では[SCEM720](https://www.ti.com/lit/zip/SCEM720) と [SNLM020](https://www.ti.com/lit/zip/SNLM020) を同名の各フォルダーに展開する。KiCadのbinパスは環境変数NGDIRで変更できる。

~~~powershell
py -m venv .venv
.venv/Scripts/python -m pip install numpy matplotlib
.venv/Scripts/python sweep.py 10
.venv/Scripts/python sweep.py 5
.venv/Scripts/python analyze.py
~~~

## 計算結果

ランプ2 ns、相対ずれ0、判定1.4 Vの例。単位ns。設定1 nsではOR出力が約2.5 Vのまま、2 nsでは最小約0.066 V。

|設定G|OR出力が0.8 V未満の時間|LVDSが−100 mV未満の時間|
|---:|---:|---:|
|1.00|0|0|
|1.50|0.14|0.45|
|1.75|0.58|0.89|
|2.00|0.93|1.24|
|2.25|1.26|1.57|
|2.50|1.57|1.88|
|3.00|2.14|2.45|

設定2 ns、判定1.4 V固定の9通りで差動Lowは0.45〜1.86 ns。設定1 nsでは8通りで消失。確率や歩留まりを表す数値ではない。90波形×判定3条件で最大時間刻み10 psと5 psを比較し、Lowの有無の変化なし。幅の最大差は約15.1 ps。計算刻みの検査でありモデル誤差は含まない。
