# SG32　内部観測と電源投入時の自動起動

Rev Aに[FT2232HL](https://jlcpcb.com/partdetail/FT2232HL-REEL/C27882)を搭載する設計を反映。信号線を配線済み。電源配線済み。電源品質の検証は未完了。通電・実機検証前。

## 構成案

USB-CからFT2232HのAをJTAG、BをUARTへ接続する。FTDI用EEPROMはAMDの[program_ftdi](https://docs.amd.com/r/2024.1-English/ug908-vivado-programming-debugging/Programming-FTDI-Devices-for-Vivado-Hardware-Manager-Support)で初期設定する。3.3 Vから2.5 Vへの方向固定レベル変換、USB高速配線、JTAGの外部接続と競合しない出力イネーブル、電源投入順を設計する。FPGAは外部5 V、USB系はVBUSからU10で3.3 Vを生成。GNDは共通。U8はFTDIからFPGAへ4本、U9は逆方向2本。[93LC56BT-I/SN](https://jlcpcb.com/partdetail/MicrochipTech-93LC56BT_ISN/C6164)は16 bit幅のMicrowire EEPROM。FTDIの初期設定にのみ使う。

外部プローブ使用時はUSBを抜き、U8/U9が高インピーダンスであることを確認する。R32を開放するとR33によりUSB側バッファを無効化する設計。PWREN_BはUSB列挙時に有効となり、JTAGツールの使用中だけ有効という意味ではない。ADBUS4〜7は未接続。AMD参照回路の制御信号、EEPROMへの書込対応、Channel BのVCP、USB給電の突入やサスペンド時電流、TCKの分岐と12 MHz水晶の引き回しは製造前に要検証。

FPGAの回路データは別のSPI NORへ保存。M[2:0]=001でMaster SPI起動。U3を[MX25V8035FM1I](https://item.szlcsc.com/163932.html)に変更。2.5 V、150 mil SOP、C152592。JLCPCB実装在庫は未確認。[AMD対応表](https://docs.amd.com/r/en-US/ug908-vivado-programming-debugging/Spartan-7-Configuration-Memory-Devices)にあるMX25V8035Fの型番を指定する。[UG470 p.10](https://docs.amd.com/api/khub/documents/FOs3lXmlcWxBhTIFxVKyGA/content#page=10)で7S6と7S15はともに4,310,752 bit、最小8 Mbit。単一イメージ用。実装前の調達品番、JEDEC ID（C2 23 14）、Vivado版の対応は要確認。UART設定は保持対象外。起動時armは外部プルダウンでOFFを想定。

## 検証手順案

spartan7内で実行。Vivado ML Standard 2025.2で両型番のTclを実行済み。実装品に合わせて両方の型番を統一する。

XC7S6用 と XC7S15用 に各々 sg32.bit、sg32.ltx、sg32.mcs を生成。MX25V8035Fは get_cfgmem_parts に存在する。SPI x1用MCSは各538,844バイト分をアドレス0から連続して格納し、各レコードのチェックサムと8 Mbit以内の収容を確認。実機への書き込みは未実施。

~~~powershell
vivado -mode batch -source implement.tcl -tclargs ila xc7s15ftgb196-2
# work/ila-xc7s15ftgb196-2 のDRC・タイミング・資源使用率を確認後
vivado -mode batch -source boot.tcl -tclargs xc7s15ftgb196-2
~~~

1. Hardware Managerで対象FPGAを確認。最初はsg32.bitと同時生成したsg32.ltxで揮発試験。ILAは125 MHzで1024サンプル、8.192 µs。probe0の45はリセット、44は同期後のgap2要求、43〜40はフレーム位相、39〜8は適用中のマスク、7〜0はマスク前の共通データでbit0が先頭。端子波形の品質は別に測る。[UART制御を統合済み](fit.md)。設定はリセットで端子値に戻る。
2. 実装したメモリがVivadoのget_cfgmem_partsに含まれると確認後、Add Configuration Memory Deviceで現物と同じ型番を選ぶ。sg32.mcsを消去・書き込み・照合する。既存内容は上書きされる。boot.tcl自体はファイル出力だけ行う。
3. USBと外部電源を外し、5 Vのみで再起動してDONEと出力停止を確認。再接続後、対応するltxを指定し、再書き込みなしでトリガ観測する。ltxはPC側にbit・mcsとセットで保存する。



## 初回生成物の識別

[生成物のSHA256](firmware.sha256)を記録した。work配下のVivado生成物はローカルに保持する。再生成時は日時などでハッシュが変わり得る。RTL、XDC、型番、ツール版も照合する。
