# Rev K　波形の比較試作用部品表

**試作見積用。JLCの実装審査とU3の短パルス許容確認は未完了。** はんだ付けを全て依頼する場合の第一候補はSMA専用。LEMOへ変更不可。

- [SMA専用Gerber](../SMA-only/SMA-only-Gerber.zip)・[変更BOM](SMA-only-margin-BOM.csv)・[CPL](../SMA-only/SMA-only-CPL.csv)・[見積時の依頼文](review-SMA.txt)
- [変更後のSMA専用KiCad](SMA-only-margin-KiCad.zip)・[共通KiCad](shared-margin-KiCad.zip)・[共通回路図](shared-margin.pdf)
- [検査コード](../../design/check_margin.py) をKiCad 10.0.9で実行。両基板ともERC、DRC、未配線、回路図不一致0件。3構成とも変更BOM・CPL一致（表2点、裏24点、計19品種）。再生成した各11ファイルを照合。Gerberは属性・描画順・開口番号の差を除いた図形比較。JLCライブラリの角度と実部品の適合は別途確認。
- [Standard PCBA](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)の最小70 × 70 mmに対して単板31 × 25.8 mm。[捨て板追加](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)と端子の後付け工程、個片納品を要確認。共通SMAは穴へのはんだ流れ、LEMOは調達・穴径に未解決点あり。
- [U3の電流解析](../../spice/check_current.py) は同じTIモデル・公称寄生・5 ps刻み・強制駆動。2.7 / 3 / 3.2 Vで吸い込みピーク86 / 116 / 130 mA、50 mA超の累計約0.48 / 0.55 / 0.59 ns。[TI仕様書](https://www.ti.com/lit/ds/symlink/sn74lvc1g38.pdf)の±50 mAは連続出力電流の絶対最大定格。モデルの瞬時値で適否は確定できない。TIに反復パルス許容を確認するか、電流制限を再設計して波形を再検証する。実機の起動と繰り返し波形も未確認。

基板・M2ケース・実装位置は共通。回路図と元のBOMに対する変更は次の2点。標準の設計生成スクリプトは元の値を出力する。比較試作ではこのフォルダのBOMを優先する。

|部品|現行|変更案（0603）|JLCPCB|照会時のcanPresaleNumber|
|---|---|---|---|---:|
|R5|150 Ω|180 Ω ±1% UNI-ROYAL 0603WAF1800T5E|[C22828](https://jlcpcb.com/partdetail/C22828)|1958192|
|C12|2 pF|1 pF FH 0603CG1R0C500NT|[C37117](https://jlcpcb.com/partdetail/C37117)|49854|

両方Extended。見積時に在庫・追加料金・C12の公差を再確認。表示数は確保数ではない。次のいずれか1組を使う。[端子別の実装条件](../)は同じ。LEMOは別途調達確認が必要。

|BOM|GerberとCPLの取得先|
|---|---|
|[shared-SMA](shared-SMA-margin-BOM.csv)|[同名の基板](../shared-SMA/)|
|[SMA-only](SMA-only-margin-BOM.csv)|[同名の基板](../SMA-only/)|
|[shared-LEMO](shared-LEMO-margin-BOM.csv)|[同名の基板](../shared-LEMO/)|

## TIモデルでのngspice比較

[計算コード](../../spice/margin.py)・[全252件](../../spice/margin.csv)。[元の環境](../../spice/)で python margin.py を実行。50 Ω、25 ℃、10 ps。各案は公称、乱数16組、C10とC12だけを上下限に振った4組を2.7、3、3.2 Vと寄生2組で評価。抵抗R5/R6/R8は±1%、C9/C11は±5%、C10/C12は±0.25 pFを仮定。端子2 nH固定。ドライバ容量・コンデンサESL・MID追加容量は標準3 pF/0.6 nH/0 pF、比較1 pF/0.9 nH/0.3 pF。

|指標|現行|変更案|
|---|---:|---:|
|標準・公称3 Vの負ピーク mV|−99.06|−99.10|
|同 半値幅 ns|3.407|3.388|
|同 PM4に対するRMSE mV|2.495|2.653|
|標準寄生の最大逆振れ mV|0.233|1.699|
|比較寄生の最大逆振れ mV|6.759|2.159|
|ピークまでに各波形の10%を複数回横切った条件|60/126|0/126|

寄生条件をまたいだ最大逆振れは減るが、標準寄生の最大値と公称波形誤差は増える。変更案の負方向振幅は2.7 Vで81.60〜88.64 mV、3 Vで95.50〜103.36 mV、3.2 Vで103.22〜111.60 mV。電圧依存は残る。固定しきい値での動作保証や不良率の推定には使えない。強制トリガの単発解析につき発振開始・繰り返し動作・電池寿命は対象外。両案を実機の50 Ω終端で比較し、使用するディスクリミネータで二重トリガの有無を確認する。
