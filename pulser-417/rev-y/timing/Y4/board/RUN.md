# Y4基板版を再計算する

[開発指示](../../../../AGENTS.md)、[判定計画](PLAN.md)、[Y3のセットアップ](../../Y3/RUN.md)、[従来の再現手順](../../../REPRODUCE.md)を参照する。作業場所は pulser-417/rev-y の独立したコピー。Y4直下は基板化前の比較試験。Y4/boardが今回の版。過去の結果を上書きしないよう作業用にコピーする。

Python 3.12、NumPy 2、SciPy、Pillow、OCP、KiCad 10、Zig、ngspice 41で実行。KICAD_CLI、NGSPICE、X_MODELSをY3と同様に設定する。TIのSN74LVC1G132とSN74LVC1G08、SBVM950.zip、Murata LQW18AN18NG00等がローカルに必要。モデル原本・近似係数は配布しない。U5は[TIのデータシート](https://www.ti.com/lit/ds/symlink/tlv803.pdf)に基づく機能近似でありメーカーのSPICEモデルではない。

## CADと電磁界

Y3_WORKという変数名は共通スクリプトのインターフェース。必ずY4用の空の外部フォルダを指定。初期のY3_EM_CASEは未設定とする。各コマンドの失敗時は停止し、作りかけのNPZを読ませない。供給確認だけはインターネット接続が必要であり、後日の照合で在庫は変わる。

~~~powershell
python reproduce_y1g.py check
$env:Y3_WORK="$HOME/PP417-Y4-fresh"
python design/y4.py
python design/y4_fit.py
python design/y4_supply.py
python design/y4_assembly.py
python design/y4_pack.py
New-Item -ItemType Directory "$env:Y3_WORK/em"
Copy-Item em/*.py,em/*.c "$env:Y3_WORK/em/"
Push-Location $env:Y3_WORK
zig cc -O3 -ffast-math -march=native -shared em/seven.c -o seven.dll
python em/y4_matrix.py
foreach ($mesh in '0.25','wide','thin','0.2') {
    python em/y3_ports.py ./seven.dll $mesh
    if ($LASTEXITCODE) {throw $mesh}
}
Pop-Location
Copy-Item "$env:Y3_WORK/em/local4.csv" timing/Y4/board/
$env:STABLE_WORKERS='6'
foreach ($mesh in '0.25','wide','thin','0.2') {
    python spice/y4_board.py $mesh
    if ($LASTEXITCODE) {throw $mesh}
}
~~~

Y4のGerberとケースSTLを使い7ポートを一つずつ駆動する。y3_ports.pyはポートを作るコード名。各NPZは51列、終端時刻1019 ps超を確認。電磁界計算中に回路図の文字と記号を移動し、KiCadで再生成した。再生成前後でPTH・NPTHと外形が同じこと、電磁界計算の銅箔格子4条件で表裏とも差分0セルを確認した。

## 保存済み等価回路を使う場合

上のCADと電磁界を省略する場合は、同じ環境で python spice/y4_board.py 0.25 --saved のように4条件すべてを再実行。次に下記を実行する。シミュレーションには時間がかかる。

~~~powershell
python spice/y4_local.py 0.25
python spice/y4_local.py 0.2
python spice/y4_stress.py
python spice/y4_trim.py
python spice/y4_joint.py
python spice/y4_monitor.py
python spice/y4_stop.py
python spice/y4_rail_board.py
python spice/y4_net_board.py
python spice/y4_edges.py
python spice/y4_summary.py
python spice/y4_plot.py
~~~

gridは7ポートをY4に更新し、ベース・駆動側は比較用の旧局所モデル。localはさらにY4の0.125 mm格子、16 mm範囲の静電容量行列でBASE、LOGIC、ZDRVの容量を置換。局所モデルでは基準面への残容量をSHIELDに近似。local4.csvは抽出した行列。nomはidx 9と45。先頭103件は受信容量5 pFで、追加の3 m・10 pFの21件を混ぜない。stressは選択条件の複合公差96件と時間刻み・積分法の8件。試験した回路定数はy4_board.active、U5は定常試験で開放済みを仮定。収束しないときはthermal.probeが時間刻みを短縮する。requested_psは指定値。別積分法の結果はmethod列で区別する。

monitorは電圧検出・遅延・ヒステリシスとENのRCを低速で評価。stop_checkedは起動済みまたは低電圧で静止した状態から実際の発振帰還R1/C1と3 m線路を含めて計算する。event_usの0は通常動作、−1と−2は2.8と2.4 Vでの停止、正値は電圧降下の開始時刻。初期の定電圧源を1点PWLで与えたテストはVINの初期化が不適切で破棄し、直流源と明示した初期状態で再計算した。実際のスイッチ投入波形はこの2種類の試験を結合した結果ではない。

railは2.456～2.5375 Vを強制した感度試験。edgesは内部の再交差条件を抽出し、VBEと比較する。min_mVは絶対最小値で、peak_mVは初期値との差。jointはY4局所容量を使った追加同時公差試験。trimはR13とC7の比較。

Y4.cir単体は公称3 m。y4_net_board.pyはX_MODELSにcoil18-y4.incを生成する。ローカルでこのファイルとTIの2ファイルを作業コピーのY4.cirと同じ場所に置き、.spiceinit に set ngbehavior=ps を指定して ngspice -b Y4.cir を実行。モデルと生成したコイルの内部定数は公開しない。
