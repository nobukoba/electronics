# PP417 Y1G と Y1F を再現する

[Rev Y4G 測定点12個の最新版](timing/Y4/gnd/)　J1外皮＝GND 0 V、電池負極＝VEE −2.5 V（安定時）。TP11 VIN、TP12 BASE追加。製造保留。

[変更前のRev Y4基板・評価](timing/Y4/board/)　12 pF・270 Ω・U5。製造保留。裾、波高のばらつき、低電圧移行、内部波形、電磁界の収束とSMA実装の制約を確認すること。旧版の製造データを混用しない。

[旧版Rev Y3評価](timing/Y3/)　製造保留。3 m・5 pF公称で負側を改善。裾、起動、低電圧、負荷条件とSMA実装に制約あり。旧版の発注データを流用しない。

[Y2の評価](timing/Y2/) は本ページ末尾。Y1Fの製造公差試験は[末尾のY1F手順](#y1fと製造公差の再現)を使う。以下のY1Gは変更前の基準。

次のAIは [作業ルール](../AGENTS.md) と [設計判断・試験結果](timing/short5/stability/) を読み、まず以下を実行する。対象は共通基板に横付けSMAを1個実装する版。比較元はY1S。解析結果と製造候補の基準は [81c2055](https://github.com/nobukoba/electronics/commit/81c2055c08ff50fb772a80a547a521a0586a66f4)。再現用スクリプトを含む現在のコミットを使い、実行したSHAを残す。

```powershell
# electronics のルートから
git rev-parse HEAD
git status --short
Set-Location pulser-417/rev-y
python reproduce_y1g.py check
```

[再現スクリプト](reproduce_y1g.py) は最初に保存値を検査する。失敗時は終了コードが非ゼロになる。check 以外は Git 管理対象の作業ツリーを一時フォルダにコピーして実行する。未コミットの編集も反映されるため、基準の再現にはクリーンなコピーを使う。出力は表示された Work directory 内の `timing/short5/stability/` に残る。元の成果物は上書きしない。

|モード|対象と合格条件|
|---|---|
|check|Python標準ライブラリのみ。ZIPのSHA-256とCRC、32点のBOMとCPL、Y1Sとの差分、保存済みCSVの公称値・再通過・雑音件数を検査|
|cad|KiCadで回路図・基板・製造候補を再生成。ERC、DRC、配線、Gerber各層と穴、CPLを確認し、BOM・CPL・回路データを保存版と比較。日時を含むZIPは各生成時のハッシュで確認|
|smoke|8単体試験、保存CSVからの再集計、保存済み7ポートの時間応答から2格子×3窓でSパラメータと受動近似を再計算。ngspiceで公称波形と両格子の不整合例mc03を再計算し比較図を生成|
|thermal|[温度と発振の検証](timing/short5/stability/THERMAL.md)。smokeと同じ環境で `python reproduce_y1g.py thermal` を実行。単発出力21条件と独立したクロック9条件を再計算|
|full|cadとthermalの後に公差、負荷、候補探索、雑音、格子・時間窓の試験と集計を再実行。長時間を要する。FDTDの入力波形は保存したNPZを利用|

## Windows での準備

検証環境は Python 3.12.14、KiCad CLI 10.0.9、ngspice 41。下のパスは実際の場所に合わせる。描画には Windows の Arial と Arial Bold を使う。cad にはメーカーのモデルは不要。

```powershell
python -m venv "$env:TEMP/pp417-venv"
$py = "$env:TEMP/pp417-venv/Scripts/python.exe"
& $py -m pip install numpy==2.3.5 Pillow==13.0.0
$env:KICAD_CLI = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
$env:NGSPICE = 'C:\Program Files\ngspice-41\bin\ngspice_con.exe'
$env:X_MODELS = "$HOME/PP417-models"
New-Item -ItemType Directory -Force $env:X_MODELS | Out-Null
& $py reproduce_y1g.py cad
```

[村田の公式データ](https://www.murata.com/en-us/tool/data/sparameterdata/sparameter-inductor) の利用条件に従い、LQW18AN_00（使用版 V45）から `LQW18AN68NG00.s2p` と `LQW18AN82NG00.s2p` を X_MODELS 直下に置く。82 nH は比較モデルの初期化用。TI の SN74LVC1G08.cir と SN74LVC1G132.cir も同じ場所に置く。初回だけ下記の --fetch-ti で [公式ZIPと照合値](spice/run_models.py) を使って不足したTIモデルを取得できる。全4ファイルをSHA-256で照合する。変更を検出したら取得元と版を確認し、照合を無効にしない。モデル、コイルの近似係数、一時フォルダは公開しない。

```powershell
& $py reproduce_y1g.py smoke --fetch-ti
# キャッシュ準備後はオフラインで実行できる
& $py reproduce_y1g.py smoke
# 全条件を再評価するときだけ実行
& $py reproduce_y1g.py full
```

## 何を変え、何を確認するか

1. 31.15 × 25.5 mm、CR2032、2.5 V LDO、手動スイッチ、SLAケース、M2皿ねじとナット4組を維持。L1は68 nHの1コイル、L2位置は22 Ω抵抗。Y1SからC9を3.9 pFから2.2 pF（C1651）に変更した。銅箔とケースは共通。LEMOは別実装で、ここでの合格判定はSMA用。
2. [製造版生成](design/timing_variant.py) の --guard5 がRev Y基板、Y1K回路、timing/multi/seven.cirを利用する。[Y1S条件](spice/short_final.py) と [候補探索](spice/stable_alt.py) が解析側の入力。変更時は両方に反映し、別の版名と出力先を使う。Y1G.cir の coil68.inc は [実行時](spice/stable_verify.py) にメモリ上で差し込む。grid*.cir は途中の回路で部品値の上書きが必要。
3. 3 V、25 ℃、1 mの無損失線路、受信端50 Ω並列5 pF、−10 mV、ヒステリシスなし。0.20 mm・1020 psの基準は−799.224 mV、半値幅3.463 ns、正側+13.827 mV。再現判定幅はそれぞれ0.05 mV、0.001 ns、0.05 mVで、製品の許容差とは別に扱う。
4. 同じ公差36例を使い、線路と終端が52/48 Ω、48/52 Ωの追加72例を比較。1020 ps窓で格子を0.20から0.16 mmにするとY1Sの再通過は2件から4件。Y1Gは760、890、1020 psの全窓・両格子で基本と追加とも0件。復帰後最悪−8.446 mVで余裕は約1.55 mV。格子間の初回通過時刻差は最大34.53 ps。同じ試料を繰り返しているので独立した648台と数えない。
5. [比較図](timing/short5/stability/comparison.png) のmc03は両格子で再通過回数がY1Sで1回、Y1Gで0回。smokeはピーク基準の保存波形と各点0.05 mV以内で比較する。通過判定には元の時間軸を使う。500 MHz帯域、2 mV RMSの雑音を加えるとY1Gでも2/4608件で複数回検出した。実機では−12 mVでも比較する。
6. 形状や材料を変えた場合は下のFDTDから更新する。有限窓の生Sには最大特異値が1を超える点があり、3 GHzまでの近似誤差も残る。2格子で判定が一致しても収束や実機性能は保証できない。実測時はSHIELDを基準にし、[試験手順](timing/tests/) に従う。

## FDTD からやり直す場合

別の作業コピーで [詳細手順](timing/short5/stability/#電磁界解析と再現) を使う。Zig 0.13.0 で em/seven.c をビルドし、ケースSTLとGerberから両格子を解き直す。各NPZは7励振の完了を確認する。途中ファイルは使わない。multi_fit.py で基準の回路も更新する。lemo は保存済みの em/lemoports0.2.csv を使う2ポート比較。形状変更時は旧ケースや旧Gerberの流用を避け、基準版との比較は別フォルダで行う。

引き継ぎ時にはコミット、変更点、実行コマンド、再利用したデータ、失敗した条件、波形とCSVの場所、未確認事項を記録する。製造候補はDRAFT。JLCの在庫、実装審査と実測は別途確認する。

## Y1Fと製造公差の再現

[PCB製造公差と低温試験](timing/short5/stability/fab/) が今回の入口。Y1Gの再現環境を使う。設計変更前に保存データを検査する。

```powershell
python reproduce_y1g.py fab-check
```

全回路試験を新しい一時フォルダで再実行するには、前述のモデルとKiCadを用意し、`& $py reproduce_y1g.py fab` を使う。Y1GとY1Fの再生成、線幅変更DRC、R7候補探索、異なる基板の比較、内部信号、雑音、作図と集計までを行う。CPU負荷を抑えるには `$env:STABLE_WORKERS = '3'` を設定する。fabは保存済みの電磁界データと局所解析CSVを使う。旧fullの対象はY1Gまで。

電磁界解析から再現する場合は、別のクリーンな作業コピーで以下を実行する。FDTD中のNPZは励振ごとに更新される。7励振がすべて終了し、51列が揃ってから次の処理へ進む。局所計算の完了時はfab-local.csvがヘッダを含め27行になる。

```powershell
Expand-Archive compact/sma-case.zip compact/fit -Force
zig cc -O3 -ffast-math -march=native -shared em/seven.c -o seven.dll
& $py em/seven.py ./seven.dll fab
& $py em/fab_local.py
& $py em/fab_section.py
& $py reproduce_y1g.py fab
```

[em/seven.py](em/seven.py) のfabは細線・厚板と太線・薄板の2条件を生成する。公称の0.20 mmと0.16 mmは前節で生成する。[spice/fab.py](spice/fab.py) が各NPZからS行列と受動近似を再抽出する。保存される.incは基板の受動回路だけを含む。メーカーのモデルとコイルのフィット値は外に出さない。

個別再実行では出力が上書きされる。Y1Fの製造候補だけなら `& $py design/timing_variant.py --fab`。保存済みY1Gを残し、R7だけがC23189に変わることを[照合スクリプト](spice/fab_report.py)で検査する。検査の成功は保存値の整合性を示す。しきい値再通過、内部の揺れ、雑音試験はsummary.csvとmesh-noise.csvを読み、発注判断とは分けて扱う。

## Y2 の再現

上記Y1Fの環境、TIの2モデル、68、82 nHと製造公差用の保存データを使用する。村田の同じ配布元から LQW18AN56NG00.s2p を X_MODELS に追加する。使用ファイルのSHA256は BB224C2269A30B8B00413DFE49E160D698F939AFE18D25F0033528DD5FFC7306。提供元モデルとフィット係数はコミットしない。作業コピーで rev-y をカレントにして実行する。生成物は timing/Y2 に上書きする。Python 3.12、NumPy、Pillow、ngspice 41、KiCad 10.0.9 を使用。フォントはArial。

```powershell
python design/y2.py
python spice/y2_controls.py
python spice/y2_validate.py
python spice/y2_stress.py
python spice/y2_plot.py
```

y2_validate は公称、ばらつき、感度を合わせて206行。y2_stress はその行番号を参照するため順序を変えない。Y2.cirは確認用で、上記スクリプトは実行時にコイルをメモリ上で組み込む。直接使う場合は一時フォルダで coil_fit.model(56)[0] を coil56.inc に保存し、TIモデルと .spiceinit を thermal.probe と同様に用意する。設計ファイルをまとめて開く際は pcb/J1.step を同じ作業フォルダにコピーする。ライブラリを含める場合は design/y2.py の一時生成先から取得する。

探索を再実行する場合のみ 33、39、47、62、75 nH も同じ命名規則で用意し、spice/ の y2.py、y2_parts.py、y2_full.py、y2_parallel.py、y2_react.py、y2_search.py、y2_trim.py、y2_finalists.py を実行する。探索の一部は省略容量を0.001 pFで近似しており、判定には使用しない。最終試験はC9とC12の素子と直列寄生を除去する。
