# ここから開始 ｜ HV01 Rev I.27 を別の Windows PC で解析する

2027-01-02 JST　対象は PMT 用 +1,500 V、外部 0〜1 mA、5 V入力、100 kHz、定常時の全変動 5 mVpp 以下を目指す電源。105×65 mm、4層、片面実装。**解析専用。製造・通電は保留。**

**まず [設計・解析一式 ZIP](HV01-I27-review.zip) を含むこのフォルダーを取得し、手順2の「EM smoke OK」まで進める。** 元のPCや過去のチャットは不要。現在再現できるのは基板高圧側の三次元静電界、部分領域の三次元過渡電磁界、SPICE。**筐体・巻線・ケーブルまで含む全組立全波モデルは未完成**。手順4が次の開発作業。旧版のI.19やI.16を混ぜない。

## 1　新しいPCに用意するもの

|用途|インストール先と基準版|
|---|---|
|データ取得|[Git for Windows](https://git-scm.com/download/win)。下の手動ダウンロードなら不要|
|必須|[Python for Windows](https://www.python.org/downloads/windows/) の通常版3.13 x64、Pythonランチャー、pip、venv。元PCはWindows 11、Python 3.13.17。PowerShellから実行|
|部分電磁界解析|[固定版リスト](requirements-em.txt) のNumPy、SciPy、Shapely、PyAMG、Numba。手順2で仮想環境へ導入。現在のスクリプトはCPU用。GPUは使わない|
|基板変更・SPICE|[KiCad Windows版](https://www.kicad.org/download/windows/) 10.0.9、標準フットプリントと3Dモデル、付属Python・ngspice 47 DLL。保存済み形状からの電磁界再計算には不要|
|機構の再生成・作図のみ|CadQuery 2.8.0、VTK 9.6.2、sexpdata 1.0.2、Pillow 13.0.0、Matplotlib 3.11.2。STEPを閲覧するだけなら[FreeCAD](https://www.freecad.org/downloads.php)などでよい|
|組立全波への拡張候補|[openEMS・CSXCAD公式導入手順](https://docs.openems.de/en/stable/install/manual_install.html)。Windows配布物のPython wheelを版とアーキテクチャに合わせ別環境に導入。未採用・未検証。現行のpulse.pyは自作Yee法でopenEMSには依存しない|

PC選定の目安は64ビット、RAM 32 GB以上、SSD空き20 GB以上。これは作業上の推奨で、全組立を解ける保証はない。全波は計算領域と最小格子から必要メモリを見積もり、粗い試験のピーク使用量から再判断する。最初は1ジョブずつ。元PCの仮想環境や認証情報は移さない。

## 2　取得と軽量チェック（重い計算なし）

新しいPowerShellで、まだ使っていない作業先を選ぶ。GitHubにアクセス権が必要な場合は新PCの自分のアカウントでサインインする。

~~~powershell
Set-Location $HOME
git clone --filter=blob:none --sparse https://github.com/nobukoba/electronics.git hv01-transfer
Set-Location hv01-transfer
git sparse-checkout set low-noise-1ch-hv-supply-1500v/rev-i/i27-windows
git rev-parse HEAD
Set-Location low-noise-1ch-hv-supply-1500v/rev-i/i27-windows
~~~

Gitなしなら [ZIP](HV01-I27-review.zip)、[check.py](check.py)、[requirements-em.txt](requirements-em.txt)、[run.ps1](run.ps1) を各ファイルの Download raw file から同じフォルダーへ保存し、その場所でPowerShellを開く。ZIP名は変更しない。

~~~powershell
$work = Join-Path $HOME 'HV01-work-I27'
py -3.13 -V
py -3.13 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install --only-binary=:all: -r requirements-em.txt
& $python -m pip check
& $python -B check.py $work --extract --smoke
~~~

期待する表示は **ZIP SHA256 OK → 304 files OK → EM smoke OK**。ZIPは16,485,513バイト、SHA-256 は 5d5f0bc6ee2ee2cd1e355c839beb0ae0d548b4100c9c968a8507dd8d3b602341。ZIP内のmanifest.jsonで全304ファイルを照合する。349形状、保存済み容量、微小な行列の解、Numbaのコンパイルを確認する。既存の作業先への上書きは禁止している。再チェックは --extract を外す。新しいPowerShellではこのフォルダーへ戻り、$work と $python を再設定。

- py がなければPython 3.13 x64の実行ファイルをフルパスで指定する。通常のPythonとKiCad同梱Pythonを区別する。
- 固定版が提供されていないときは Python版、64ビット、配布元を確認。別環境で互換版を試す場合は pip freeze を記録して別条件として比較する。旧環境と同じ数値と決めつけない。
- PowerShellのスクリプト実行が制限されていれば組織の方針を守り、手順3のPython直接実行を使う。仮想環境の有効化や管理者権限は不要。

## 3　部分解析の再現（ここから負荷が上がる）

まずZIP内の i27/README.md、i27/REPRODUCE.md、i27/em/README.md、i27/sim/RESULTS.md を読む。作業元の i27 と隣の case、i24、i25、i26 は保持する。次のコマンドは一つずつ実行。最初は coarse だけでメモリと時間を確認する。

~~~powershell
.\run.ps1 -Work $work -Task check
.\run.ps1 -Work $work -Task coarse
~~~

[run.ps1](run.ps1) は計算ごとに $work\runs\日時-タスク\i27 を複製し、CPUスレッド数を抑えて実行。command.txt、run.log、正常終了時のDONE.txtを残す。中止はCtrl+C。**コピー時点で旧CSVも存在する。DONE.txtがない場合や更新されていないCSVは新結果として扱わない。** 完了表示だけで物理的な合格とはしない。

|タスク名|内容と前回の比較値|
|---|---|
|coarse|field.py 0.5 512 4.2、106万点。em/field-0.5-512-4.2.csv のAC行 5.708 fF、HV自己容量の絶対値3.050 pF|
|medium / fine|同じコマンドで刻み0.4 / 0.32 mm。AC行5.430 / 5.888 fF。方程式の相対残差1e−7未満を確認。格子収束は未確認|
|pulse|pulse.py の3条件。局所Ezのピーク比は約1.369e−4、1.371e−4、1.081e−4。格子変更で約21%差。反射壁内のパルス試験で、HV端の電圧や100 kHzの雑音を直接表さない|
|spice|KiCad導入後に sim/late.py 1000 1 50。初期電荷あり、120〜140 msの全変動1.193 mVpp。100 ns刻みでは1.189。無負荷100 nsは3.063。100 fF強制結合・容量半減の別試験は5.930で未達|

直接実行する場合の例。初回は存在しないコピー先を使う。

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$test = Join-Path $work ('manual-' + (Get-Date -Format yyyyMMdd-HHmmss))
Copy-Item -LiteralPath "$work\i27" -Destination $test -Recurse
$exe = (Resolve-Path $python).Path
Push-Location "$test\em"
try { & $exe -B field.py 0.5 512 4.2 } finally { Pop-Location }
~~~

**形状を変更した場合**は同じ作業コピーで i27/em に移動し、KiCad付属Pythonで extract.py を実行して polys.json を再抽出。旧CSVを退避し、通常の仮想環境で field.py 0.32 512 4.2 まで再計算する。**run.ps1の各タスクは独立コピー**なので、連携時は同じコピーの sim から late.py 1000 1 50 を直接実行する。late.py は相対パス ../em/field-0.32-512-4.2.csv を読む。ネット名、形状、計算範囲、出力日付、単位を確認する。

標準のKiCadパスは C:\Program Files\KiCad\10.0\bin 。extract.py は同所の python.exe を使用。sim/engine.py は同所の ngspice.dll を読み、別の場所なら環境変数 NGSPICE_DLL にDLLの絶対パスを指定する。

## 4　次の担当者へ ｜ 組立全体の全波解析

|優先度|対象と理由|結果・次の判定|
|---|---|---|
|必須・引き継ぎ|旧版混入とPC過負荷を防ぐ|I.27実データ、ZIP検査、既定の軽量動作確認を元PCで検証。新PCでは手順2から。重い再解析は引き継ぎ先で実施|
|必須・入力確定|i27/HV01-I27.kicad_pcb、同名の回路図、case-assembly.step、assembly.step、bom.csv、nets.xml、probe-map.csvを照合|内層・外層の実際の銅箔、ビア筒、基板積層と損失、T1 7T対420TとT2 1対100の巻線位置・コア材料、LEMO内部、ケーブル長・終端・帰路、隔壁とケースが必要。仮形状のまま実物の結果としない|
|必須・解析|モデル規模と収束を評価|最初に単純な既知形状でポート、境界、励振と単位を検証。実波形の立上りと対象帯域を決め、格子・時間・境界を独立に振る。現行pulse.pyの領域拡大だけでは不足。低周波は準静的解析も併用。計算量と誤差の判定基準を着手前に記録|
|必須・回路へ反映|結合の二重計上を防ぐ|抽出した寄生量の基準導体と接続、既存容量との差し替えを明記。0〜1 mAで整定後の全変動、同期平均、基本波、RMSを分けて再評価。専用帰路とHV端の間で5 mVpp以下を目指す|
|任意・後続|機構や配置も変更する場合|別版の作業コピーを作成し、ERC、DRC、機構、熱、調達、製造条件を再検証。I.27での実機試験・製造・通電は保留|

**既知の制約**　4.6 Vから5 V復帰時の上振れはモデル上1522.93 V。切替時の停止案はFW未実装。負荷切離しの公差端では605 ms時点で約1346 Vが残る。MONやLEDから放電完了を判断しない。LEMO EPL.00.250.NTNの連続DC定格は未確認。

### 新PCのCodexに渡す文

> このページと[共通指示](../../../AGENTS.md)、[設計規則](../../../DESIGN_RULES.md)、[HV01指示](../../AGENTS.md)、[概要](../../README.md)、[開発ガイド](../../DEVELOPMENT.md)を読み、I.27 ZIPを基準に別コピーで作業してください。まず環境・ハッシュ・軽量チェックを確認し、既存の部分解析を粗い格子から再現してください。次に組立全波解析の不足入力、計算規模、収束基準を一覧化し、実装できる部分を進めてください。元のPCでは計算しないでください。結果に基準コミット、環境、コマンド、最大メモリ、所要時間、未収束条件を記録してください。製造・通電は保留です。
