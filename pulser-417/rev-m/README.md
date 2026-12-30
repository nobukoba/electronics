# PP417 Rev M　29 × 25.5 mm 基板

[Rev L](../rev-l/) の31 × 25.8 mmから外形を変更。基板面積799.8 → 739.5 mm²（約7.5%減）。CR2032、側面スイッチ、負荷検出、出力整形回路、10個の測定パッドを維持。C1を縦置きにし、電池ホルダーとSW1の位置、電池配線、TIME、TP1を調整。後端の取付穴2個を廃止。電池ホルダーの外形近似は右端から0.3 mm、上側の電池タブの銅箔端は基板端から0.365 mmのため、実装ずれと面付けの確認が必要。

![部品側、端子が右](docs/bottom.png)

[表面](docs/top.png)・[測定点の新座標](docs/probes.csv)・[共通回路図](docs/circuit.pdf)・[共通KiCad](docs/PP417-M-KiCad.zip)・[SMA専用KiCad](jlcpcba/SMA-only-KiCad.zip)

[測定手順はRev Lと共通](../rev-l/)。基板上のGが同軸の基準。電池の負極である2に接地型オシロのグランドをつながない。

## JLC向け試作見積用

- [SMA専用](jlcpcba/SMA-only/) はJ1の穴重なりを避ける構成。LEMOには交換不可。
- [共通SMA](jlcpcba/shared-SMA/) と [共通LEMO 00](jlcpcba/shared-LEMO/) は同じ基板で一方だけ実装。SMAは穴へのはんだ流れ、LEMOは調達とP10の仕上がり穴径の確認が必要。
- 同じフォルダ内のGerber・BOM・CPLをセットで使う。Rev LのCPL・ケースとの混用不可。[実装メモ](jlcpcba/assembly-notes.txt)。Standard両面、FR-4 1.6 mm、1 oz、ENIG。実装は26点。assemblyのDNP版は端子後付け用。

## Rev M専用ケース

|端子|本体 mm|端子込み長さ mm|M2皿ねじ|造形用STL|組立確認|
|---|---|---:|---|---|---|
|SMA|31.6 × 28.3 × 11.35|39.8|Y826-0210 10 mm ×2|[下](compact/fit/base-sma.stl)・[上](compact/fit/lid-sma.stl)|[STEP](compact/fit/fit-sma.step)|
|LEMO|31.6 × 28.3 × 13.70|40.24|Y826-0212 12 mm ×2|[下](compact/fit/base-lemo.stl)・[上](compact/fit/lid-lemo.stl)|[STEP](compact/fit/fit-lemo.step)|

[金具の購入先](../rev-l/compact/) は従来と同じ。UNT-02六角ナットも2個。基板を上から入れ、スイッチと端子を合わせ、電池の＋面を上にする。ふたを端子側へ1.1 mmずらした状態で下ろし、後ろに滑らせて爪2個を壁の開口に入れる。前側のねじ2本を締める。外すときはナットをテープで押さえ、ねじを抜いて端子側へ滑らせてから持ち上げる。爪のかかりは公称0.6 mm。造形公差、保持力、開閉耐久性は試作時に確認する。

## 検証範囲

KiCad 10.0.9で各基板のERC・DRC・未配線・回路図不一致0件。3種類のGerberで外形、取付穴2個、SW1位置決め穴2個、10個の測定点を確認。CADでは近似形状を含む各33形状と基板挿入・ふた移動の離散位置を検査し、STLの閉鎖性を確認。[LEMO公称距離](compact/lemo-gaps.csv)はホルダー0.74 mm、ふたと下ケース各0.50 mm。[SMA公称距離](compact/sma-gaps.csv)・[ナット回転余裕](compact/nut-check.csv)。実機・JLC審査は未確認。旧版の波形や電界解析は参考値。新配線の寄生抽出と[U3の瞬時電流の許容確認](../rev-k/jlcpcba/margin/)は未完了。

再生成はこのディレクトリで python design/schematic.py、python design/board.py、kicad-cli pcb drc --refill-zones --save-board -o drc.rpt pcb/pulser-417.kicad_pcb、python design/orders.py、python design/check_pads.py の順。ケースは python compact/build.py（OCPとKiCad 10のLEMOモデル使用）。
