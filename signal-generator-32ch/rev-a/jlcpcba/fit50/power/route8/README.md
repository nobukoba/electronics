# SG32 FIT50 ROUTE8B　2027-01-02

[ROUTE7B](../route7/)からマスク開口と配線の間隔、シルクとパッドの間隔を修正。[JLCDFM最終結果](https://jlcdfm.com/viewer?pcbUploadFileId=662255322056876034)。検査専用ZIPにNPTH 8個を外形層として収録。発注保留。75×50 mm、6層、切り欠きなし、ケースは[R11](../../../../case/R11/)、手持ちKEL J1を後付け。[2台の見積もりと在庫](quote.md)。

## JLCDFMの表示件数

各項目は表示上限あり。合計は Danger / Warning / Good の順。実装可否や実在する不良端子数はこの件数だけでは確定できない。

|版|マスク開口 Warning|シルク Warning|PCB合計|SMT合計|
|---|---:|---:|---|---|
|ROUTE7B|30|6|0 / 871 / 861|250 / 0 / 60|
|[ROUTE8 中間](https://jlcdfm.com/viewer?pcbUploadFileId=662254629074366466)|1|0|1 / 835 / 896|未実施|
|ROUTE8B 最終|0|0|0 / 835 / 897|250 / 0 / 60|

最終の Solder mask opening exposing trace と Silkscreen to pad は各0 / 0 / 50。PCB Warningの内訳はBGAパッド50、配線間隔152、線幅300、パッド間隔12、環状幅300、THTとSMD間隔17、長穴幅4。USB-Cの0.62 mm長穴は寸法維持。J2とJ3の端面距離は各1 mmでGood。BOM 38/38品種照合、CPL 136点の移動量・回転・面を旧版と照合済み。在庫は見積時に確認。発注は未実施。

SMT Danger は全てU1。端子の内外左右各50件が0.05 mm、重なり面積比50件が0.64。[AMD UG475 表A-1](https://docs.amd.com/api/khub/documents/kHyYQ6XzXnQwR2O~gaV~MQ/content#page=337)に従い銅径0.40、マスク開口径0.50 mmを維持。ペースト径0.40 mmを含め最終Gerberで196端子照合。実装前に工場の判定が必要。

## 修正と検証

- 抵抗・コンデンサ16点を最大約0.065 mm移動しCPLを更新。VBUS、PG2等の表層配線を変更。TP2のGND文字を右へ0.065 mm移動。中間版のU3.1近傍の0.13 mm指摘にはFCS_Bをランド内へ直接引き込み、TDIとarm間の0.10 mm指摘には配線間隔を再調整。
- KiCad 10のDRC・ERC・未配線・回路図差異は0件。全491ビアは穴径0.30 / 外径0.51 mm。GNDビア169個は3面接続。内層面のDFM変換前後面積差0。ref.txtは帰路の開口近傍を含むサンプリング結果で、帰路の完全な連続性は未確認。
- scan.py の before.txt と after.txt は表面の異ネット配線と開口の近接を線分単位で数えた補助検査。0.153 mm未満は213→166組。残りはU1、J1、テストポイント周辺。JLCDFMの集計条件とは異なる。
- LVDS変更はCH22_Nの折れ点2個のみ。並走区間を右に0.025 mm移動し、変更3線分の合計1.666545 mmを維持。64端点照合済み。同層同方向0.65 mm以内の並走率は全体69.06%、CH09が53.62%、CH22が50.04%。CH22の対内差3.002 mm、推定22.10 ps。全対の結果は parallel.csv と lengths.csv。
- [ROUTE4](../route4/)由来の32ch同時励振モデルで acwave.py --plot を再実行。ngspiceの周波数応答による標準負荷の1 ns設定は32対分離、−100 mV以下の最短Lowは0.738 ns。重負荷・0.2 ns短縮時は0対分離。2 ns設定は両条件で32対分離、最短Lowは標準1.801 ns、重負荷1.244 ns。別モデル wave.py の重負荷1 nsは7対分離。今回の3D電磁界再解析と実測は未実施。1 ns保証はできない。

## 再生成

このフォルダでKiCad 10 Pythonの build.py が changes.json を旧基板に適用する。変更量を再計算する場合のみ事前に同Pythonで ../filter/export_routes.py ../route7/sg32.kicad_pcb を実行し、SciPy・Shapely環境で solve.py を実行。基板は kicad-cli pcb drc --refill-zones --save-board --all-track-errors --schematic-parity -o drc.txt sg32.kicad_pcb で再充填後、KiCad Pythonで ../filter/export_routes.py sg32.kicad_pcb と export_dfm.py、通常Pythonで planes_dfm.py、u1.py、audit.py を実行。再出力時は日時等によりハッシュが変わるため再検査する。

|検査入力|SHA-256|
|---|---|
|SG32-FIT50-ROUTE8B-DFM-ONLY.zip|50089eba8098b8d5936c0806361f912682c8ee6ec50342a254aa731b22b92940|
|BOM-without-J1.csv|d1181855e2fe86e33ca2ea2fcfd65fb00066c0eeaa6d3f959e145a41d8249306|
|CPL-FIT50.csv|7937a957f7654f81ae40359e81d8f8a33dce7dcee520c568432ed1cab5fe05f6|
