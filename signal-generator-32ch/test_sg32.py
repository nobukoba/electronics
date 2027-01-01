import unittest
from unittest.mock import Mock
import sg32 as s


class TestSG32(unittest.TestCase):
    def test_gap(self):
        link = Mock()
        link.read_until.side_effect = [b"SG32/1\n", b"OK\n", b"GAP 2\n"]
        s.set_gap(link, 2)
        self.assertEqual([a.args[0] for a in link.write.call_args_list], [b"ID?\n", b"GAP 2\n", b"GAP?\n"])
        with self.assertRaises(ValueError):
            s.set_gap(link, 0)

    def test_each(self):
        for ch in range(32):
            bit = s.selection([str(ch)])
            self.assertEqual(bit, 1 << ch)
            self.assertEqual(s.change(s.ALL, "off", bit), s.ALL ^ bit)
            self.assertEqual(s.change(s.ALL, "only", bit), bit)

    def test_ranges(self):
        self.assertEqual(s.selection(["0-3", "2", "31"]), 0x8000000F)
        self.assertEqual(s.selection(["all"]), s.ALL)
        for bad in ["32", "-1", "7-2", "0-32", "3.5"]:
            with self.assertRaises(ValueError):
                s.selection([bad])

    def test_serial(self):
        link = Mock()
        link.read_until.side_effect = [b"SG32/1\n", b"MASK 00000004\n", b"OK\n", b"MASK 80000004\r\n"]
        self.assertEqual(s.control(link, "on", 1 << 31), 0x80000004)
        self.assertEqual([c.args[0] for c in link.write.call_args_list],
                         [b"ID?\n", b"MASK?\n", b"ON 80000000\n", b"MASK?\n"])

    def test_errors(self):
        for replies in [[b""], [b"OTHER\n"], [b"SG32/1\n", b"MASK 00000001\n", b"OK\n", b"MASK 00000001\n"]]:
            link = Mock()
            link.read_until.side_effect = replies
            with self.assertRaises(ValueError):
                s.control(link, "off", 1)
            if len(replies) == 1:
                link.write.assert_called_once_with(b"ID?\n")


if __name__ == "__main__":
    unittest.main()

