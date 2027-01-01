"""SG32 channel selection. Simulation by default, explicit --port for hardware."""
import argparse
import re
from pathlib import Path

ALL = 0xFFFFFFFF


def selection(items):
    mask = 0
    for item in items:
        if item == "all":
            mask = ALL
            continue
        if not re.fullmatch(r"[0-9]{1,2}(-[0-9]{1,2})?", item):
            raise ValueError("use channels 0-31, ranges like 4-7, or all")
        ends = list(map(int, item.split("-")))
        if not ends[0] <= ends[-1] <= 31:
            raise ValueError("require 0 <= first <= last <= 31")
        for ch in range(ends[0], ends[-1] + 1):
            mask |= 1 << ch
    return mask


def change(current, action, bits):
    return {"on": current | bits, "off": current & ~bits,
            "only": bits, "status": current}[action]


def exchange(link, request):
    link.write((request + "\n").encode("ascii"))
    reply = link.read_until(b"\n", 64)
    if not reply.endswith(b"\n"):
        raise ValueError("missing complete reply; check status before retrying")
    return reply.decode("ascii").rstrip("\r\n")


def read_mask(link):
    reply = exchange(link, "MASK?")
    if not re.fullmatch(r"MASK [0-9A-Fa-f]{8}", reply):
        raise ValueError("invalid mask reply")
    return int(reply[5:], 16)


def control(link, action, bits):
    if exchange(link, "ID?") != "SG32/1":
        raise ValueError("device did not identify as SG32/1")
    before = read_mask(link)
    expected = change(before, action, bits)
    if action != "status":
        if exchange(link, f"{action.upper()} {bits:08X}") != "OK":
            raise ValueError("command not acknowledged; check status")
        if read_mask(link) != expected:
            raise ValueError("mask readback mismatch; check status")
    return expected


def set_gap(link, ns):
    if ns not in (1, 2):
        raise ValueError("gap must be 1 or 2 ns")
    if exchange(link, "ID?") != "SG32/1":
        raise ValueError("unexpected device")
    if exchange(link, f"GAP {ns}") != "OK" or exchange(link, "GAP?") != f"GAP {ns}":
        raise ValueError("gap not confirmed")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["on", "off", "only", "status", "gap"])
    p.add_argument("channels", nargs="*")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--port", help="USB serial port, requires pyserial")
    mode.add_argument("--state", type=Path, help="simulation state file")
    args = p.parse_args()
    if bool(args.channels) == (args.action == "status"):
        p.error("status takes no channels; other commands require channels")
    try:
        if args.action == "gap":
            if not args.port or args.channels not in (["1"], ["2"]):
                p.error("gap requires 1 or 2 and --port")
            import serial
            with serial.Serial(args.port, 115200, timeout=2, write_timeout=2) as link:
                set_gap(link, int(args.channels[0]))
            print(f"[{args.port}] gap={args.channels[0]} ns")
            return
        bits = selection(args.channels)
        if args.port:
            import serial
            with serial.Serial(args.port, 115200, timeout=2, write_timeout=2) as link:
                mask = control(link, args.action, bits)
        else:
            path = args.state or Path(__file__).with_name(".sg32-sim")
            raw = path.read_text(encoding="ascii").strip() if path.exists() else "00000000"
            if not re.fullmatch(r"[0-9A-Fa-f]{8}", raw):
                raise ValueError("invalid simulation state")
            mask = change(int(raw, 16), args.action, bits)
            if args.action != "status":
                path.write_text(f"{mask:08X}\n", encoding="ascii")
    except (ImportError, OSError, ValueError) as exc:
        p.error(str(exc))
    active = " ".join(str(i) for i in range(32) if mask & (1 << i))
    print(f"[{args.port or 'SIM'}] mask=0x{mask:08X} ON={active or 'none'}")


if __name__ == "__main__":
    main()

