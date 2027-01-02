# 16CH LVDS to Fast NIM　Trial S / Rev L-S / ケースR18

2027-01-02　基板120 × 39 mm、6層。試作検討用。製造承認・実機試験前。基準はTrial Rと共通要件7a60d4c。変更はシルクと版表示。R18は上下セットのまま使用する。debug/README.mdにCodex用の試験手順、REVIEW-ja.mdに改版前の一覧を収録。

## 実施結果

- 裏面の4行を移動。J1マスク開口と印刷の最短距離は0.1743から2.0243 mm。日付はJan. 2, 2027。マスク・ドリルと印刷の重なりは表裏0件。穴との最短距離は表0.271、裏0.325 mm（丸め値）。
- J1の三角を保持し、J2、J3、J11〜J26に追加。J3はA1パッドがないUSB4125-GF-Aのため実装面左端のA12 GNDを基準にした。https://gct.co/files/drawings/usb4125.pdf を参照。pincheck.csvで19端子の印刷輪郭・方向・基板と回路の対応を確認。実装後の実物は未確認。
- 途中で16番三角とビア穴が重なり、日付も穴から0.006 mmに接近。J26の三角を左側に移し、行間を調整した。layers.txtに最終値。6銅層・マスク・外形・ペースト・ドリルの図形はRと同一。1607線分すべて水平・垂直・45°。信号96経路の端子順を確認。電源・GND節点はbranches.csv参照。
- KiCad 10.0.9のDRC・未配線・回路図不一致・ERCは0。既存の除外設定は比較のため維持し、除外項目は未判定。fault.txtは一時コピーで長穴幅、縦横比、環状幅、ビア外径、線幅の異常検出を確認した結果。BOMとCPLはRの257点を維持。全495ビアは穴0.30、ランド0.60 mm。診断表を再作成し模擬11試験を通過。
- timing/summary.csvは入力配線長を更新した予備計算。Stock Gの回路・簡略電源・出力寄生モデル、TLV3601とOPA695のTIモデル、27℃設定、最大6 ps刻み、46 ns、入力エッジ1 ns、1 m同軸、50 Ω受端。CH1から順に1、2、15、16chを同時駆動。16ch時の低レベル約−0.784 V、90→10%の下降時間約0.986 ns、50%点の固定スキュー12.42 ps。静止chは−0.4 V交差なし。線間の電磁結合は未反映。追加ジッター10 ps RMS目標の判定には使えない。
- 残件は現行形状の全ポート電磁界解析と回路への反映、電源・熱、IDC C79866のケーブル嵌合・極性、USB固定脚、M3工具・公差、実機試験、最終JLCDFMと見積。R18の機構検査はTrial Rの記録を参照。ケース変更なし。

## 再確認

Windows、KiCad 10、Python 3、Shapely 2、NumPy、Matplotlib。KiCadのbinをPATHに加え、PowerShellで $cli をkicad-cli.exe、$py を同梱python.exeのパスに設定。trial-Sのmake.ps1でGerberを再出力。表シルクはplot.pyを経由する。debug/diagnose.py --self-test は電源・計測器不要。timing内でKIBINをKiCadのbin、TI_MODELSを別途入手したsboc036d.zip、sbombz3.zipの格納先に設定し、python bank.py、python summary.pyを順に実行。TIモデルは同梱しない。validate.ps1とfinish.ps1は比較用に隣接するtrial-Rが必要。単独で開く基板原本はlvds16.kicad_pcb。

[設計・試験記録ZIP](TrialS-review.zip)　下記のファイルは展開後のtrial-Sフォルダに収録。

SHA-256 `5ac93a681b8ea841e28bb2b7671d14979f8bd37f64e5eccf264fade0a6f69dc1`
