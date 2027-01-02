# pulser-417 の開発を引き継ぐAIへ

## [R269-Kの解析・実装結果](r269-k/)を次の比較基準とする

- 製造保留。最初に全試験、合否基準と未確認点を一覧化する。公称、損失あり、ばらつきの波高と形状、再交差、温度、正負の戻り、Q1飽和を独立判定。1 m・10〜15 pFを1 pF刻み、1.25 m・2 mと3 m・48→52 Ω・15 pFを省かない。−10 mVの全負方向交差を数え、禁止時間やヒステリシス後の結果と混ぜない。最悪条件は時間刻みを詰めて再試験。標準だけで実機保証しない。
- KはMMCX、L1のみコイル、C1/C7はNP0/C0G、抵抗全点Basic。CPL補正、38点と手付け2点を区別する。候補変更後は部品表、回路、基板、デッキを照合する。KのVia環状幅0.20 mm制約はKiCad.zipのdfmKと対で維持。新規ビアも外径0.72 mm・穴0.30 mmから検討し、Gerberから照合。
- 銅箔変更時はケース込みのOUT・ジャック2ポートとJA/JBを含む局所容量行列を再抽出。生Sの受動性、近似誤差、メッシュと時間刻みの差を確認する。論文PM4、Phillips実測、計算値を区別する。

## 新規配置・改版前に確認すること

[共通の製造確認](../JLCDFM.md)と[417 の JLCDFM 履歴・DRC](design/jlcdfm/)を読み、同じ製造条件に適用できる値と例外を先に整理する。R269-H は MMCX 専用。以下の旧 SMA 版の部品・ケース・実装条件を混ぜない。PTH ランドと SMD の外周間隔、丸ランドのマスク、シルク、端子とスイッチの突出、測定点へのアクセスを配置時に確認する。再生成時は設定を保持し、H の検査コピーで check.py --test を実行する。最終 ZIP と同版の BOM・CPL による JLCDFM の実施状況、例外と根拠を記録する。

## 旧 Y4G SMA 版の記録

[Y4G 最終検査と未解決点](rev-y/timing/Y4/gnd/bottom-only/final/) ・ [図面集 A4横 4枚](rev-y/timing/Y4/gnd/bottom-only/final/Y4G-A4.pdf) ・ [水平分割・SMA片側0.20 mm](rev-y/timing/Y4/gnd/bottom-only/case/slim/)　**製造保留**

[Y4G SMA標準ケースは放熱スリットなし](rev-y/timing/Y4/gnd/bottom-only/case/slim/)。スリット付きは比較用に限定する。

[裏面34点のみ実装する版](rev-y/timing/Y4/gnd/bottom-only/)　BT1とJ1は手元で取り付ける。Economic候補。両面36点版と区別し、変更時は design/y4g_bottom.py で再生成・照合する。製造保留。

現行版では[裏面実装の確認票](rev-y/timing/Y4/gnd/bottom-only/DFM.md)を優先する。再生成と比較は[最終検査手順](rev-y/timing/Y4/gnd/bottom-only/final/RUN.md)。水平分割・SMA片側0.20 mmが標準。design/y4g_silk.inc の NK by Codex と Jan. 1, 2027、移動後のJ1を維持する。--previous は旧分割専用。水平分割の強度・電磁界は旧結果を流用しない。旧スリット比較用の --compare を標準に使わない。変更前に全検証項目と残課題をまとめ、通常検査と拡張警告を分けて報告する。

## Y4Gを変更したときの製造確認

[製造判定](rev-y/timing/Y4/gnd/JLC.md)と[実装依頼案](rev-y/timing/Y4/gnd/DFM.md)は両面Standard版のみで参照する。両面版は2層1 oz、SMA込み36点。旧版の点数・注文ファイルを流用しない。J1中心の長いOUTランドは表面。U5の実装回転と3Dモデル補正を区別する。

1. 変更前にJLC公式の基板・PCBA能力、捨て基板、実装対象部品を再確認し、採用条件、判定値、未確認点を記録する。JLCの条件変更を見逃さない。
2. A4・外形・測定点を維持する。基板を再生成し、KiCad ERC、DRC、回路図照合、BOM・CPL、12測定点、3Dモデルを確認する。Y4Gの生成には design/y4g_layout.inc と design/y4g_silk.inc が必要。
3. 発注候補のGerber ZIPそのものを design/y4g_jlc.py で検査する。文字高1.0 mm、線幅0.15 mm、シルク対マスク開口0.15 mm以上。KiCadの警告0でもこの検査を省かない。銅箔、ドリル、マスク、ペースト、同一ネットの隙間も確認。想定外のGerber構文、寸法、部品変更時は検査器も見直す。数値や合否基準を結果に合わせて緩めない。
4. 単板Gerberと同じ版のBOM・CPLを使う。外周はルーター指定、Vカット不可。工場パネル、捨て基板、位置合わせマーク、分割方法、SMA嵌合と実装方法、部品在庫と見積もりを工場に確認する。ローカル検査合格を発注許可やJLCの承認と混同しない。

[Rev Y4G 測定点12個の最新版](rev-y/timing/Y4/gnd/)　J1外皮＝GND 0 V、電池負極＝VEE −2.5 V（安定時）。TP11 VIN、TP12 BASE追加。製造保留。

[変更前のRev Y4基板・評価](rev-y/timing/Y4/board/)　12 pF・270 Ω・U5。製造保留。裾、波高のばらつき、低電圧移行、内部波形、電磁界の収束とSMA実装の制約を確認すること。旧版の製造データを混用しない。

[旧版Rev Y3評価](rev-y/timing/Y3/)　製造保留。3 m・5 pF公称で負側を改善。裾、起動、低電圧、負荷条件とSMA実装に制約あり。旧版の発注データを流用しない。

[旧版Y2追加検証](rev-y/timing/Y2/audit/)　製造保留。Y2電磁界の格子によって再通過判定が変化。旧版の結果を製造判断に使わない。

## 改善項目を後出ししない

作業開始時に、既知の問題・改善候補・副作用・前提・試験範囲・数値判定基準・未検証項目を一括で提示し、対象版に記録する。波形、再トリガー、温度、電源、部品・基板公差、ケーブルと負荷、雑音、起動・連続動作、機構、実装性を最初に確認する。未指定の仮定は仮定と明示する。結果を見て判定窓、しきい値、比較対象、試験母数を都合よく変えない。新たな問題を発見したら直ちに共有し、発見条件・影響・対策・残る制約を同じ記録に追記する。成功例だけを掲載しない。最終報告は同じ一覧に沿って合否、未検証事項、製造可否をまとめる。

温度安定性、寄生発振と余分なパルスの抑制を優先する。初回のしきい値通過時刻のずれは最適化の対象外。部品変更前後に[安定性試験](rev-y/timing/short5/stability/THERMAL.md)を実施し、モデルで検証できない電源発振と連続動作を明示する。

[Rev Y2 の評価と判定](rev-y/timing/Y2/)　1 m公称は−799.2 mV、裾1.56 mV。長尺の反射と雑音による再通過が残るため製造保留。基板と部品表をY1Fと混ぜない。

最初に[再現手順](rev-y/REPRODUCE.md)を読み、rev-y で `python reproduce_y1g.py check` を実行する。基準の再現と設計変更は別の作業コピーで行い、保存波形と比較する。

[Y1FのPCB公差・低温試験](rev-y/timing/short5/stability/fab/)を先に確認する。Y1GからR7だけ5.6 kΩに変更。rev-yで `python reproduce_y1g.py fab-check`、製造候補は `python design/timing_variant.py --fab`。低温時の48 Ω線路・52 Ω終端、逆向きの不整合、絶対電圧での再通過と残留振動、SMAの実寸適合を確認する。温度試験と再現性検証の合格だけで無発振や製造可能と判断しない。

1 m同軸・5 pFの比較元は[Y1G](rev-y/timing/short5/stability/)。Y1SからC9だけ2.2 pFへ変更。design/timing_variant.py --guard5で生成する。しきい値−10 mVの再通過を公差と線路不整合の組合せで評価し、電磁界格子・時間窓による判定変化も明記する。

[Rev Y1S](rev-y/timing/short5/)がY1Gの比較元。design/timing_variant.py --short5、spice/short_final.pyを参照。Y1SとY1GのL2位置は22 Ω、L1は68 nH。Y1M・Y1HのBOMと混ぜない。

このディレクトリの作業では、直近のユーザー指示を最優先し、日本語で結果と未確認事項を伝える。開始時に [概要](README.md)、対象版のREADME、git statusを確認する。共通SMA・1コイルの旧候補は[Rev Y1M](rev-y/timing/match/)。design/timing_variant.py --matchで再生成し、1 m・50 Ω・2 pF、−10 mVの再通過と正側の極値を確認する。Y1Kは比較元。母体は [Rev Y](rev-y/README.md)。旧版は比較用に残し、別プロジェクトやユーザーの未コミット変更を巻き込まない。

## 設計と計測

- プラスチックシンチレータ＋PMTの参考波形に合わせた負パルス。受信端50 Ω、1 m同軸で−800 mV、半値幅3.4 nsが目標。負のピークと半値幅のほか、主ピーク前の逆振れ、後続の正負の極値と時刻を別々に比較する。
- Rev Yの比較基準は[負の二次パルス](rev-y/spice/delay_test.csv)を追う。整合時にも約26 ns後に標準−8.19 mV、Dual−8.62 mVが現れる。R2の変更で時刻は動くが振幅はほぼ一定。結合経路は未確定。低しきい値での二重計数を実測してから判断する。1 MΩ試験の未収束データを結果に含めない。
- SHIELDは安定化電源の正側。オシロ接地はTP3/TP10。接地同軸とTP2（VEE）への接地クリップを併用しない。TP1～TP10の露出と無ペーストを維持する。実測と計算を明記して区別する。
- CR2032、2.5 V LDO、手動スイッチ、31.15 × 25.5 mm、M2皿ねじとナット4組、SLAケース。J1は共通版で横付けSMAとLEMO 00のどちらか1個。SMA-only版にはLEMO用の穴がない。旧Rev Y標準のL2は10 Ω抵抗。Y1SとY1Gでは22 Ω。DualはL2が27 nHで、ほかの定数とペーストも異なる。

## Rev Y1の定数変更

旧比較版はY1K（R2＝560 Ω、C2＝10 pF、R7＝22 kΩ、timing/keep-r7の製造ZIP）。Y1.cir生成後にdesign/timing_variant.py --keep-r7で再生成。比較用の共通SMA標準のY1はR2=560 Ω、C2=10 pF、R7=47 kΩ。Rev Yの基板、機構とSパラメータを共用し、製造データはrev-y/timingだけを使う。下の既存解析とpackagesは比較元のRev Y用。Y1の製造候補はdesign/timing_variant.py、波形はspice/timing_y1.pyとspice/refine.pyで再生成する。主ピークからの時刻を揃え、負の再通過、復帰途中の揺れ、正側の裾、負荷不整合と入力容量依存を確認する。

## SMAの2ポート連成解析

[実行手順と結果](rev-y/spice/sma.md)を参照。Rev Yで `run-models.cmd --offline --em 0.16` が検証用。従来のY.cirは比較基準。新しいY-sma0.16.cirではCviaからCcontactまでを全置換している。LCは等価モデルなのでBOMに入れない。PCB、SMA端子、ケースを変えたらGerberとSTLを更新し、両ポートを再抽出する。波形と遅延、有限時間窓、相反性、受動性、AC照合を確認する。LEMOやSMA専用形状に同じSパラメータを使わない。

## 再現・変更・検証

作業ディレクトリは以下すべて rev-y。WindowsではPythonランチャー、ngspice、KiCad 10のCLIを使用。コマンドに失敗したら生成物を公開・製造セットに混ぜず、原因を確認する。

1. [モデル手順](rev-y/spice/README.md)に従い `.\run-models.cmd` で数値照合。公差、長時間、同軸と遅延診断は `.\run-models.cmd --full --cable`。再取得不要なら `--offline`。東芝比較は任意の `--mos`。同意は各利用者が行う。メーカー配布物、同意情報、認証情報、個人の配送情報をコミットしない。
2. 回路・配置は design/parts.py、schematic.py、board.py、製造分岐は orders.py と packages.py を先に確認。これらは生成物を上書きする。KiCadでの手編集を退避・反映してから再生成する。形状変更時は別作業コピーで下記を順番に実行し、各コマンドの終了コードを確認する。

```powershell
$env:KICAD_CLI = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
py -3 design/schematic.py
py -3 design/board.py
& $env:KICAD_CLI pcb drc --refill-zones --save-board -o drc.rpt pcb/pulser-417.kicad_pcb
py -3 design/orders.py
py -3 design/packages.py
py -3 design/check_pads.py
```

3. ERC、DRC、未配線、回路図との整合性、片面ごとの向き、BOMとCPLの参照番号、DNP、ガーバーの開口、10測定点、packages/SHA256SUMS.txtを確認する。新しい部品のMPN、ピン配列、推奨ランド、供給状況、実装区分を照合する。JLCの最新部品ページを番号.jlcで外部に保存し、`py -3 design/stock.py <保存先>` で再集計する。
4. 銅箔変更後は em/matrix.py と em/shared.py、em/propagate.py（断面と格子を更新してから実行）→ spice/extract.py の順で容量行列を更新し、出力線路の形状と遅延、Y.cirの全定数と接続、Dual差分を再照合する。局所3D静電界、J1均一部の3D FDTDと伝送線路を使う。Q1は推定モデル、LDOと発振入力は簡略化。実機保証や3D全波解析と表現しない。基準CSVを更新する前に差分の理由を記録する。
5. 機構変更は compact/build.py（OCP）から生成。compact/fit の出力を確認し、STL閉形状、STEP再読込、ケーブルナット、LEMOと受動部品、スイッチ、電池と蓋、皿穴周囲の肉厚を再確認する。ケースZIPは別途再梱包する。現状の機構確認は標準版が対象。

## 見積もりと出荷

[製造の確認事項](rev-y/README.md)と[実装指示](rev-y/jlcpcba/assembly-notes.txt)を読む。共通SMA・標準版は32点。Dualは34点。同一パッケージの内側のGerber ZIP、BOM、CPLを使う。機構は上下STLを別々に指定する。掲載在庫、実際の引当、実装審査、発注、出荷を区別する。見積もり用の情報を購入の承認として扱わない。公開リポジトリには個人情報や注文セッションのURLを書かない。
