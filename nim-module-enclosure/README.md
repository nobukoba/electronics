# NIM 1幅モジュールケース

[JLCDFM・KiCad 共通手順](../JLCDFM.md) ｜ [パルサーの検査・修正例](../pulser-417/design/jlcdfm/)　端子の突出とパネル開口の確認に参照。

**[最新 R1-H｜前後六角ナット・側面直接タップ](rev-r1h/README.md)** ｜ [本体図](rev-r1h/drawings/01_frame.svg) ｜ [A3全6枚](rev-r1h/drawings/NIM_R1H_A3.pdf) ｜ [見積ZIP](rev-r1h/R1H_RFQ.zip)

A5052-H32板厚1.5の本体に前後各4点の通し穴と側面6点のM3×0.5直接タップ。圧入ナットなし。薄板の締付強度と加工性は未確認。

**[旧版 R1-G｜曲げ逃げ拡大とJLCCNC加工条件の照合](rev-r1g/README.md)** ｜ [前後断面・逃げ](rev-r1g/drawings/05_end_joints.svg) ｜ [A3全6枚](rev-r1g/drawings/NIM_R1G_A3.pdf) ｜ [見積ZIP](rev-r1g/R1G_RFQ.zip)

一体タブの逃げ8か所を幅3、深さ6.5、先端R1.5に変更。板厚1.5の外Rは2.75。金型干渉、長穴・圧入穴と曲げの距離、実物の着脱は業者確認前。

**[旧版 R1-F｜前後一体曲げタブと平板パネル](rev-r1f/README.md)** ｜ [前後の断面](rev-r1f/drawings/05_end_joints.svg) ｜ [A3全6枚](rev-r1f/drawings/NIM_R1F_A3.pdf) ｜ [完成形](rev-r1f/assembled.stl) ｜ [板金見積ZIP](rev-r1f/R1F_RFQ.zip)

前後の平板はそのまま。左壁に前後各2個のタブを一体成形し、別体金具を廃止。直線部の前後隙間は公称0 mm。曲げ部と逃げには局所的な空きが残る。加工相談用。

**[旧版 R1-E｜フロントパネルは平板、取付金具のみ別体曲げ](rev-r1e/README.md)** ｜ [断面](rev-r1e/drawings/05_front_joint.svg) ｜ [A3図面](rev-r1e/drawings/NIM_R1E_A3.pdf) ｜ [完成形](rev-r1e/assembled.stl)

前面パネルの曲げ加工は禁止。R1-Dの前面平板を維持し、切削ブロックを別体のL字金具2個に変更。公称隙間0 mm。加工相談用。

**[旧版 R1-D｜前面パネル裏とケース前端を密着](rev-r1d/README.md)** ｜ [固定部断面](rev-r1d/drawings/05_front_joint.svg) ｜ [A3全6枚](rev-r1d/drawings/NIM_R1D_A3.pdf) ｜ [金具付STEP](rev-r1d/R1D_fit.step)

前後の公称隙間は0 mm。NIM前面の張り出しを維持。板金と別に取付ブロック2個が必要。実機の隙間と製造可否は未確認。

**[R1-C｜前面支持タブの分割・上下各27穴](rev-r1c/README.md)** ｜ [A3全6枚](rev-r1c/drawings/NIM_R1C_A3.pdf) ｜ [前面取付断面](rev-r1c/drawings/05_front_joint.svg) ｜ [金具付STEP](rev-r1c/R1C_fit.step) ｜ [板金見積ZIP](rev-r1c/R1C_RFQ.zip)

前面裏の空きは高さ128 mm。仮PCBとの距離は前面裏から15 mm。実部品の奥行と配線を要確認。金具は仮寸法で、製造承認前。

**[R1-B 寸法図 A3・5枚 PDF](rev-r1/drawings/NIM_R1B_A3.pdf)** ｜ [個別図と加工前の確認事項](rev-r1/README.md#寸法図) ｜ 加工相談用

[AI開発者向け再現手順](REPRODUCE.md) ｜ [開発指示](AGENTS.md) ｜ [依存バージョン一覧](requirements-cad.txt)

Windows x64 の Python 3.13 環境でこのフォルダーから `py -3.13 bootstrap.py` を実行すると、専用環境を作成し、R1-H、R1-G、R1-F、R1-E、R1-D、R1-C、R1-B、R0のCADを一時フォルダーに再生成して保存版と照合します。

- [R1-B 側面着脱案・方式比較・検証](rev-r1/README.md) ｜ [組立STEP](rev-r1/R1.step) ｜ [断面](rev-r1/sections.svg) ｜ [見積資料](rev-r1/R1_RFQ.zip)
- [R0 保存版の組立STEP](NIM_1W_R0_assembly.step) ｜ [R0 見積資料](NIM_1W_JLCCNC_RFQ_R0.zip) ｜ 詳細は以下

いずれも実機未検証。R0の背面タブはコネクタ窓に一部重なるため製作前に要修正。

## CAD作成ソフトとバージョン

R1-Hの図面は [draw.py](rev-r1h/draw.py)、R1-Gの図面は [draw.py](rev-r1g/draw.py)、R1-Fの図面は [draw.py](rev-r1f/draw.py)、R1-Eの図面は [draw.py](rev-r1e/draw.py)、R1-Dの図面は [draw.py](rev-r1d/draw.py)、R1-Cの図面は [draw.py](rev-r1c/draw.py)、R1-Bの図面は [draw.py](rev-r1/draw.py) で生成。ReportLab 5.2.0、pypdf 7.4.2を使用。

| 設計版 | Python | CadQuery | STEP出力 | 生成スクリプトの版（Git） |
|---|---|---|---|---|
| R1-H | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1h/build.py) ファイルID 46a6a04 |
| R1-G | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1g/build.py) ファイルID f5e320e |
| R1-F | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1f/build.py) ファイルID d43c4e8 |
| R1-E | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1e/build.py) ファイルID 11b135e |
| R1-D | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1d/build.py) ファイルID 771fd5a |
| R1-C | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1c/build.py) ファイルID 1f2320d |
| R1-B | 3.13.17 | 2.7.0 | Open CASCADE 7.8 | [build.py](rev-r1/build.py) `2de0b97` |
| R0 | 3（詳細版不明） | 2.7.0 | Open CASCADE 7.8 | [generate_nim.py](generate_nim.py) `b29ca38`、[export_stl.py](export_stl.py) `757ba7b` |

R1-Bは[生成環境の詳細](rev-r1/README.md#生成環境)を参照。R0のPythonとCadQueryは[引き継ぎ記録](CODEX_HANDOFF.md)に基づく。STEP出力の版は各版の個別・組立ファイルのヘッダーで確認した。

# NIM 1幅 汎用モジュールケース R0 — JLCCNC見積・試作用
作成日: 2026-12-31 / 単位 mm / この版は量産承認図ではありません。

## 設計方針・判断履歴

[DESIGN_POLICY.md — 低コスト化、組立性、剛性、NIM互換性、電源ケーブル、試作評価・量産判定](DESIGN_POLICY.md)

## R1の検討経緯

[CODEX_HANDOFF.md — 上下スライドレール、内側への落ち込み防止、側面ネジ止め代替案、見積・検証手順](CODEX_HANDOFF.md)

以下のCAD・BOM・見積データは既存R0です。

## 3D CADプレビュー

**GitHub上で直接回転・拡大できる3Dモデル（STL）:**

- [完成状態を3D表示](NIM_1W_R0_assembled.stl)
- [分解状態を3D表示](NIM_1W_R0_exploded.stl)

PCのWebGL対応ブラウザでドラッグして回転、スクロールで拡大縮小。STLはCAD形状から生成した閲覧用メッシュ（単色）で、製造・編集にはSTEPを使用してください。[STL再生成コード](export_stl.py)。

![3D CAD完成図・分解図](NIM_1W_3D_preview.png)

- [STEPアセンブリ](NIM_1W_R0_assembly.step)
- [3Dビュー（HTMLをダウンロードしてブラウザで開く）](NIM_1W_3D_viewer.html)
- [JLC板金見積データ一式](NIM_1W_JLCCNC_RFQ_R0.zip)
- [外部DC電源供給ケーブル](NIM_external_supply_cable.md)

## アップロード
- JLCCNC Sheet Metal Fabrication: https://jlccnc.com/jp/capabilities/sheet-metal-fabrication
- NIM_1W_R0_assembly.step を1つのアセンブリとしてアップロード。認識されない場合は 01〜04 のSTEPを個別にアップロード。
- 全部品各1個で試作見積、合格後に各10個で量産見積。組立費は含まない見積と比較。
- quote_spec_EN.txt を加工指示欄に添付・転記。ブラケット/コネクタ/ねじを追加部品として勝手に自動見積もりしない。
- 01〜04 のSTEPは最終曲げ形状で、展開データではない。展開と曲げ補正はJLCCNCの工具に合わせて行う。レーザーのみとして見積もらない。
- 生成用 Python (CadQuery) で再編集できる。組立STEPには4つの板金のみ収録。電子部品、圧入ナット、ねじ、NIMフード、ガイド金具はモデル化していない。

## 寸法 / 構成
|部品|材質|板厚|個数|加工|
|---|---|---:|---:|---|
|01 主フレーム|A5052-H32|1.5|1|レーザー+4曲げ、上下通気、端タブ、M3圧入ナット4|
|02 側面カバー|A5052-H32|1.5|1|レーザー+4曲げ、M3圧入ナット14|
|03 フロントパネル|A5052-H32|3.0|1|レーザー+皿穴加工|
|04 リアパネル|A5052-H32|1.5|1|レーザー+皿穴加工、42極切欠き|

外形（板金のみ）幅34.2 / 高さ221.3 / 奥行245.7。筐体幅31.4、高さ199.6。上・下面にそれぞれ16個の21×4.5長穴、開口面積1442.5 mm²（水平投影面積比 約18.7%）。カバー側の折り返しと長穴は干渉しない。ベント寸法はコネクタを除く板金設計値。
四辺の折り返し、閉断面によって剛性を持たせる。溶接や専用押出材不要。重量約549 g（ハードウェア除く計算値）。剛性の実測/FEAは未実施。

## 組立
1. 01 と 02 のφ4.25下穴に、M3圧入ナットを内側へ18個配置/圧入。加工業者に使用ナットの穴径、公差、曲げ近傍の距離の承認を求める。ナットが曲げ工具と干渉する場合は工程順を変更。
2. 主フレームにPCBを固定（側面4個のφ3.3皿穴、基板側には適切な絶縁スペーサーを使う）。PCB取り付け寸法は用途に合わせて変更可能。
3. 前面パネルと背面パネルをフレーム側の各2本で仮止め、本体カバーをつける。前後パネルの残り各2本、および上下の各5本のM3皿ねじを締結。M3×6を初期候補とするが、ナット実物・基板クリアランスを確認して長さ決定。ねじ頭は外形から突出させない。
4. NIM背面コネクタ・ガイドおよび金属保護フードは別途調達。リアパネルのみ変更しやすい構成。
5. 仕上げは導電性化成処理または導電性アルマイトを見積もり依頼。接合・接地部が低抵抗になるよう皮膜条件とマスキング指定を確認。必要なら導電性座金／接地用端子を追加。

## 試作前の必須確認
- 参照: DOE/ER-0457T Fig.2, 3a, 5, 6。NIMビン実物のレール部、前面の6-32 UNC固定ねじ位置、フロント面から背面コネクタ嵌合面の距離を測定する。
- リアコネクタ切欠き：AMP M Series Catalog 82003 p74（202515/202516系）の20.01×51.44窓、左右5.945・上下28.97の4つのφ3.3穴と中心ガイド逃げを元にしている。角R0.41は未付与（レーザー加工の角処理を確認）。中心高さは底面から概ね39.3 mm（CAD Z=-60.5）という暫定値。量産用位置ではない。
- 1990年NIM規格のオスブロックは204186-5/204186-1と明記され、202515-1は旧AMPカタログのNIM用途表示があるが現行規格の全嵌合寸法との一致を未確認。204186系を採用する場合、現物または寸法図でリア切欠きと前後位置を照合してから製作。旧調達概算は確定BOMでない。
- 規格のモジュール用保護フード (202394-2) は別部品。R0のSTEPには含まれず、フードとビン側との接触/干渉および接地を実物で確認。
- 固定用φ6.53穴は仮の位置（Z±105.25）。 captive screw用の裏皿加工（標準図の82°、深さ0.51）および6-32 UNCのねじ型式は実物確認後に追加。
- 曲げ公差・接地・寸法を確認した1台で挿入抜去・隣接スロット干渉・前面固定・冷却・温度上昇・通電評価。力をかけて挿入しない。試作合格後のみ10個へ。
- STEPの再取込、4ソリッド、各部品の形状妥当性、ペアごとの体積干渉 (<0.01 mm³) を検証済み。実機嵌合・板金工具干渉・電気安全試験は未検証。

## 公開資料
- DOE/ER-0457T: https://digital.library.unt.edu/ark:/67531/metadc1408473/
- CLEAR-PULSE NIM寸法参考: https://clearpulse.co.jp/pdf/NIM-1_2_3_4_catalog.pdf
- TE 202515-1: https://www.te.com/en/product-202515-1.html
- AMP 82003 p74: https://media.onlinecomponents.com/productfiles/mf-amp/eng_cat_82003_0806_m_series_pin_socket_.pdf
- JLCCNC: https://jlccnc.com/jp/capabilities/sheet-metal-fabrication
