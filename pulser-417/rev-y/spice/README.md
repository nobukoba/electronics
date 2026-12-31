# Rev Y のメーカー製モデルをローカルで使う

標準版とDual版の再現には **TIの2ファイル** を使う。東芝のモデルは別の出力段との比較専用。公式サイトで利用条件を確認し、利用できる場合だけダウンロードする。メーカー配布物はリポジトリの外で管理する。

## まず自動実行する場合

[ngspice](https://ngspice.sourceforge.io/download.html) のコンソール版と Python 3.12 または 3.13 を用意する。Windows PowerShellで `electronics/pulser-417/rev-y` に移動し、[TIの利用条件](https://www.ti.com/legal/terms-conditions/terms-of-use.html)を確認のうえ実行する。

Windowsで Python ランチャー（py）が使える場合は[起動スクリプト](../run-models.cmd)だけでよい。初回は %LOCALAPPDATA%\PP417\venv に専用の仮想環境を作成し、NumPyとPillowをpipで導入する。オプションはPython版と共通。

```powershell
.\run-models.cmd
```

既存のPython環境を使う場合は次の手順で実行する。

```powershell
python -m pip install numpy pillow
python -u spice/run_models.py
```

[run_models.py](run_models.py) はTI公式の固定ZIPリンクから不足する2ファイルだけを取得し、参照版とのSHA-256一致を確認してから保存する。ZIP全体や別のファイルは展開しない。ngspiceでStandardとDualを計算し、画面に波高、半値幅、逆振れを表示する。終了コード0で既存結果との照合に成功。数値は下の「3. 照合だけ実行」を参照。初回のTI取得にブラウザ操作は不要。ngspice本体はダウンロードしない。

|追加オプション|動作|
|---|---|
|`--full`|両版の公差解析、代替コイル、長時間応答、PNG描画まで実行。PillowとArial、同じリポジトリのrev-v/spice/shared.csvが必要。保存先はモデルフォルダ直下に毎回作る results-… ディレクトリ。処理別のログ、corners.csv、dual.csv、alternates.csv、波形CSV、rev-y.pngを出力。|
|`--cable`|[同軸・終端・入力容量の72回の解析、遅延診断6回と比較図](cable.md)を別フォルダに出力。PillowとArialが必要。|
|`--mos`|東芝SSM3K35AMFVでも1条件を比較。初回に公式の利用条件を表示する。内容を読んで同意する場合だけ `AGREE` と入力する。それ以外は東芝のモデルを要求せず終了。|
|`--offline`|ネット接続なしで照合済みファイルのみ使用。不足時は停止。|
|`--cache "D:\PP417-models"`|任意の保存先。指定がなければ環境変数X_MODELS、未設定ならホーム直下のPP417-models。Git管理外を使う。|

```powershell
# 初回に公差解析と比較用MOSFETも実行
python -u spice/run_models.py --full --mos
# 次回はネットワークを使わず全解析
python -u spice/run_models.py --offline --full --mos
```

- ngspiceは環境変数NGSPICE、PATH上のngspiceまたはngspice_con、Windowsの既定候補の順で探す。見つからない場合は「2」のNGSPICE設定を行う。
- 保存済みモデルは毎回ハッシュで照合し、検証済みなら配布サイトへ再接続しない。内容が異なるファイルは上書きしない。新しいメーカー版や配布ページの変更により停止した場合は、下記の手動手順で出所と変更点を確認する。自動実行では同梱の解析結果を上書きしない。
- 取得・破損・同意拒否・キャッシュ動作のテストは `python spice/test_run_models.py`。通信やモデル本体は不要。

## 手動で用意する場合

## 1. 入手と展開

|用途|製品ページと配布元|ZIPから取り出すファイル|
|---|---|---|
|U1、U2|[TI SN74LVC1G132](https://www.ti.com/product/SN74LVC1G132) ・ [SCEM636](https://www.ti.com/lit/zip/scem636)|SN74LVC1G132.cir|
|U3|[TI SN74LVC1G08](https://www.ti.com/product/SN74LVC1G08) ・ [SCEM642](https://www.ti.com/lit/zip/scem642)|SN74LVC1G08.cir|
|任意の比較用|[東芝 SSM3K35AMFV](https://toshiba.semicon-storage.com/us/semiconductor/product/mosfets/detail.SSM3K35AMFV.html) ・ [PSpiceモデルの利用条件と入手先](https://toshiba.semicon-storage.com/info/docget.jsp?did=56044&displang=en&prodName=SSM3K35AMFV)|SSM3K35AMFV.lib|

リンクが変わった場合は製品ページで PSpice Model を探す。TIは型番と配布番号を照合する。東芝の配布画面では利用条件を確認して進む。OLBは回路図用で、今回のngspice解析には使わない。旧版の1G38用モデルはRev Yでは使わない。

## 2. Windows PowerShell で準備

[ngspice](https://ngspice.sourceforge.io/download.html) のコンソール版とPythonを用意し、electronics の pulser-417/rev-y を作業ディレクトリにする。検証環境は ngspice 41、Python 3.12、NumPy 2.3.5、Pillow 13.0.0。PillowとArialはグラフの再描画時のみ必要。

```powershell
$env:X_MODELS = Join-Path $HOME 'PP417-models'
New-Item -ItemType Directory -Force $env:X_MODELS | Out-Null
$env:NGSPICE = 'C:\Program Files\ngspice-41\bin\ngspice_con.exe'
Test-Path -LiteralPath $env:NGSPICE -PathType Leaf
python -m pip install numpy pillow
```

Test-Path が False なら実際の実行ファイルの場所に変更する。環境変数はこのPowerShell内で有効。次回は2つの環境変数を再設定する。ZIPを展開し、次のように直接配置する。モデルの内容や拡張子は変更しない。

```text
PP417-models/
  SN74LVC1G132.cir
  SN74LVC1G08.cir
  SSM3K35AMFV.lib    (任意)
```

## 3. 照合だけ実行

```powershell
python -u spice/check_models.py
```

[確認スクリプト](check_models.py)は外部のモデルを読み、SHA-256とサブ回路の端子順を照合する。ファイルの違いは警告、端子の不一致は停止。ハッシュは取得済みの参照版との比較用。改行やメーカーの改訂でも変わるため差が出たら公式ファイルを確認する。

次に2 ps刻み指定の過渡解析を実行し、同梱CSVの fine 行と照合する。波高差1 mV、半値幅差0.02 nsは再現性チェックの許容幅で、製品の合否基準には使わない。確認スクリプトは設計ファイルや結果CSVを上書きしない。

|50 Ω終端|波高|半値幅|
|---|---:|---:|
|Standard|−795.45 mV|3.4651 ns|
|Dual|−807.06 mV|3.4970 ns|

## 4. 東芝MOSFETとの比較だけ追加する場合

```powershell
python -u spice/check_models.py --mos
```

TIの2回の照合に続き、[Y.cir](Y.cir)の一時コピーでQ1を外し、東芝の NMOS_SSM3K35AMFV をX素子として呼び出す。端子1、2、3をドレイン、ゲート、ソースの順に sink、base、src へ接続し、R11を330 Ωにする。この試験でもR12は残る。Rev YではMOS版は未検証。端子の論理的な割当であり、この基板にMOSFETをそのまま載せる指示ではない。

## 5. 波形と公差解析を再生成

[Rev Yの再計算コマンド](../README.md#再計算)を順に実行する。こちらは結果CSVとPNGを更新する。opt.py はR11を変更し、corners.py と dual.py は各49条件、audit.py は時間刻みと長時間応答、alternates.py はコイル代替候補を検査する。plot.py はRev Vの参考CSVも参照するため、リポジトリの階層を維持する。

[simulate.py](simulate.py)は計算ごとに一時フォルダへTIの2ファイルをコピーし、.spiceinit に `set ngbehavior=ps` を設定してngspiceをバッチ実行する。通常はY.cirを直接起動する必要はない。Missing は展開先の二重フォルダと拡張子、unknown subckt は型番、端子順、PSpice互換設定を確認する。

**モデルの適用範囲**　標準の2SC3356は推定NPNモデル、LDOは簡易モデル、コイルは[村田仕様からの近似](../../rev-x/assembly/sourcing.md)、基板は静電界からの容量抽出と線路モデル。発振入力を強制駆動して1パルスを調べる。これらの結果だけでは実機の個体差、起動、電池寿命を保証できない。

## 電磁界から抽出したSMAの2ポートを使う場合

[抽出条件と比較](sma.md)を参照。Rev Yのディレクトリで `run-models.cmd --offline --em 0.16` を実行する。TIのキャッシュがなければ利用条件を確認して --offline を外す。0.2 を指定すると粗い格子で再計算する。最初のcheck_modelsは従来モデルの再現確認。その後、指定のTouchstoneから正値LC回路を作り、ngspiceのAC解析、従来版との過渡比較、遅延・ケーブル長などの感度試験、図の作成まで行う。結果はモデルキャッシュ内の新規resultsフォルダに保存。配布済みSパラメータを使うため3D電磁界の再実行は不要。
