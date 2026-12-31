# Rev Y3の再現

作業前に[AI指示](../../../AGENTS.md)と[事前基準](PLAN.md)を読む。作業ディレクトリは pulser-417/rev-y。現行評価は **R13-15/**、直下は比較用10 Ω。Y2やY1のGerberと混在させない。別の作業コピーを使う。出力CSV、CADや回路図を再生成すると既存結果を上書きする。

## 保存した電磁界モデルから再計算

[共通手順](../../REPRODUCE.md)に従いPython 3.12、NumPy 2、SciPy、Pillow、ngspice 41、KiCad 10、OCPと既存の依存環境を準備。NGSPICE、KICAD_CLIを実行ファイルに、X_MODELSをリポジトリ外のモデルフォルダに設定する。TI SN74LVC1G132.cir、SN74LVC1G08.cir、[TPS7A02 SBVM950.zip](https://www.ti.com/lit/zip/SBVM950)、Murata LQW18ANシリーズの公式S2Pを利用条件に従いローカルに置く。共通手順に加え LQW18AN18NG00.s2p を用意する。探索を繰り返す場合は12、15、22、27 nH等も必要。ライブラリやコイルの近似係数を公開しない。

~~~powershell
$env:STABLE_WORKERS='6'
python spice/y3_fields.py 0.2 --saved
python spice/y3_fields.py 0.25 --saved
python spice/y3_fields.py relief --saved
python spice/y3_extra.py
python spice/y3_fab.py --saved
python spice/y3_case.py --saved
python spice/y3_load.py
python spice/y3_limits.py
python spice/y3_margin11.py
python spice/y3_15.py
python spice/y3_finish.py
python spice/y3_joint.py
python spice/y3_18.py
python design/y3_alt.py
python spice/y3_net.py
python spice/y3_net.py --15
python spice/y3_plot.py
python spice/y3_plot.py --15
python spice/y3_power.py
python spice/y3_power.py --verify
python spice/y3_train.py
python spice/y3_repeat15.py
python spice/y3_retry.py
python spice/y3_window.py
python spice/y3_rail.py 2.456
python spice/y3_rail.py 2.25
python spice/y3_powerfast.py
python spice/y3_verify.py
~~~

y3_net はX_MODELS内にcoil18.incを生成する。Y3.cirは公称単発確認用、直下は1 m、R13-15内は3 m。ローカル作業用にTIの2ファイルとcoil18.incと同じ場所に置き、.spiceinit に set ngbehavior=ps を設定してngspiceで実行。波形のv(diff)は電池負極基準でなく同軸外皮基準。自励発振と起動の確認には別途train・powerを使う。summary.csvは単発条件の集計。未完の行、FAILED、INCOMPLETE、NO_CLOCKは合格として扱わない。電源と連続試験は各CSVを独立して確認する。

## 基板とケースから再抽出

作業用にリポジトリ外の空の2フォルダを用意。古いNPZをコピーしない。1回目は支柱加工前、2回目は加工後。下記はPowerShell例。共通手順のCコンパイラを使う。FDTDは各格子で7励振を完走させてから抽出。計算途中のNPZは使わない。

~~~powershell
function Invoke-Y3Field([string]$dir,[string[]]$grids) {
    $env:Y3_WORK=$dir
    python design/y3.py
    python design/y3_fit.py
    New-Item -ItemType Directory -Force "$dir/em"
    Copy-Item em/*.py,em/*.c "$dir/em/"
    Push-Location $dir
    try {
        zig cc -O3 -ffast-math -march=native -shared em/seven.c -o seven.dll
        foreach($mesh in $grids) {
            python em/y3_ports.py ./seven.dll $mesh
            if ($LASTEXITCODE) { throw $mesh }
        }
    } finally { Pop-Location }
}
$env:Y3_EM_CASE='1'
Invoke-Y3Field "$HOME/PP417-before" @('0.2','0.25')
python spice/y3_fields.py 0.2
python spice/y3_fields.py 0.25
Remove-Item Env:Y3_EM_CASE
Invoke-Y3Field "$HOME/PP417-after" @('0.25','wide','thin')
python spice/y3_case.py
python spice/y3_fab.py
python design/y3_supply.py
python design/y3_assembly.py
$env:Y3_WORK="$HOME/PP417-15"
python design/y3_variant.py
~~~

在庫照合はネット接続が必要。確認日と在庫は変動する。R13-15は同じ0402ランドで抵抗値だけが異なるため、銅箔・樹脂の電磁界モデルを共用してngspiceで抵抗値を変更。wideは板厚1.44 mm、比誘電率4.6、描画線幅1.2倍。thinは1.76 mm、4.0、0.8倍。全ランド、めっき、誘電損失、粗度の公差を網羅したものではない。形状再生成後は上の保存モデルからの計算を行う。

## 探索と判定を区別する

y3.pyのPWL、opt、match、sweep、fastpz等は短縮探索用。pilot025.csvは調整中の旧定数。採用判定に含めない。10 Ωをy3_std.pyに保存し、y3_15.pyでR13のみ15 Ωに切替。y3_fields.pyのgrid CSVは先頭103件。追加負荷と電池試験を基本103件に合算しない。idxはy2_validate.matrixの先頭103件の位置。R9は旧行から継承せず2.2 Ω。再度定数を変更したら回路図、部品表、実装座標、単発、起動、連続、部品公差、線路、格子、機構、在庫を再照合する。
