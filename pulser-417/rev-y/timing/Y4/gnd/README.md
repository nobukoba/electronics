# Rev Y4G ｜ GND基準・裏面12測定点

**設計確認用、製造保留。** [Y4](../board/)から回路と部品を変えず、同軸外皮のネット名をSHIELDからGNDに統一した。基板寸法は31.15 × 25.50 mm。出力はGNDに対する負パルス。

[回路図](circuit.pdf) ・ [KiCad一式](Y4G-KiCad.zip) ・ [基板表](top.png) ・ [測定点の座標](probes.csv) ・ [検証条件](PLAN.md) ・ [ngspice結果](probe-load.csv)

![裏面の測定点](bottom.png)

## 回路図の読み方

[日本語のA4回路図を拡大](circuit.png)。上段はU1の発振帰還とU2・U3のパルス生成。中段は左端のLOGICからQ1を経て右端のJ1までを追う。R10はL1と、R13はC7と並列。L2の実装は27 Ω抵抗。下段は電源、監視、バイパス。橙色のTP番号は基板裏面の測定点。

![出力経路](output.png)

図面の再配置前後で96ピンのネット名を比較し全件一致。KiCad 10.0.9のERC、DRC、回路図との不一致はいずれも0。変更は回路図とローカルシンボルのみ。PCB、製造ファイル、波形評価は従来どおり。日本語の表示にはメイリオを使用した。再生成時はdesign/y4g_layout.incを同梱する。

**機械的な制約**　TP10はU5の下に一部が入り、TP11とU5の公称隙間は約0.04 mm。TP12はQ1の同一ネットのランドと約0.116 mm重なる。U5の3D表示は180度の修正が必要。これらは図面の整理では解消しない。プローブの接触やはんだの状態は実測前。

## ケースを開けて裏面を測定する

|シルク|測定点|用途|
|---|---|---|
|G|TP3・TP10 GND|同軸外皮と同じ0 V。接地式オシロの基準|
|2|TP2 VEE|電池負極。安定化時−2.5 V|
|1|TP1 BAT_P|スイッチ手前の電池正極|
|11|TP11 VIN、直径0.90 mm|スイッチ後、U4入力・U5監視電圧。裏面左端から14.70 mm、上端から20.05 mm|
|B|TP12 BASE、直径0.70 mm|Q1の1番ピン。裏面左端から15.07 mm、上端から10.63 mm|
|4～9|TP4～TP9|EN、TIME、CLK、DELAY、INV、DRVの順|

電池3.0 V・SW1オン・安定化時のTP11はGNDに対して約+0.5 V。U5が見るのはVIN − VEE（公称検出2.93 V）。フローティングのテスターでTP11とTP2間を測るか、GND基準の2チャンネルを差し引く。ICのデータシートでGNDと記載された端子を図中ではVEEとした。**接地式オシロでJ1外皮とVEEを短絡しない。** Q1はTP12とTP2の電位差がVBE。出力を評価するときは内部プローブを外し、J1を50 Ωで一度だけ終端する。

## 設計照合

KiCad 10.0.9でERC、DRC、未配線、回路図との不一致はいずれも0。153配線区間、15ビア、既存部品のピンと位置、BOM・CPLは参照名の変更を除き同一。追加端子は両方とも既存配線上に置いた。12点とも裏面の銅箔とマスク開口のみ。ステンシル開口なし。BはQ1のランドと一部共通。実物での操作性は未確認。

[Gerber](Y4G-SMA-DFM-Gerber.zip)・[BOM](Y4G-SMA-BOM.csv)・[CPL](Y4G-SMA-CPL.csv)・[審査依頼案](DFM.md)はこの版の組。assembly.csvの在庫は旧Y4確認時点。発注や再見積もりは行っていない。

## TP12負荷の影響

局所静電容量行列のBASE対角成分は0.5791から0.5907 pFへ増加。旧7ポートに新しい局所容量を組み合わせ、TP12からGNDに10 MΩと容量の並列負荷を仮定。3 m、25 ℃、50 Ω・5 pFの計算値は以下の通り。

|条件|波高 mV|半値幅 ns|
|---|---:|---:|
|旧版|−797.03|3.399|
|新基板、プローブなし|−797.02|3.399|
|新基板、1 pF|−795.72|3.402|
|新基板、10 pF|−783.49|3.435|

0、25、70 ℃と1、3 mを組み合わせた24件で再トリガー0、復帰後の谷は最悪−0.52 mV。パッド単独の影響は小さいが、10 pFでは公称波高の±1%を外れる。グランドリードやプローブ帯域は未モデル化。3 m公称で正側+10.99 mV、裾9.56 mVのため±2 mVは未達。旧版の波高公差、内部再交差、電池低下時の最終パルス、SMA嵌合、全波モデルの精度に関する制約も残る。

## 再現方法

[旧版の前提環境](../board/RUN.md)と同じ作業コピーで、rev-yから以下を実行。Y4_GNDを設定しない場合は旧版を再生成するので注意。7ポートは旧版を固定し、Gerberから局所容量のみ再抽出。SPICE内部のvpは実基板GND、ノード0はVEEのまま。

~~~powershell
$env:Y3_WORK="$HOME/PP417-Y4G-fresh"
$env:Y4_GND="1"
python reproduce_y1g.py check
python design/y4.py
python design/y4_assembly.py
python design/y4_pack.py
python design/y4g_check.py
New-Item -ItemType Directory "$env:Y3_WORK/em"
Copy-Item em/*.py "$env:Y3_WORK/em/"
python "$env:Y3_WORK/em/y4_matrix.py"
Copy-Item "$env:Y3_WORK/em/local4.csv" timing/Y4/gnd/
python spice/y4g_probe.py
Remove-Item Env:Y4_GND
~~~
