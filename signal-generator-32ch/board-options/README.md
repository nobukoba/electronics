# AMANEQ HR-TDC用モジュールと専用基板の比較

[金額表](comparison.csv) ・ [再計算](compare.py) ・ [専用基板の波形解析](../spartan7/README.md)

用途は10 ns幅の2発を1 nsまたは2 nsのLowで区切り、同じ波形を32対へ出す試験。設定の1 nsは500 MHz DDR、8対1、1 Gb/sで生成する。[Artix-7 DS181 Table 15](https://docs.amd.com/api/khub/documents/iAkxxTOk96ANLJqYf2hgrQ/content#page=15) では−2の送信上限1250 Mb/s。[UG471](https://docs.amd.com/api/khub/documents/IbGcnPFe6eF19RHma_Y~IA/content#page=91) に従いHRバンクでLVDS_25を出すためVCCOを2.5 Vとする。FPGAの仕様と受端の隙間は別々に評価する。

## 候補

- [Trenz TE0714-04-42I-B-L](https://www.trenz-electronic.de/en/FPGA-Module-with-AMD-Artix-7A35T-2I-16-MByte-Flash-3-3V-Config.-3-x-4-cm-LP/TE0714-04-42I-B-L) は99.96 USD。XC7A35T-2CSG325I。モジュール方式の第一候補。[Rev04 TRM pp.8,16–20](https://www.trenz-electronic.de/trenzdownloads/Trenz_Electronic/Modules_and_Module_Carriers/3x4/TE0714/REV04/Documents/TRM-TE0714-04.pdf) でJM1のBank 34とJM2のBank 15から各24対。各16対を選び、JM1.62とJM2.53へ2.5 Vを供給。3.3 V構成品でR24実装を照合し、規定の電源順序を守る。購入前にLP版の嵌合高さ、全ネット、電源ピン配置を再照合する。[相手コネクタ候補 23838](https://www.trenz-electronic.de/en/Samtec-Razor-Beam-REF-189016-02-LF-04.0-100-pins-for-all-4-x-5-SoMs/23838) は12.91 USDを2個で予算化。
- [Trenz TE0725-04-42C-1-A](https://www.trenz-electronic.de/en/FPGA-Module-with-AMD-Artix-7A35T-2C-2-x-50-Pin-Header-3-5-x-7-3-cm/TE0725-04-42C-1-A) は111.86 USD。XC7A35T-2CSG324C。[専用回路図 p.5](https://www.trenz-electronic.de/trenzdownloads/Trenz_Electronic/Modules_and_Module_Carriers/3.5x7.3/TE0725/REV04/Documents/SCH-TE0725-04-42C-1-A.PDF#page=5) にJ1とJ2各21対。VCCIO34/35はR17/R25経由で3.3 Vに接続される図。実装品では0 Ωを外し絶縁確認後にJ1/J2の6、45番から各2.5 Vを給電。モジュール本体の3.3 Vは維持。2.54 mmヘッダでの反射、隣接線結合、改造工賃が未確定。100 MHz基準の場合はMMCMを10倍、2/8分周。基準入力端子とクロック経路を確認する。
- [AMD SP701](https://www.amd.com/en/products/adaptive-socs-and-fpgas/evaluation-boards/sp701.html) は836 USD。[UG1319のFMC仕様](https://docs.amd.com/api/khub/documents/1eMjAaw1mrQAHBV~fqgRng/content#page=37) にLA 34対、VADJ 2.5 V選択可。購入済みならFMC変換基板の費用のみ検討。大型筐体の実費は別途確認。
- [ALINX AC7A035](https://docs.alinx.com/wiki/AMD-SOM/Artix-7/AC7A035/AC7A035-User-Manual.html) はDDR用1.5 V以外が標準3.3 Vのため除外。[Arty A7](https://digilent.com/shop/arty-a7-100t-artix-7-fpga-development-board/) の−1系も950 Mb/sのため対象外。

## 製造予算

1 USD=150円固定。Trenzは直販サイト表示の税込USDをそのまま予算に使用。日本向けの課税や請求額、他社の税条件は一致しない。新規の送料、輸入税、開発費、書き込み治具、改造費、再試作を除く。専用基板は従来の[見積もり条件](../budget.csv)を維持。各案のケース・ケーブルは同じ3,600〜7,650円の枠で比較。発注見積書ではない。

モジュール用変換基板は6層7〜17 USD、KEL 7〜20、実装2〜6、3.3 Vと2.5 V電源・USB-C/UART等8〜16。TE0725のヘッダに2〜5、SP701のFMC周辺に25〜60 USDを仮置き。SP701はUSB・電源既設のため補助部材0〜2 USD。[JLCPCB Standard料金](https://jlcpcb.com/help/article/pcb-assembly-price) を参考に片面初期費25.56、版8.21、フィーダー10〜18種×1.53 USDを台数割り。1台欄は最低発注数を考慮しない理論値。モジュールは別途購入し実装済み変換基板に挿す想定。TE0714とTE0725はUSB-JTAG機能を持つ開発キットではなく書き込み器が必要。参考として[TE0790-03](https://www.trenz-electronic.de/en/XMOD-FTDI-JTAG-Adapter-AMD-compatible/TE0790-03) は58.31 USD。TE0714側は対応ヘッダもキャリア側に必要。

信号品質を優先する場合は先にJ1/J2またはJM1/JM2から最短・最長の差動対を選び、実ケーブル受端で1対、交互、32対同時の順に確認する。専用基板のシミュレーション結果はモジュールに転用しない。
