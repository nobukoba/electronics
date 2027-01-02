# 417 パルサーを別のPCで再開する

**2027-01-02 引き継ぎ。最新の評価対象は R269-K。製造保留・発注なし。** [設計と結果の固定版 f3f42e3](https://github.com/nobukoba/electronics/tree/f3f42e3078615176ddfa7a06dfd8c8dfac9bf84c/pulser-417/r269-k) を基準にする。旧SMA・LEMO版、Rev J、途中の両段30 pF案を発注データと混ぜない。

## 次のCodexに渡す指示

> このページと下の設計指示を読み、R269-Kの検証を引き継いでください。最初に制約、改善項目、検証方法、未確認点を一覧化してください。新PCで基準波形を再現してから、Q1の個体差と低温・低電圧、長いケーブルでの波高と反射を優先して調べてください。再トリガー抑制を維持し、論文PM4の回復時間にも近づけてください。試験結果を基準版と並べ、次の版は別ディレクトリに保存してください。発注・決済はしないでください。

読む順は [共通AGENTS.md](../../AGENTS.md) → [共通設計ルール](../../DESIGN_RULES.md) → [JLCDFM](../../JLCDFM.md) → [機器別AGENTS.md](../AGENTS.md) → [417のDFM履歴](../design/jlcdfm/) → [Kの数値と手順](README.md)。このページは再開用。Kの結果を再実行の出力で上書きしない。

![Rev Kと文献波形、負荷条件による反射](Rev-K.png)

## 新PCでの準備

Windows x64、Git、Python 3.11以上、ngspice 41（PATH上）、基板編集にはKiCad 10.0.9を推奨。下記は新しいPowerShellで親ディレクトリから実行する。既にクローン済みなら最初の2行を省き、electronics直下に移動する。非公開の場合はGitHubのアクセス権が必要。

~~~powershell
git clone https://github.com/nobukoba/electronics.git
Set-Location electronics
$repo = (Get-Location).Path
$work = Join-Path $HOME 'PP417-K-work'
$env:X_MODELS = Join-Path $HOME 'PP417-models'
$env:NGSPICE = (Get-Command ngspice).Source
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
py -3 -m venv "$HOME/pp417-venv"
$py = "$HOME/pp417-venv/Scripts/python.exe"
& $py -m pip install numpy matplotlib pillow
& $py pulser-417/r269-k/prepare.py $work --ti --workers 2
~~~

[prepare.py](prepare.py) は[4個のZIPのSHA-256](handoff.sha256)を照合し、リポジトリ外の新規フォルダだけに展開する。既存フォルダは上書きしない。負荷を抑える場合は --workers 1。モデル不要の閲覧は --ti を外す。スクリプト自体は解析を起動しない。別のシェルで再開するときは上記変数を再設定する。

TIモデルは再配布しない。--ti は[既存の取得処理](../rev-y/spice/run_models.py)で [SN74LVC1G08](https://www.ti.com/lit/zip/scem642) と [SN74LVC1G132](https://www.ti.com/lit/zip/scem636) のみを公式配布元から取得・ハッシュ照合する。配布元の条件に従う。取得に失敗したら正規の同名 .cir 2点を X_MODELS 直下に置き --offline で照合。ハッシュ変更時は内容と端子順を確認する。東芝の比較モデルは今回不要。元PCではオフライン展開と168ケースの番号一致を検証。新PCでのネット取得や解析は未検証。

## まず1件だけ再現する

~~~powershell
Set-Location "$work/spice"
& $py replay.py 1
Import-Csv replayed.csv | Format-Table case,peak,width,rmse,hits
~~~

目安は−798.02 mV、半値幅3.527 ns、RMSE 34.76 mV、hits=1。標準は25℃、無損失1 m、50 Ω＋5 pF。上図の参照は[論文 Fig.9 PM4](https://doi.org/10.1371/journal.pone.0186728.g009)で、Phillips実機との一致は未確認。出力の絶対値と規格化後の形状を区別する。相違時はモデル、版、刻み、収束ログ、基線を確認する。

余力のある新PCでのみ以下を順に実行する。replay.py は毎回replayed.csvを作り直す。単一ケースを後で追加するときは別コピーで行う。

~~~powershell
& $py replay.py
$r = Import-Csv replayed.csv
if ($r.Count -ne 168 -or ($r | Where-Object { -not $_.peak })) { throw 'Incomplete sweep' }
$r | Where-Object { [double]$_.hits -ne 1 }
& $py report.py
& $py plot.py
& $py train.py
~~~

比較先は[168条件CSV](verification.csv)、[発振器込み試験](train.csv)。同一PCでも数値収束に注意。追加試験は環境変数STEPを1または2に設定して refine.py 27 を実行。#57は固定2 psで未完走、1 psで完走。失敗を成功数に含めない。

## 優先課題と変更しない条件

1. −10 mV負方向交差は168条件で各1回。最悪#27（3 m、48→52 Ω、15 pF）は−9.35 mVで余裕0.65 mV。ヒステリシスなしで比較し、#80、#308〜312、#318、#511〜514も再確認。受端禁止時間の効果は別集計。
2. 波高±2%は全条件の34/168。#3、#4のRG178モデルでは1 mで−760 mV、3 mで−691 mV。#37は低電圧・低温・遅いQ1で−415 mV。Q1は推定モデル。素子差、ケーブル損失、受端反射を切り分ける。公差60件は損失線路込みで、歩留まりの推定には使えない。
3. 半値幅は0〜70℃で3.362〜3.823 ns。回復4.68 nsに対し文献6.23 ns。25 ns以降の±2 mV未達は86件。実測は短い50 Ω系から始め、長い線路も比較。実測誤差の上限は未確定。
4. 31.15 × 25.50 mm、CR2032、2.5 V、外皮GND、VEE −2.5 V、L1のみ18 nH、L2は33 Ω抵抗。C1/C7はNP0/C0G。R16/C17は33 Ω・30 pF、R17/C18は33 Ω・22 pF、R6 390 Ω、C7 10 pF。抵抗全点Basicを優先。ケースはスリットなし、M2×10皿ねじ4本とナット。TP1〜12を維持。

## ファイルと製造状況

- [KiCad.zip](KiCad.zip) の candidate/pulser-417.kicad_pro を開く。回路図はA4横。JLC/R269-Gerber.zip、candidate/Rev-K-BOM.csv、Rev-K-CPL.csvは同一版。裏面38点（Basic 27点、Extended 11点）。MMCXと電池ホルダーは手付け。SW1の中心補正とIC等のCPL回転補正を維持。boardcheck.pyの旧版外形比較には別途I2基板が必要。
- [ケース上下STEP](case-step.zip)は展開先case内。上下STLは作業ルート直下。MMCXとの公称隙間は上下各0.10 mmで削り合わせを想定。全体組立STEPとメーカーJ1.stepは未同梱。3D再構築にはJ1の正規モデル等が必要。clearance.csv、access.csv、probes.csvに干渉106組とφ0.5 mmプローブ12点の結果あり。
- KiCad ERC/DRCと未配線は0。JLCDFMはPCB 35項目で警告・危険0、SMT 18項目で危険0、了承済みSW1の1.4 mm突出のみ警告。ビア16本は穴0.30、外径0.72 mm。再発防止用ルールはdfmK。部品・形状を変更したらオンライン検査も再実行する。価格・在庫・納期は再確認する。希望は日本向け5台。古いカートや見積もりを流用しない。
- [spice.zip](spice.zip)のdecksが回路計算の正本。previous.csvはRev J比較用。変更時は全ケースの公差比を維持し、回路図・基板・BOMと照合する。
- [em.zip](em.zip)は全基板の受動2ポートFDTD、STL、Sパラメータ、生波形、近似回路、容量行列。能動部品・全ケーブルを含む一体全波解析ではない。通常の基準再現にFDTD再実行は不要。銅箔や周辺形状変更時は[再計算のディレクトリ構成](README.md#再現)を参照。prepare.pyはngspice向けの配置で、EM再計算用のWindows DLL構築・作業階層作成・新デッキへの再反映までは行わない。古いpassive.incやlocal4.csvを重ねて追加しない。

このPCからの引き継ぎはここまで。次のPCで基準を確認するまでは新しい製造版に切り替えない。
