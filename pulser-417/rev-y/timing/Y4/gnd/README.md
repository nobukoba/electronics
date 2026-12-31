# Rev Y4G ｜ GND基準・裏面12測定点

[裏面34点のみ実装する版](bottom-only/)　BT1とJ1は手元で取り付ける。Economic候補。両面36点版と区別し、変更時は design/y4g_bottom.py で再生成・照合する。製造保留。

**設計確認用、製造保留。** [Y4](../board/)から回路と部品を変えず、同軸外皮のネット名をSHIELDからGNDに統一した。基板寸法は31.15 × 25.50 mm。出力はGNDに対する負パルス。

[回路図](circuit.pdf) ・ [KiCad一式](Y4G-KiCad.zip) ・ [基板表](top.png) ・ [測定点の座標](probes.csv) ・ [検証条件](PLAN.md) ・ [ngspice結果](probe-load.csv)

[JLC製造条件と未決事項](JLC.md) ・ [Gerber検査27項目](jlc-check.csv) ・ [裏面シルク](bottom.png)

![裏面の測定点](probe-map.png)

[実装イメージ](bottom.png) ・ [12点の隙間一覧](clearances.csv)

## 回路図の読み方

[日本語のA4回路図を拡大](circuit.png)。上段はU1の発振帰還とU2・U3のパルス生成。中段は左端のLOGICからQ1を経て右端のJ1までを追う。R10はL1と、R13はC7と並列。L2の実装は27 Ω抵抗。下段は電源、監視、バイパス。橙色のTP番号は基板裏面の測定点。

![出力経路](output.png)

図面の再配置前後で96ピンのネット名を比較し全件一致。KiCad 10.0.9のERC、DRC、回路図との不一致はいずれも0。回路図はA4横を維持。日本語表示はメイリオ。再生成時はdesign/y4g_layout.incを同梱する。

## プローブの接触確認

896f2c2からTP10～12を移動し、U5の表示用STEPモデルのみ180°回転。部品位置、ピン番号、CPL角度に変更なし。旧版の同名Gerberとの混用を避ける。修正版はTP12中心が裏面左端から14.67 mm、上端から10.50 mm。初期案ではTP12がINV配線と接触したため破棄した。

|端子|径 mm|最寄りの部品外形まで mm|最寄りのランドまで mm|
|---|---:|---:|---:|
|TP10 GND|0.84|0.325 U5|0.340 R15|
|TP11 VIN|0.76|0.305 U5|0.360 C13|
|TP12 BASE|0.62|0.420 Q1|0.224 Q1|

12点すべてで、パッド外周から部品の矩形包絡まで0.30 mm以上、他のランド・測定点まで0.20 mm以上。KiCadのSTEPモデルでもパッドと部品の投影は分離し、U5とQ1の各リードは対応ランドの中心線に一致。SW1とJ1の基板裏側は別途矩形近似で確認。電池ホルダーは表面。ケースとねじを外し、裏から1点ずつ垂直に当てる。先端径0.30 mmの直線部が4 mm以上、狙いのずれが半径0.10 mm以内と仮定し、直径0.50 mmの円柱で試験した。最小のTP12でも針の外縁からパッド縁まで0.06 mm残る。

これは公称形状での確認。実際のはんだの盛り、マスクずれ、部品位置ずれ、斜め進入、太いプローブの肩、同時接触は未検証。TP12の近くでは絶縁された細針を使い、Q1の端子に滑らせない。

## ケースを開けて裏面を測定する

|シルク|測定点|用途|
|---|---|---|
|G|TP3・TP10 GND|同軸外皮と同じ0 V。接地式オシロの基準|
|2|TP2 VEE|電池負極。安定化時−2.5 V|
|1|TP1 BAT_P|スイッチ手前の電池正極|
|11|TP11 VIN、直径0.76 mm|スイッチ後、U4入力・U5監視電圧。裏面左端から14.70 mm、上端から20.46 mm|
|B|TP12 BASE、直径0.62 mm|Q1の1番ピン。裏面左端から14.67 mm、上端から10.50 mm|
|4～9|TP4～TP9|EN、TIME、CLK、DELAY、INV、DRVの順|

電池3.0 V・SW1オン・安定化時のTP11はGNDに対して約+0.5 V。U5が見るのはVIN − VEE（公称検出2.93 V）。フローティングのテスターでTP11とTP2間を測るか、GND基準の2チャンネルを差し引く。ICのデータシートでGNDと記載された端子を図中ではVEEとした。**接地式オシロでJ1外皮とVEEを短絡しない。** Q1はTP12とTP2の電位差がVBE。出力を評価するときは内部プローブを外し、J1を50 Ωで一度だけ終端する。

## 設計照合

KiCad 10.0.9でERC、DRC、未配線、回路図との不一致はいずれも0。元の15ビア、部品位置、BOM・CPLは維持。VINのU4側はT字分岐に整理し、全154配線区間。BASEに幅0.22 mm、長さ約0.453 mmの分岐を1本追加。12点ともステンシル開口なし。

[Gerber](Y4G-SMA-DFM-Gerber.zip)・[BOM](Y4G-SMA-BOM.csv)・[CPL](Y4G-SMA-CPL.csv)・[審査依頼案](DFM.md)はこの版の組。assembly.csvの在庫は旧Y4確認時点。発注や再見積もりは行っていない。

## TP12負荷の影響

局所静電容量行列のBASE対角成分は0.5791から0.6010 pFへ増加。旧7ポートに新しい局所容量を組み合わせ、TP12からGNDに10 MΩと容量の並列負荷を仮定。3 m、25 ℃、50 Ω・5 pFの計算値は以下の通り。

|条件|波高 mV|半値幅 ns|
|---|---:|---:|
|旧版|−797.03|3.399|
|新基板、プローブなし|−797.00|3.399|
|新基板、1 pF|−795.71|3.402|
|新基板、10 pF|−783.48|3.435|

0、25、70 ℃と1、3 mを組み合わせた24件で再トリガー0、復帰後の谷は最悪−0.52 mV。パッド単独の影響は小さいが、10 pFでは公称波高の±1%を外れる。グランドリードやプローブ帯域は未モデル化。3 m公称で正側+10.99 mV、裾9.56 mVのため±2 mVは未達。旧版の波高公差、内部再交差、電池低下時の最終パルス、SMA嵌合、全波モデルの精度に関する制約も残る。

## 再現方法

[旧版の前提環境](../board/RUN.md)と同じ作業コピーで、rev-yから以下を実行。Y4_GNDを設定しない場合は旧版を再生成するので注意。Gerber検査はShapely 2、接触検査はOCPとKiCad 10の3Dライブラリ、配置図はPillowとArialを使用。7ポートは旧版を固定し、Gerberから局所容量のみ再抽出。SPICE内部のvpは実基板GND、ノード0はVEEのまま。

~~~powershell
$env:Y3_WORK="$HOME/PP417-Y4G-fresh"
$env:Y4_GND="1"
python reproduce_y1g.py check
python design/y4.py
python design/y4_assembly.py
python design/y4_pack.py
python design/y4g_check.py
python design/y4g_jlc.py
python design/y4g_access.py
python design/y4g_map.py
New-Item -ItemType Directory "$env:Y3_WORK/em"
Copy-Item em/*.py "$env:Y3_WORK/em/"
python "$env:Y3_WORK/em/y4_matrix.py"
Copy-Item "$env:Y3_WORK/em/local4.csv" timing/Y4/gnd/
python spice/y4g_probe.py
Remove-Item Env:Y4_GND
~~~
