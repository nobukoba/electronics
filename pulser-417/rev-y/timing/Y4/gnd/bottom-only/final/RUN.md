# Y4G 標準ケースの再検査

[従来の環境とモデル](../../../board/RUN.md)と[Y4G生成](../../README.md)を使う。必ず別の作業コピーで実行する。Windows、KiCad 10.0.9、Python 3.12、Meiryo、Pillow、reportlab、pypdf、Shapely 2、NumPy、OCP、ngspice 41、Zigが必要。配布対象外の部品モデルは手元に配置。結果ファイルや作業用ログを公開するときはモデル原文を含めない。

rev-y から実行。Y4_GND=1、Y3_WORKは新規の空フォルダ、Y3_EM_CASEは未設定。コマンドごとに終了コードを確認し、失敗時は止める。

~~~powershell
python reproduce_y1g.py check
python design/y4.py
python design/y4_assembly.py
python design/y4_pack.py
python design/y4g_check.py
python design/y4g_bottom.py
python design/y4g_access.py
python design/y4g_audit.py
python design/y4g_vent.py
python design/y4g_gap.py
python design/y4g_drawings.py
python spice/y4g_probe.py
python spice/y4_monitor.py
~~~

出力の比較は元のrev-yから python design/y4g_compare.py <再生成したrev-yの絶対パス> を実行。BOM・CPL・回路図・測定点・検査結果とGerberを確認する。KiCadのバージョンやGerber命令が変われば検査器を再評価。監視試験の出力は timing/Y4/board/monitor.csv と照合。掲載在庫は確認時点の記録で、発注時に各行のSourceから再確認する。

本ページの旧分割での解析を再現する際は上の y4g_vent.py に --previous を付ける。現行の水平分割版を解析するときは別コピーに保存し、旧版の結果と区別する。0.20 mm開口版には --compare を付けない。過去のスリット比較には別の作業場所を使う。強度は[ケース手順](../case/gap020/)を参照。局所容量はY4Gのlocal4.csvを再利用。基板や測定点が変わったら抽出し直す。

~~~powershell
$env:Y3_WORK="$env:Y3_WORK/plain"
Push-Location $env:Y3_WORK
zig cc -O3 -ffast-math -march=native -shared em/seven.c -o seven.dll
if ($LASTEXITCODE) {throw "compile"}
foreach ($h in "0.25","0.2") {
  python em/y3_ports.py ./seven.dll $h
  if ($LASTEXITCODE) {throw "field"}
}
Pop-Location
$env:STABLE_WORKERS="8"
$env:OPENBLAS_NUM_THREADS="1"
python spice/y4g_recheck.py coarse --gap020
python spice/y4g_recheck.py fine --gap020
python spice/y4g_wave.py --gap020
~~~

格子の数値と開口の片側寸法を区別する。各NPZが7回の励振を完了し51列になってから回路へ渡す。原データはs7p、近似した回路がinc、計算値はgrid.csv、内部の再検査がedges.csv。実測データは別に保管する。
