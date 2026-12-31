# PP417 Rev Y | プラスチックシンチレータ＋PMT用の試験パルサー

[Rev Y4G 測定点12個の最新版](timing/Y4/gnd/)　J1外皮＝GND 0 V、電池負極＝VEE −2.5 V（安定時）。TP11 VIN、TP12 BASE追加。製造保留。

[変更前のRev Y4基板・評価](timing/Y4/board/)　12 pF・270 Ω・U5。製造保留。裾、波高のばらつき、低電圧移行、内部波形、電磁界の収束とSMA実装の制約を確認すること。旧版の製造データを混用しない。

[Y4 改善候補の試験](timing/Y4/)　回路上の検討のみ。製造保留。

[Rev Y3評価](timing/Y3/)　製造保留。3 m・5 pF公称で負側を改善。裾、起動、低電圧、負荷条件とSMA実装に制約あり。旧版の発注データを流用しない。

[旧版Y2追加検証](timing/Y2/audit/)　製造保留。Y2電磁界の格子によって再通過判定が変化。旧版の結果を製造判断に使わない。

[Rev Y2 の評価と判定](timing/Y2/)　1 m公称は−799.2 mV、裾1.56 mV。長尺の反射と雑音による再通過が残るため製造保留。基板と部品表をY1Fと混ぜない。

**製造公差と低温を含めた試作候補は[Y1F](timing/short5/stability/fab/)。** 基板は[Y1G](timing/short5/stability/)と共通で、R7を5.6 kΩへ変更。 [AI向け再現手順](REPRODUCE.md)と[旧版Y1K・Y1の比較](timing/README.md)を参照。以下は比較元のRev Y。 目標は1 m同軸の先で50 Ω終端、−800 mV、半値幅3.4 ns。以下は計算値で、実測と実装審査は未完了。Phillips純正回路の復元ではない。

![SMA組立と分解図](compact/assembly.jpg)

[回路図](docs/circuit.pdf) · [基板表](docs/top.png) · [基板裏](docs/bottom.png) · [KiCad](docs/PP417-Y-KiCad.zip) · [部品表](assembly/parts-Y.csv) · [測定点](docs/probes.csv) · [SMA機構](compact/sma-case.zip) · [LEMO機構](compact/lemo-case.zip)

## 部品と図面の変更

- R1、R3、R4を105 kΩから[100 kΩ](https://jlcpcb.com/partdetail/C25803)へ統一。発振時定数は同じ容量なら約4.8%短くなる。R11は[560 Ω](https://jlcpcb.com/partdetail/0603WAF5600T5E/C23204)。BASEからSHIELDへR12を追加し、R6と同じ[3.9 kΩ](https://jlcpcb.com/partdetail/C23018)を使用。いずれも0603。C5とR11を移設し、BASEとINVの配線を変更。標準版はL1が82 nH、L2位置には10 Ω。
- Q1は2SC3356を維持。最終基板の回路で2N3904相当の仮定に替えると−615 mV、4.69 ns。これは特定メーカー品の保証値ではない。Q1の代替品はピン配列と高周波特性を確認して再解析する。
- R12で非駆動時のベースを約0.33 Vへ引き上げる。スイッチON時に約0.556 mAの追加消費（24時間で約13.4 mAh）。これは分圧経路だけの値。電池寿命と高温時の漏れは要測定。節電を優先する比較はR12未実装で可能だが、二次パルスは約−18.75 mVまで増える。

## 電磁界と回路の反復

**Rev YのSMA波形は[2ポートを組み込んだngspice再評価](spice/sma.md)を参照。** 以下の旧結果は比較用に保持した。

追補として[基板全体、SMA、ケースを含む3D FDTD比較](em/whole.md)を実行した。これは独立した逆方向試験で、下記のngspice定数に反映していない。

1. Rev Xでは二次パルスが約−28 mV。新しい配置の初回容量抽出後、R11/R12を680 Ω/4.7 kΩとすると−785.9 mV、3.509 ns、二次−7.73 mV。560 Ω/3.9 kΩで−795.5 mV、3.465 ns、二次−8.19 mV。これらは途中の計算メモ。以降のファイルは最終形状が対象。
2. [3D静電界](em/matrix.py)で両面Gerberの16 mm角、7ネットについて0.125、0.10 mm格子で[容量行列](em/jlc-matrix.csv)を再抽出。周囲導体は基準電位に集約。非対角項を相互容量、行和を対基準容量にした。
3. [3D FDTD](em/yee.c)でJ1中央の断面を長さ16 mmに伸ばした線路を解析。信号幅はGerber上1.30 mm、格子上1.25 mm、比誘電率4.3、側方間隔0.25、0.375、0.3125 mmで[比較](em/yee.csv)。最終間隔の2点平均は格子62.5 µmで47.59 Ω、52.08 µmで47.72 Ω。空気での遅延は3.33 ps/mm。完全導体、均一断面の近似で、実際の端部、貫通穴、コネクタ内部、ケースや基板全体の放射は含まない。
4. Gerber断面の[準静的計算](em/shared.csv)は52.46 Ω。格子上の導体境界とモデルの差を含むため、両推定で50 Ωを挟む間隔を選択した。4.4 mm分を伝送線路としてngspiceに戻すと−795.45対−795.83 mV。[比較表](spice/compare.csv)を参照。この差は実機誤差の上限ではない。

![PM4参考波形と計算](spice/rev-y.png)

## 計算結果

|10 ps指定、25 °C|負ピーク|半値幅|ピーク前の逆振れ|正側最大|15〜50 nsの最小|
|---|---:|---:|---:|---:|---:|
|[標準](spice/corners.csv)|−795.45 mV|3.465 ns|3.87 mV|+5.15 mV|−8.19 mV|
|[Dual](spice/dual.csv)|−807.11 mV|3.497 ns|1.88 mV|+3.83 mV|−8.62 mV|

- 各49条件。標準版の受動部品・寄生変動12例で−804〜−785 mV。Q1、電源、終端も振った24例で−809〜−765 mV、半値幅3.36〜3.67 ns。別枠の低速Q1は−742 mV、3.75 ns。これらは感度試験で製造歩留まりの予測には使えない。CSVのpeak_mVは絶対値。
- [遅延試験](spice/delay_test.csv)では二次パルスは標準で主ピークの約26.3 ns後。R2で時刻が変わる。[長時間解析](spice/long.csv)で50 ns以降1.45 µsまで正の裾が残る。2 ps指定でも標準は−795.45 mV。U3モデルの瞬間電流約29 mAとQ1のコレクタ電圧の負振れも実測する。
- TIのロジック2種は公式PSpiceモデル。Q1は推定値、LDOと発振入力は簡略モデル。単発解析なので実際の繰返し周波数、電池終止時の電圧降下、起動と二重計数は実測が必要。接地はSHIELD（TP3/TP10）。接地同軸使用時にTP2へ接地クリップをつながない。

## 機構と製造

基板31.15 × 25.50 mm。SLAケース本体34.35 × 28.70 mm、高さSMA 11.40 mm、LEMO 13.85 mm。コネクタ突出を除く。選択実装は1個のみ。電池ホルダー等のSTEPは干渉確認用の包絡形状、画像内のクリップは説明用。標準版で[ナット隙間](compact/nut-check.csv)が対辺8 mmで2.49 mm、外径10 mm・奥行6 mmで1.90 mm。[LEMO側の隙間](compact/lemo-gaps.csv)も参照。造形収縮、はんだ厚、ねじの座りは試作確認する。

[共通SMA標準の製造候補](packages/PP417-Y-shared-SMA-Standard-DRAFT.zip)は32点。Dualは34点。各ZIP内部のGerber、BOM、CPLを組で使う。KiCad 10でERC、DRC、未配線、回路図不一致は各0件。10測定点を検査済み。[保存ページからの在庫集計](assembly/availability.csv)は引当保証なし。C496550は手はんだ区分。共通穴へのはんだ流れ、分割方法、完成板厚を[JLC実装指示](jlcpcba/assembly-notes.txt)に沿って審査依頼する。LEMOのC3195418は集計時在庫0。M2皿ねじ（SMAは長さ10 mm、LEMOは12 mm）とナット4組、電池、ケースの組立は別工程。未発注。

## 再計算

[AI向け手順](../AGENTS.md)で設計を再生成し、[モデル入手手順](spice/README.md)でTIモデルを用意。Python 3.12、NumPy、Pillow、SciPy、ngspice 41。X_MODELSにモデルのフォルダ、NGSPICEに実行ファイルを指定。以下はrev-yから実行する。Windowsではccをzig cc等に、共有ライブラリ名をyee.dllに読み替える。形状変更時はpropagate.pyの断面、extract.pyの長さも合わせる。

```sh
python em/matrix.py
python em/shared.py
cc -O3 -shared -fPIC em/yee.c -o yee.so -lm
python em/propagate.py ./yee.so
python spice/extract.py
python spice/opt.py
python spice/corners.py
python spice/dual.py
python spice/compare.py
python spice/long_test.py
python spice/delay_test.py
python spice/plot.py
python spice/check_models.py
```

機構はcadquery-ocpで compact/build.py、画像はMitsuba 3で compact/render.py、ArialとPillowで compact/sheet.py を順に実行。各STEPとSTLはcompact/fitに生成される。メーカーのモデルはコミットしない。
