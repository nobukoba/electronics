# SG32 ｜ 1 nsの感度、電源分圧とコスト比較

解析対象はRev A [QUOTE-02](../jlcpcba/quote-02.md)。**[第11版の3Mコネクタ実装・見積](../jlcpcba/quote-11.md)　J1調達・DFM確認待ち。発注保留。** 基板、穴、ケース形状と部品数を維持。変更したのは電源分圧の抵抗精度。発注・実機接続保留。

## 改善一覧と結論

|優先|目的と懸念|実施・判定|
|---|---|---|
|必須|BGA引出しの反射と誘導。格子を細かくすると実行時間が増える|CH00/01局所3D解析。両格子で時間上限、未収束。局所結果からの配線変更は見送り|
|必須|1 nsの未分離を改善。エッジを速くすると高周波成分が増える|32chの条件分離、88点の感度試験。2 nsで試験を開始し、1 nsは実測で評価|
|必須|電圧余裕を確保。容量追加は突入・電源安定性に影響|±0.1%の分圧抵抗を採用。追加コンデンサ4点は見送り。基板の抵抗値と配線は維持|
|任意|安いFPGAを比較。支給費と手配納期、型番別の書込みデータが必要|S6-2を比較BOM化。2台では現行S15-2を推奨。−1は除外|
|保留|製造・実装・熱・機構|入力保護、電源IC、J1結線、JLC部品調達、ケース挿抜、実温度、受信器の不感時間は未確定。製造データは送信しない|

## 1 nsは配線だけで改善できるか

![重負荷1 nsで谷が−100 mVを下回るch数](gap.png)

[前回](../si32/README.md)の重負荷（247 mV、20〜80%遷移600 ps、受信端5 pF、第2立上り200 ps前倒し）を出発点に、32ch全ONのngspice回路を再計算した。[11条件の結果](sweep.csv)は±100 mVと0 mVを各4回横切ることを要求。2 nsは全11条件で32/32。

|重負荷から変える項目|1 ns分離数|分離したchの最短有効Low|
|---|---:|---:|
|変更なし|0/32|未達|
|受信端だけ2 pF|7/32|90 ps|
|振幅だけ350 mV|9/32|46 ps|
|遷移時間だけ300 ps|32/32|383 ps|
|第2立上りの前倒しを0 psにする|32/32|283 ps|

[88点の追加試算](edge.csv)は5 ps刻みで谷が−100 mVを下回るかだけを評価。200 ps前倒しで遷移450 psなら32ch、500 psなら10ch。600 ps遷移では25 ps前倒しで32ch、50 psで31ch。前倒しは同じchの時間誤差でありch間スキューとは別。これらは仮想条件で、実FPGAで遷移時間を自由に設定できるという意味ではない。実機はCH16を含め、受端で第1下降、第2上昇、各遷移時間と2ヒット効率を同時に記録する。

## BGA付近の三次元電磁界

[形状生成](bga.py)は実配線のCH00・CH01各P/Nの先頭から基板X=52.3/52.6 mmまで。BGAランド、幅0.12 mmの引き出し、貫通ビアとスタブ、幅0.10 mmの裏面・内層線、GNDビアと3面のGND、周辺ビアの面抜きを近似。非対象信号導体、パッケージ、はんだ、ケースは含まない。FR4比誘電率4.2、導電率0.01 S/m、PEC、6面MUR、各脚50 Ω、0〜10 GHzガウス励振。入射差動波CH00を基準に時刻差を補正し、末尾25%を余弦テーパ処理。全基板のS行列ではない。

|同時励振の1 GHz振幅比|標準XY 50 µm|細分化XY 33.3 µm|
|---|---:|---:|
|CH00入力側反射|0.02536|0.02667|
|CH01入力側反射|0.00879|0.00759|
|CH00出力|0.99592|0.99594|
|CH01出力|0.99615|0.99622|

[集計](bga.csv)・[周波数応答](frequency.csv)。標準312,246セルと細分化607,430セル、観測窓0.65/0.95 ns。CH00のみ励振した標準振幅の理想整合試験でCH01の変動は約0.065〜0.070 mV。**実行時の制限**は全4計算で残留エネルギーが−17〜−20 dB程度で停止し、目標−50 dBに未到達。局所モデルで小さいことだけを根拠に基板全体や実機のアイソレーションを判断しない。J1側は[前回の別モデル](../si32/README.md)参照。

## 電源の修正

[実装BOM案](../assembly/BOM-A-DRAFT.csv)でR19/R20、R22/R23、R25/R26を同じ値の0603、±0.1%に指定。候補は[6.65 kΩ](https://jlcpcb.com/partdetail/PANASONIC-ERA3ARB6651V/C1730253)、[10 kΩ](https://jlcpcb.com/partdetail/PANASONIC-ERA3AEB103V/C190610)、[20 kΩ](https://jlcpcb.com/partdetail/TEConnectivity-CPF_A0603B20KE1/C1704732)、[31.6 kΩ](https://jlcpcb.com/partdetail/VishayIntertech-P0603H3162BBT/C4022530)。36種類126点。供給と温度係数を再確認する。

[電圧余裕](headroom.csv)は[定常推定](../pcb/dc-corners.csv)から[仮想32 mA過渡試験](../si32/supply.csv)の最大降下・上昇をそれぞれ差し引いた。下限側は1.0 Vで−2.86→+4.10 mV、1.8 Vで−16.23→+4.71 mV、2.5 Vで+7.60→+40.68 mV。公差の比較であり旧品実測ではない。1.0/1.8 Vに各470 nFを2個追加すると+7.96/+17.30 mVだが、1%のままでは1.8 Vは負の余裕。追加時の公称容量増加は各0.94 µF。電源ICの安定性、制御ループ、起動順、実負荷、温度、GND電圧変動を含まない。1.0 V系の196.45 µFは引き続き要再設計。

## 調達比較

[台数別試算](budget.csv)・[計算式](cost.py)・[S6別案](S6-precision-DRAFT.csv)。[AMD公式パッケージ表](https://download.amd.com/adaptive-socs-and-fpgas/developer/adaptive-socs-and-fpgas/package-pinout-files/s7packages/s7all.zip)で全196端子機能名が一致。[両型番とも配置配線済み](../../spartan7/fit.md)。今回S6でもreport_powerを実行し、ベクトルなしの推定は両者とも1.319 W、信頼度Medium。電力削減は見込まない。S6にはS6専用bit/MCSを使い、型番別の電源・起動・熱・信号品質を再確認する。[DS189](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Performance-Characteristics)上、−1品のDDR LVDS送信上限950 Mb/sでは1 Gbpsを満たせない。

1ドル150円固定。掲載例は[現行JLC S15](https://jlcpcb.com/partdetail/XC7S15-2FTGB196C/C1521909) $43.802、[国内S15](https://www.digikey.jp/en/products/detail/amd/XC7S15-2FTGB196C/9380268) 4,814円、[国内S6](https://www.mouser.jp/en/ProductDetail/AMD-Xilinx/XC7S6-2FTGB196C?qs=sGAEpiMZZMsWE4XtJSx%252BsXiPMpKsjmJtU2T2Dr1Zf8P9p6XdFKI6hA%3D%3D) 3,824円。[JLC S6](https://jlcpcb.com/partdetail/AMDXILINX-XC7S62FTGB196C/C5367455)は実装価格と在庫未確定。まずJLC直接調達でS6がS15より安いかを確認する。

[JLC料金表](https://jlcpcb.com/help/article/pcb-assembly-price)を参考に片面、フィーダー36種、手付け基本料と梱包を仮定。電源精密化に100〜500円/台を予備計上。海外からの[支給条件](https://jlcpcb.com/help/article/consignment-part-terms-conditions)を参考に、支給時のみ予備FPGAを仮に1個、輸入手数料を申告額の2%か最低10ドルで比較。予備数、受入可否、購入先・部品分類の制限は要確認。支給送料、追加手数料、税、造形・基板の送料、電源アダプタは別。実際の部品費や完成品価格は未確定。

|台数|S15現行・実装基板/台|S6支給想定・実装基板/台|差額/台|追加費の損益分岐点/ロット|
|---|---|---|---:|---:|
|2|19,720〜26,170円|19,636〜26,086円|84円|168円|
|5|15,538〜21,988円|13,857〜20,307円|1,681円|8,405円|
|10|14,144〜20,594円|11,930〜18,380円|2,214円|22,140円|

## 再現手順

[前回の環境](../si32/README.md#再実行)を使用。studyで下記を実行。options.pyには公式のs7all.zipをspartan7/workに配置。power.tclはspartan7からVivadoで -tclargs xc7s6ftgb196-2 を指定。発注用データの生成・送信は行わない。

~~~powershell
$py='../../sim/.venv/Scripts/python.exe'
foreach ($m in 'both','fine','single','quiet') { & ./run.ps1 $m }
& $py analyze.py
& $py sweep.py
& $py edge.py
& $py plot.py
& $py options.py
& $py cost.py
& $py verify.py
~~~

[入力・出力とログ抜粋](evidence.zip)。作業ディレクトリに展開すると、保存されたFDTDポート波形からanalyze.pyで再計算できる。ngspiceの周波数解析と電源過渡は別の回路。ngspiceのspinit未検出警告あり。全周波数点の出力を確認した。
