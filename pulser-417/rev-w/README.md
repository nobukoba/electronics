# PP417 Rev W　1コイル標準版

**[共通基板＋SMAの試作用セット](packages/PP417-W-shared-SMA-Standard-DRAFT.zip)** ｜ [BOM](jlcpcba/shared-SMA/shared-SMA-BOM.csv) ｜ [CPL](jlcpcba/shared-SMA/shared-SMA-CPL.csv) ｜ [回路図](docs/circuit.pdf) ｜ [KiCad](docs/PP417-W-KiCad.zip) ｜ [ngspice](spice/)

CR2032、2.5 V、31.15 × 25.5 mm、M2皿ねじ4本、[測定パッド10点](docs/probes.csv)は維持。[SMA用SLAケース](compact/sma-case.zip)・[LEMO用SLAケース](compact/lemo-case.zip)を更新。出力は共通基板＋1 m同軸、50 Ωで公称−799 mV。実測・JLCの実装承認前。[製造確認と在庫](assembly/review.md)・[電界抽出と更新後の波形](em/README.md)を参照。U3の出力電流と実装条件は未承認。

### 同一基板の組み替え

|位置|Standard（標準）|Dual（比較用）|
|---|---|---|
|L1|82 nH|82 nH|
|L2|**10 Ω抵抗**|27 nH|
|R6 / R9|3.9 kΩ / 18 Ω|22 kΩ / 22 Ω|
|C9 / C12|6.8 pF / 1 pF|10 pF / 10 pF|
|R10 / C14|未実装、ペーストなし|1 kΩ / 10 pF|
|C10|27 pF|27 pF|

L2は両方式で同じ位置を指す。交換時は表の差分7点を変更する。標準のL2には0603抵抗 C22859を載せる。1 pFのC12は浮遊容量の影響を受けるので、初回試験は基板上のプローブを外し、J1から測定する。

[6構成の製造セット](packages/)は共通SMA、共通LEMO、SMA専用それぞれにStandardとDualがある。端子は一方のみ。各ZIPのBOM・CPL・Gerberを組で使用する。共通版Dualの[KiCad](docs/PP417-W-Dual-KiCad.zip)も同梱。assembly内のDNP-J1は端子を自分で取り付ける場合の中間データ。JLCには端子を含む製造セットを使う。J1の手付け、向き、共通穴へのはんだ流入、LEMO調達を[実装メモ](jlcpcba/assembly-notes.txt)に従って確認する。

KiCad 10のERC・DRC・未配線・回路図との不一致は両方式とも0件。端子構成ごとに裏面ペースト以外の製造層はバイト単位で同一。標準28点、Dual 30点。発注前に実装プレビューを確認する。[初回動作試験](../rev-u/docs/bench.md)はSHIELD（TP3またはTP10）を基準に行う。

再生成はKICAD_CLIを設定し、ここで python design/schematic.py、python design/board.py、kicad-cli pcb drc --refill-zones --save-board -o drc.rpt pcb/pulser-417.kicad_pcb、python design/orders.py、python design/check_pads.py、python design/packages.py の順。
