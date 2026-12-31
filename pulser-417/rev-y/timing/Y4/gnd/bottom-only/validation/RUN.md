# Y4G 片面実装・SMA・スリット付きケースの再計算

[親版の手順](../../README.md)でY4Gの作業用エクスポートを作り、Y3_WORKをそのまま使用する。以下は rev-y の作業コピーで実行する。既存レポートを上書きするため別コピーを使う。[環境・モデル](../../../board/RUN.md)を用意。部品モデルは配布しない。Y3_EM_CASE は未設定。vent と plain は新規に作る。Y4のねじ座逃げありの形状を継承し、公式Gerberの基準ネットをGNDとして読み込む。7ポートの番号が変わるためSHIELDとGNDを同時に辞書登録しない。

~~~powershell
python design/y4g_bottom.py
python design/y4g_vent.py --compare
$base=$env:Y3_WORK
$env:STABLE_WORKERS="6"
$env:OPENBLAS_NUM_THREADS="1"
foreach ($case in "plain","vent") {
    $env:Y3_WORK="$base/$case"
    Push-Location $env:Y3_WORK
    zig cc -O3 -ffast-math -march=native -shared em/seven.c -o seven.dll
    if ($LASTEXITCODE) {throw "compiler"}
    Pop-Location
    $jobs=if ($case -eq "plain") {"plain"} else {"fine","coarse"}
    foreach ($j in $jobs) {
        $h=if ($j -eq "fine") {"0.2"} else {"0.25"}
        Push-Location $env:Y3_WORK
        python em/y3_ports.py ./seven.dll $h
        if ($LASTEXITCODE) {throw "FDTD"}
        Pop-Location
        python spice/y4g_recheck.py $j
        if ($LASTEXITCODE) {throw "SPICE"}
    }
}
$env:Y3_WORK=$base
python spice/y4g_wave.py
python spice/y4g_probe.py
python spice/y4_monitor.py
~~~

各ケースの compact/sma-case.zip がCAD一式。monitor.csv は上記最後のコマンドで timing/Y4/board に生成。probe-load.csv は既存Y4の7ポートを共用する測定負荷の比較で、今回の7ポート試験と区別する。local4.csv はY4Gの既存の局所容量を共用。grid.csv の idx は spice/y3.py 系列のケース番号。fine は5 pFの103条件と3 mの10 pF負荷、ほかは各4条件。論理出力の交差数が1以外の fine 条件は刻みと積分法を変え、VBE と受信端を再検査。Sパラメータの生データは .s7p、受動化した近似は .inc。旧Y4の .inc と混ぜない。

[判定基準](../../../board/PLAN.md)を引き継ぐ。実機の温度試験、電池の経年特性、コネクタ内部・IC内部の詳細、放熱と応力は対象外。基板の両面銅箔と穴、近似したSMA、電池、ねじ、上下ケースの樹脂を含む。FR-4比誘電率4.3、樹脂3.2、理想同軸。端子は離散化し、一部の導体を連結補正。格子間の一致を実機精度とみなさない。
