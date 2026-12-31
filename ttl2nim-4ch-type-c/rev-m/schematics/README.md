# 回路図・接続表 ｜ Rev M

[全4チャンネルのピン接続表](connections.csv) ・ [部品番号と定数](../assembly/parts-M.csv) ・ [基板](../pcb/)

以下は接続表に基づく簡略図。編集用の KiCad 回路図（.kicad_sch）は未収録。電源ピンとバイパスは接続表で確認する。

## 信号系統（CH1）

~~~text
J1 IN1 ─┬─ R15 47Ω ─┬─ LP1 ── U11 pin 3   TLV3601
        │           │         U11 pin 4 ── VREF
      R11 10kΩ    C15 10pF
        │           │
       GND         GND

                       ┌──── R13 510Ω ──────────┐
                       │                        │
U11 pin 1 ─ R12 1.5kΩ ─┴─ SUM1 ─ U12 pin 4      │
                         GND ── U12 pin 3       │
                               OPA695 pin 1 ────┴─ DRV1 ─ R14 47Ω ─ J5 NIM1
~~~

| CH | 入力 → 出力 | 比較器 → アンプ |
|---|---|---|
| 1 | J1 → J5 | U11 → U12 |
| 2 | J2 → J6 | U21 → U22 |
| 3 | J3 → J7 | U31 → U32 |
| 4 | J4 → J8 | U41 → U42 |

## 電源系統

~~~text
J9 VBUS ── R5 ∥ R9 ── VUSB ──┬── R6 ── VCMP ── R3 20kΩ ── VREF
                             ├── R7 ── VAMP
                             └── U1 LM2776 ── VRAW ── R8 ── VNEG
~~~

R5〜R9は各1 Ω。VUSB、VCMP、VAMP、VNEGにそれぞれC1、C5、C6、C7を対地接続。VREFはR4（10 kΩ）とC4（100 nF）で接地する。各チャンネルにもバイパスがある。USB-CのCC1・CC2はそれぞれ5.1 kΩでプルダウン。

[設計一覧](../)
