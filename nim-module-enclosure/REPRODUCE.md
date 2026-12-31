# AI開発者向け再現手順

過去のチャットは不要。最初に [AGENTS.md](AGENTS.md) と [設計判断・判定基準](DESIGN_POLICY.md)、[現行R1-H](rev-r1h/README.md)、[R1-Bの断面と公差](rev-r1/README.md) を読む。GitHubの main を起点にし、再現対象のコミットを記録する。

## 初回実行

Windows x64、CPython 3.13.17、Git、PyPIへの接続を使用。空の作業場所からPowerShellで以下を実行する。

~~~powershell
git clone --filter=blob:none --sparse https://github.com/nobukoba/electronics.git
Set-Location electronics
git sparse-checkout set nim-module-enclosure
Set-Location nim-module-enclosure
git rev-parse HEAD
py -3.13 bootstrap.py
git status --short
~~~

既に取得済みなら対象ディレクトリで最後の3行だけ実行する。特定の版を再現する場合は新規クローン内で対象コミットをチェックアウトする。この手順の追加前の版ではスクリプトも別途必要。

[bootstrap.py](bootstrap.py) は毎回新しい一時フォルダーに仮想環境を作成し、[バージョン固定の依存一覧](requirements-cad.txt) をインストールする。pip check 後に [reproduce.py](reproduce.py) が入力だけをコピーして再生成する。最初に表示された Python のパスと result フォルダーは再利用できる。不要になったら今回作成した nim-dev- で始まる一時フォルダーを削除できる。リポジトリに環境やDLLを追加しない。

同じ環境で再検証するときは表示された実行ファイルで reproduce.py を実行する。出力先は毎回新規。Pythonの最適化オプションはCAD内の検査を無効にするため使用しない。

~~~powershell
& "<表示されたPythonのパス>" reproduce.py
~~~

## 成功条件

終了コード0、次の22行、作業ツリーに新しい差分なし。いずれかが欠けたら未完了として原因を記録する。出力順は環境により変わる。

~~~text
PASS R1-H: validation, 6 STEP, 3 STL, RFQ ZIP
PASS R1-G: validation, 6 STEP, 3 STL, RFQ ZIP
PASS R1-F: validation, 6 STEP, 3 STL, RFQ ZIP
PASS R1-E: validation, 7 STEP, 3 STL, RFQ ZIP
PASS R1-D: validation, 7 STEP, 3 STL, RFQ ZIP
PASS R1-C: validation, 6 STEP, 3 STL, RFQ ZIP
PASS R1-B: validation, 5 STEP, 3 STL, RFQ ZIP
PASS R0: validation, 5 STEP, 2 STL
PASS drawings: 6 A3 sheets, 6 SVG
PASS drawing comparison: 6 SVG and A3 PDF
PASS drawings: 6 A3 sheets, 6 SVG
PASS drawing comparison: 6 SVG and A3 PDF
PASS drawings: 6 A3 sheets, 6 SVG
PASS drawing comparison: 6 SVG and A3 PDF
PASS drawings: 6 A3 sheets, 6 SVG
PASS drawing comparison: 6 SVG and A3 PDF
PASS drawings: 6 A3 sheets, 6 SVG
PASS drawing comparison: 6 SVG and A3 PDF
PASS drawings: 6 A3 sheets, 6 SVG
PASS drawing comparison: 6 SVG and A3 PDF
PASS drawings: 5 A3 sheets, 5 SVG
PASS drawing comparison: 5 SVG and A3 PDF
~~~

- R1-Hは rev-r1h/build.py、BOM.csv、RFQ.txt から生成。02〜04をR1-Gと比較し、fasteners の六角ナット8個、直接タップ6点、工具8位置、金具込み26ソリッドを照合。
- R1-Gは rev-r1g/build.py、BOM.csv、RFQ.txt から生成。02～04をR1-Fと比較し、verified_reliefs が8であることと dfm_mm の寸法を確認する。これは製造承認ではない。
- R1-Fは rev-r1f/build.py、BOM.csv、RFQ.txt から生成。板金4点、金具込み32点。前後の平板をR1-Eと比較。front_joint、rear_joint の接触面積と local_relief_mm の切り欠きも確認する。
- R1-Eは rev-r1e/build.py、BOM.csv、RFQ.txt から生成。平板03をR1-Dと比較。板金6点、金具込み38点。05_angle.step は板金見積に含む。R1-Dは rev-r1d/build.py、BOM.csv、RFQ.txt から生成。34ソリッドの R1D_fit.step と05ブロックは板金見積ZIPから除外。front_joint の公称隙間0と接触面積も照合する。R1-Cは rev-r1c/build.py、BOM.csv、RFQ.txt から生成。R1C_fit.step は仮金具込み32ソリッド。前面の深い部品の干渉例は意図した比較試験。基準525.6 gは板金のみ。R1-Bは build.py と手動入力の BOM.csv、RFQ.txt、sections.svg から生成。R0は generate_nim.py の後に export_stl.py を実行。R0の旧見積ZIP、HTML、画像の再作成は対象外。
- 各版の validation.json を数値を含めて比較。R1-Bの基準は4ソリッド、XYZ順34.2 × 245.7 × 221.3 mm、546.0 g。板金全6組、仮基板、背面窓、カバー着脱6位置の干渉値はゼロ。R0は549.0 g。R0の既知の窓裏の重なりは保存版の再現で解消しない。
- STEPは再読込し、形状の妥当性、各ソリッドの体積（小数3桁）、各ソリッドと各面の面積・重心・外接範囲（小数4桁）を照合する。STLはバイナリ長、三角形数、外接範囲（小数3桁）を検査する。R1のZIPは保存版と再生成版それぞれで内部のファイル（GとFは8点、Eは9点、DとCは8点、Bは9点）と対応する外部ファイルを改行差を除き照合。日時を含むSTEPやZIPのバイト一致、完全な形状同一性、製造適合性は保証しない。
- WindowsでMSVCP140.dllが見つからない場合は、検証用に固定版NumPy付属のDLLを出力先にコピーしてそのプロセスでロードする。環境構築に失敗したらPythonの版、64ビット、配布ホイール、ネットワークを確認。差異が出たら保存版を上書きせず、入力・依存版・生成結果を比較する。

## 寸法図の再現

更新後の requirements-cad.txt を入れた環境で `python rev-r1h/draw.py --out <新規フォルダー>` を実行すると図面だけを再生成できる。出力先省略時は保存版を更新する。通常は reproduce.py が別フォルダーに生成し、PDFのページ数・サイズ・図番、SVGのXML構文を検査した上で保存版と比較する。PDFはバイト比較、SVGは改行差を除く文字列比較。

図形と寸法値は [draw.py](rev-r1h/draw.py) に明示している。STEPからの自動寸法抽出は行わない。保存版の build.py と6つのSTEP（EとDは7つ、Cは6つ、Bは5つ）をGitのファイルIDで照合し、変更時は停止する。改版時には座標、向き、穴列、曲げ、板厚、表題欄を新CADに照合してから対象ファイルのIDを更新する。全ページをレンダリングして文字や寸法線の重なりも確認する。

## 設計を続けるとき

1. 上の検証を通し、基準のコミットと結果を記録する。次の課題は曲げ工具と直接タップの可否、ねじの耐久性、上下ねじ穴の位置公差、実コネクタとフード、前面操作部の逃げ、背面下部とカバー中央の変形。R1-Hは加工相談用。
2. R1-Hから派生する場合は新しい版のフォルダーへ build.py と手動入力2点（BOM.csv、RFQ.txt）をコピーする。生成コードは自分のあるフォルダーに直接書き出す。新しい版名と出力名、組立名、ZIP収録一覧も更新する。
3. 座標はmm、前面Y=0、背面方向+Y、上+Z、カバー側+X。外形は W/H/D と FPW/FPH、板厚と内Rは T/R、背面窓中心は CY。受け面は seat、受け端は edge、カバー端は lid、ねじ位置は locks。数値直書きの穴列、タブ、仮PCB箱、着脱経路も連動を確認する。
4. 新版の生成結果を旧版と比較し、意図した差と理由を記録する。手動入力2点（BOM.csv、RFQ.txt）、READMEと設計判断を同期する。新しい基準を確認してから reproduce.py に新版の検査を追加し、旧版も再実行する。保存版に合わせる目的で検査を緩めない。
5. [運用指示](AGENTS.md) に従いGitHubに反映し、別の作業場所で再現する。実機確認や見積の結果はCAD検証と分けて報告する。
