"""Generate an offline AMANEQ test plan. No USB traffic."""
import argparse
import csv
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ch", type=int, choices=range(32), help="default: scan all")
    parser.add_argument("--width", type=int, default=10, help="high time in ns")
    parser.add_argument("--period", type=int, default=10000, help="burst period in ns")
    parser.add_argument("--count", type=int, default=1000, help="bursts per setting")
    parser.add_argument("--delta", type=int, nargs=2, metavar=("FIRST", "LAST"),
                        help="inclusive rising-edge separation sweep in ns")
    a = parser.parse_args()
    if min(a.width, a.count) < 1 or a.period <= a.width:
        parser.error("require count >= 1 and period > width >= 1")
    if a.delta:
        first, last = a.delta
        lo, hi = sorted(a.delta)
        step = 1 if first <= last else -1
        if not a.width < lo <= hi < a.period - a.width:
            parser.error("require both endpoints strictly between width and period - width")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("ch mask width_ns delta_ns low_between_ns period_ns bursts sent_pulses".split())
    for ch in range(32) if a.ch is None else [a.ch]:
        for d in range(first, last + step, step) if a.delta else [None]:
            writer.writerow([ch, f"0x{1<<ch:08X}", a.width, d,
                             d-a.width if d else None, a.period, a.count,
                             a.count * (2 if d else 1)])


if __name__ == "__main__":
    main()
