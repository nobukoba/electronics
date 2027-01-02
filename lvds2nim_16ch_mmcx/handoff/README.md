# 16CH LVDS to Fast NIM 引き継ぎ　2027-01-02

**最新の作業版は Trial L / Rev L-L。115 × 39 mm、未発注・実機未試験。** ケース未設計。親ディレクトリの基板は旧 Stock F。

[Trial L 設計・検証記録・Codex診断ツール一式](TrialL-39mm-review.zip) と [復元スクリプト](restore.py) を同じ場所に保存する。Python 3.9 以上を使用。Windows PowerShell でそのフォルダから次を実行する。

~~~powershell
python restore.py LVDS16-work
cd LVDS16-work/trial-L
Get-Content -Encoding UTF8 README.md
Get-Content -Encoding UTF8 debug/README.md
python -X utf8 debug/diagnose.py debug/simulated.json
~~~

復元先は新しいフォルダ名を指定する。復元時にSHA-256、CRC、診断の自己試験11件を確認する。trial-L/lvds16.kicad_pro を KiCad 10 で開く。最後の模擬試験はCH05〜08の異常に対してVM2とTP7/TP16を示し終了コード6となる。実機には接続しない。

![Trial L 部品面](TrialL-top.png)

- 四隅はM2.5用φ2.7 mm、中心間109 × 26.8 mmで対称。両面φ7 mmを確保。対辺5 mmの金具は板端まで公称0.113 mmのため公差を確認する。stack-16mm.step は2枚重ねの参考モデル。
- テストパッドは電源9点とGND9点。debug/channels.csv と debug/plan.json にJ1からMMCXまでの経路と測定箇所を記載。Codexは実機試験前に debug/README.md を読む。計測器、治具、保護設定と実機規格は未確定。
- 試作採否は保留。3次元フルウェーブ解析、熱、CH1の配線変更と電源ノイズの影響、JLCDFM、実装・実測は未確認。共通AGENTS.mdのコネクタ1番ピン三角印も全端子で再確認する。
- 比較用 trial-K と再生成用 dev-H、stock-J は必要なファイルだけを収録。閲覧・ログ診断に再生成は不要。再生成時は複製先で KiCad 10 付属の python.exe と kicad-cli.exe の絶対パスをそれぞれ $py、$cli に設定する。通常の Python 環境には Shapely、NumPy、OCP、vtkmodules が必要。再生成後は debug/build_plan.py で照合・更新する。
- 公開用にXMLのローカルパスを相対化し、検証用ハッシュを更新した。基板、回路図、製造データはTrial L検証時と同一。

---

## 旧版 Stock H / R10 の記録

以下は旧版を再確認する場合だけ使用する。復元時は --legacy を付ける。

## 1　復元する

[旧設計 Stock H](StockH-R10-review.zip)・[比較用 Stock G](StockG-baseline.zip)・[復元スクリプト](restore.py) を同じ場所にダウンロードして下記の最後のコマンドを実行。あるいは Windows の PowerShell で新しい作業フォルダから次の全行を実行する。Git、Python 3.9 以降、KiCad 10（標準ライブラリと3Dモデル含む）を使用。

~~~powershell
git clone --filter=blob:none --sparse https://github.com/nobukoba/electronics.git electronics
cd electronics
git sparse-checkout set lvds2nim_16ch_mmcx/handoff
cd lvds2nim_16ch_mmcx/handoff
python restore.py --legacy ../LVDS16-work-H
~~~

SHA-256、ZIPのCRCと必須ファイルを確認し、新規フォルダだけに展開する。既存の作業は上書きしない。ZIP2個の展開と比較スクリプトは別の空フォルダで確認済み。手動展開なら stock-G と stock-H を兄弟フォルダにする。作業用フォルダはコミットせず、公開対象のみ選ぶ。

- **stock-H/lvds16.kicad_pro** を開く。基板、回路図、専用DRC、シンボル、LocalDC.pretty、DCのSTEPを同梱。表面実装257点の配置は CPL-H.csv、部品表は BOM-stock-review.csv。
- 外観は stock-H/case-R10/views/ の top.png、pcb.png、ports.png、case.png。CADは case-R10/assembly.step、造形用は jlc3dp/ の上下2個。R9と取付穴位置が異なる。
- stock-G は比較用の抜粋。G基板、ネットリスト、JLCDFM-StockG.pdf、旧ガーバー、R9のSTL、解析コードと結果を収録。旧README中のG再生成、R9全CAD、Fとの比較資料の一部は含まない。Hの復元に旧PCやStock Fは不要。

## 2　守る設計条件

- 16入力 LVDS → 負極性 Fast NIM、50 Ω終端、立ち下がり約1 ns、追加ジッター目標10 ps RMS以下。固定スキューも抑える。低価格化や小型化でジッターを増やさない。片面配置、6層、GND・電源フィルターを維持。
- MMCX横一列16個、6.60 mmピッチ。全端子側面。5 V USB-C と DC 5.5 × 2.1 mm。J1は34極IDC C79866。ヒロセ純正品とは異なる。使用予定ケーブルのキー、向き、ピン割りと嵌合を確認する。
- 頑丈なケース上下2点、M2.5×20皿ねじとナット各4個。シートや追加部品なし。背面は平坦に、端子周囲はプラグが干渉しない最小限の窪み。放熱スリット、刻印、補強を維持。SLA/SLSの公差を造形先と確認する。
- 最新の希望はさらなる小型化。シルクの削減・裏面移動可。現状はRCNP、URL、By NK & Codex、Jan. 2, 2027を保持。中央シルク下の裏面には入力32本が通る。空きに見えても配線・帰路を確認する。

## 3　完了範囲と次の作業

Hは基板115 × 45.95 mm、ケース122.2 × 52.15 × 21.8 mm（IDC突出込み奥行52.78）。Gから奥行1.20 mm短縮。1.50 mm短縮の試案では干渉が出た。入力配線・ビア656要素一致、GNDビア359個、全16chで段間を同量短縮。出力配線OUTは同長。DRC・ERC・未配線・回路図不一致0、CAD干渉138組・組立27条件で重なり0。実機未評価。詳細はHのREADME.md、compare.txt、drc.txt、erc.txt、case-R10/checks.csvと各ログを参照。

1. Hを保存したまま次版を別フォルダに作成。まずHの製造出力を検査する。[共通指示](../../AGENTS.md)と[JLCDFM手順](../../JLCDFM.md)を読む。USB4125-GF-Aの固定脚1 mmに対し基板1.6 mm。実装先へ保持力を確認。長脚候補C5246813は未採用。変更時はBOM・実装検査も更新。
2. **HのJLCDFMは未実施**。LVDS16-StockH.zip、CPL-H.csv、BOM-stock-review.csvの版を揃える。シルクはmake.ps1で加工するため最終Gerberで穴との干渉を確認。GのみPCB Danger 0／Warning 522、SMT Danger 0／Warning 69。過去にシルク対ビア4件をタイトル右移動で修正。見積想定2台。発注・決済は行わない。
3. **HのSPICE・電磁界は未実施**。Gの50 Ω・1 m同軸、16ch同時条件で立ち下がり約0.986 ns、固定スキュー約11.93 ps、CH8ジッターは雑音仮定に基づく約8.42 ps RMS。Hの保証値ではない。Gのtimingとemを別作業先へコピーし、Hの配線長、寄生値、電源・GND、筐体寸法を反映して比較。実測も必要。
4. GのopenEMSは出力部の近似。局所3chのみ−60 dB到達。16ch単独・同相励振は78,000ステップで約−46／−41 dB、微小結合は未収束。全6層フルモデル未完成。負荷を避けるため並列起動せず、まず保存済みデータを読む。GのREADME末尾に条件・再解析手順あり。
5. さらに縮める場合は電源部の中央移動を案として検討。差動線と帰路、ノイズ、スキュー、ケーブルとネジの逃げを再評価する。現状案では未着手。

## 4　軽い確認と再生成の区別

復元後 stock-H で次を実行できる。比較は同梱のafter.xmlを読む。編集後は回路図から再出力する。

~~~powershell
$bin='C:/Program Files/KiCad/10.0/bin'
$py="$bin/python.exe"
$cli="$bin/kicad-cli.exe"
& $py compare.py
& $cli pcb drc --refill-zones --schematic-parity -o recheck.txt lvds16.kicad_pcb
& $cli sch erc -o recheck-erc.txt lvds16.kicad_sch
~~~

compact.py と try.ps1 はGからHを再作成し編集を上書きする。閲覧・通常の編集には使わない。再生成時のみコピー上で produce.ps1、case-R10 内で python validate_case.py、stock-H に戻り python case-R10/views_setup.py。CAD用にOCP、vtkmodules、shapely、numpy、scipyが必要。bundle.pyで再梱包する際は after.xml も追加する。

SPICEにはKiCadのngspice.dll、KIBIN、TI_MODELSを設定。TI配布のsboc036d.zipとsbombz3.zipは別途用意。旧PCの相対パスを使わない。EMはopenEMS 0.37とCSXCAD。旧版の解析入力は自動で新基板を読み込まない。
