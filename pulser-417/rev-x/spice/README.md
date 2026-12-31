# Rev X のメーカー製モデルをローカルで使う

標準版とDual版の再現には **TIの2ファイル** を使う。東芝のモデルは別の出力段との比較専用。公式サイトで利用条件を確認し、利用できる場合だけダウンロードする。メーカー配布物はリポジトリの外で管理する。

## 1. 入手と展開

|用途|製品ページと配布元|ZIPから取り出すファイル|
|---|---|---|
|U1、U2|[TI SN74LVC1G132](https://www.ti.com/product/SN74LVC1G132) ・ [SCEM636](https://www.ti.com/lit/zip/scem636)|SN74LVC1G132.cir|
|U3|[TI SN74LVC1G08](https://www.ti.com/product/SN74LVC1G08) ・ [SCEM642](https://www.ti.com/lit/zip/scem642)|SN74LVC1G08.cir|
|任意の比較用|[東芝 SSM3K35AMFV](https://toshiba.semicon-storage.com/us/semiconductor/product/mosfets/detail.SSM3K35AMFV.html) ・ [PSpiceモデルの利用条件と入手先](https://toshiba.semicon-storage.com/info/docget.jsp?did=56044&displang=en&prodName=SSM3K35AMFV)|SSM3K35AMFV.lib|

リンクが変わった場合は製品ページで PSpice Model を探す。TIは型番と配布番号を照合する。東芝の配布画面では利用条件を確認して進む。OLBは回路図用で、今回のngspice解析には使わない。旧版の1G38用モデルはRev Xでは使わない。

## 2. Windows PowerShell で準備

[ngspice](https://ngspice.sourceforge.io/download.html) のコンソール版とPythonを用意し、electronics の pulser-417/rev-x を作業ディレクトリにする。検証環境は ngspice 41、Python 3.12、NumPy 2.3.5、Pillow 13.0.0。PillowとArialはグラフの再描画時のみ必要。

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
|Standard|−806.47 mV|3.4268 ns|
|Dual|−820.29 mV|3.4573 ns|

## 4. 東芝MOSFETとの比較だけ追加する場合

```powershell
python -u spice/check_models.py --mos
```

TIの2回の照合に続き、[X.cir](X.cir)の一時コピーでQ1を外し、東芝の NMOS_SSM3K35AMFV をX素子として呼び出す。端子1、2、3をドレイン、ゲート、ソースの順に sink、base、src へ接続し、R11を330 Ωにする。現在の村田コイルと基板寄生を使った比較なので、今回の計算は−270.89 mV、半値幅13.5445 ns。初期検討時の値とは異なる。端子の論理的な割当であり、この基板にMOSFETをそのまま載せる指示ではない。

## 5. 波形と公差解析を再生成

[Rev Xの再計算コマンド](../README.md#再計算)を順に実行する。こちらは結果CSVとPNGを更新する。opt.py はR11を変更し、corners.py と dual.py は各46条件、audit.py は時間刻みと長時間応答、alternates.py はコイル代替候補を検査する。plot.py はRev Vの参考CSVも参照するため、リポジトリの階層を維持する。

[simulate.py](simulate.py)は計算ごとに一時フォルダへTIの2ファイルをコピーし、.spiceinit に `set ngbehavior=ps` を設定してngspiceをバッチ実行する。通常はX.cirを直接起動する必要はない。Missing は展開先の二重フォルダと拡張子、unknown subckt は型番、端子順、PSpice互換設定を確認する。

**モデルの適用範囲**　標準の2SC3356は推定NPNモデル、LDOは簡易モデル、コイルは[村田仕様からの近似](../assembly/sourcing.md)、基板は静電界からの容量抽出と線路モデル。発振入力を強制駆動して1パルスを調べる。これらの結果だけでは実機の個体差、起動、電池寿命を保証できない。
