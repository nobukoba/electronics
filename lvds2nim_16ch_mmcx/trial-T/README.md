# LVDS to Fast NIM 16ch　Trial T / Rev L-T

**発注保留**　[製造前の公差・電源・波形再検証](preflight/README.md)でMMCX固定脚と完成穴の干渉リスクを確認。

2027-01-02 JST。120 × 39 mm、6層。Trial SからのDFM修正版。基板の部品配置、回路、信号経路、18測定点を維持。試作用の検討データ。製造承認前。

[KiCad原本・検査済みGerber・BOM・CPL・検査記録・ケース・デバッグ手順のZIP](TrialT-review.zip) を展開し、trial-T/lvds16.kicad_pcb を開く。製造用の検査入力は内包の LVDS16-TrialT.zip。実機デバッグは debug/README.md から開始する。

## 現行ケース [R19](case-R19/)

左右の短い側壁はスリットなし。造形には [R19の上下セット](case-R19/R19.zip) を使用する。TrialT-review.zip 内のR18は旧版。

## 2027-01-02　見積と性能比較

[試作方針](../REQUIREMENTS.md) に従い、Standard PCBA（OSP）と現行のTLV3601・OPA695を採用。基板5枚・上面実装2台で59,295円。[見積と電源共有の比較結果](comparison/) を参照。発注前の確認事項は引き続き有効。

## JLCDFM 画面転記

2027-01-02 19時台 JST。T版の同じジョブでBOMとCPLを登録、30品種の照合とモデル保存後にSMT、PCBを個別に実行。Statistics各行の合計。詳細には各層50件等の上限があり、全物理箇所数を表さない。

|検査|Danger|Warning|Good|
|---|---:|---:|---:|
|S PCB|16|549|795|
|S SMT|2|69|50|
|T 初回 PCB|2|93|1236|
|T 最終 PCB|0|57|1274|
|T 最終 SMT|0|69|50|

- USB5の平行配線間に約0.02 mmの隙間が残っていたため4本を0.55から0.72 mmに拡幅。端子直下のR21、R41とC24のビアを移設。Lead to hole distanceはDanger 2→0。GNDとVCMPのビア位置を見直し、隣接ランドの間隔を確保した。
- ビア495個の穴径0.30 mmを維持しランド径を0.60から0.61 mmへ変更。環状幅は公称0.155 mm。全6層のランドを照合。シルク線幅0.16 mm。U5付近のOR5の短い区間を1.00から0.94 mmに変更。電源と熱の実機検証は未実施。
- PCB残件はtht to smd 50、Slot width check 4、表面パッドと配線1、内層ランドと銅箔2。表面はU5付近 (79.37,57.40) で表示0.15 mm。内層は (111.72,74.04) と (112.39,67.91) で表示0.11、0.14 mm。単位mm、KiCad座標。plane.pyでGerberの塗り領域を復元した非接続領域との最小正間隔は約0.2005 mm。解析差の原因は未確定。電源幅・帰路への影響を避け追加変更を保留。
- SMT残件はComponent through-hole 50、Component clipped by board outline 19。コネクタの嵌合・突出と保持を優先し、USB固定長穴0.65 × 1.30 mmと外形を維持。端子の向き、穴公差、はんだ充填、組立治具を工場と確認する。
- **製造判断保留**。オンラインのドリル2層がともにPlated表示。出力原本のFileFunctionはPTHとNonPlatedに分離し、NPTHはX 56.5 / 168.5、Y 53.75 / 81.25の四隅の直径3.40 mmのみ。工場CAMで区分確認が必要。全ポート3次元電磁界解析、熱、実機試験は未実施。

## ローカル検証

KiCad 10.0.9でゾーン再充填、DRC・ERC・未配線・回路図不一致0。故障注入用一時コピーで線幅、ビア、環状幅、長穴幅・縦横比の違反を検出。信号トラックと信号ビア位置をS版と比較。1589区間は水平・垂直・45度のみ。信号96経路の端子順、パッド外分岐なし、コネクタ19個のマーク、M3周囲半径4 mm、18測定点、実装257点を照合。診断のオフラインテスト11件成功。

KiCad同梱Pythonで extract.py lvds16.kicad_pcb T と pads.py、Shapely 2環境で audit_t.py、angles.py、branches.py、plane.py、debug/diagnose.py --self-test を実行できる。plane.pyには内包の製造ZIPをgerberに展開する。design.py、test.ps1、pinmarks.pyは隣にtrial-Sが必要。make.ps1による再出力は別の作業コピーで行う。入力ハッシュはlayers.txt、アーカイブ内容はSHA256SUMSを参照。

## 検査入力 SHA-256

- LVDS16-TrialT.zip 6a7d77539fc4caec976d5e3cc83053cf6fa663df924effd6af5c9128933fd551
- CPL-T.csv 30990997a885b43a1c59894cbf3d4ae759ba3be7e33b47e30e0ce14095c38198
- BOM-stock-review.csv cec3d067dcbbe53e45b4a0f3f0558e797880b0e34a6ccac525c5ac12cd190c17
