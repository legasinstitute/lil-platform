import os
import shutil
import struct
import tempfile
import unittest
from pathlib import Path

from lilcheck import cc_checks, cc_lab, pcapng, soc_lab


def blocks(b):
    out, i = [], 0
    while i < len(b):
        t, ln = struct.unpack_from("<II", b, i)
        assert struct.unpack_from("<I", b, i + ln - 4)[0] == ln
        out.append(t)
        i += ln
    return out


class Pcap(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def test_structure_and_determinism(self):
        b, key = pcapng.kfl_visit()
        bl = blocks(b)
        self.assertEqual(bl[:2], [0x0A0D0D0A, 1])
        self.assertEqual(bl.count(6), len(bl) - 2)
        self.assertEqual(b, pcapng.kfl_visit()[0])
        self.assertLess(key["dns_query"], key["http_get"])
        self.assertLess(key["http_301"], key["client_hello"])
        hb, hk = pcapng.hr_laptop()
        self.assertGreaterEqual(blocks(hb).count(6), 48000)
        self.assertLess(len(hb), 20 * 1024 * 1024)

    def test_cc_w04_m3(self):
        cc_lab.seed_w04()
        _, k = pcapng.kfl_visit()
        base = cc_lab.week(4)
        (base / "http-notes.md").write_text("notes")
        (base / "pcap-notes.md").write_text(
            f"DNS query frame {k['dns_query']}\nDNS answer frame {k['dns_answer']}\nSYN frame {k['syn_80']}\n"
            f"HTTP GET frame {k['http_get']}\n301 redirect frame {k['http_301']}\nClient Hello frame {k['client_hello']} SNI www.kfl.example\n")
        self.assertTrue(cc_checks.w04_m3().passed, cc_checks.w04_m3().render())
        (base / "pcap-notes.md").write_text("DNS query frame 99\n")
        self.assertFalse(cc_checks.w04_m3().passed)

    def test_soc_s2_m2(self):
        soc_lab.seed_s2()
        _, hk = pcapng.hr_laptop()
        _, bk = pcapng.branch_login()
        hashes = "\n".join(pcapng.sha256(f()[0]) for f in (pcapng.hr_laptop, pcapng.branch_login, pcapng.printer))
        notes = (f"SNI updates.cloudsync-cdn.example to 198.51.100.199\nGET /stage2/cfg.bin Microsoft BITS frame {hk['http_get']}\n"
                 f"cfg.bin sha256 {pcapng.sha256(pcapng.HR_OBJECT)}\nFTP USER depot-upload frame {bk['ftp_user']}\nFTP PASS sent in clear frame {bk['ftp_pass']}\n"
                 f"HTTP Basic camera-admin frame {bk['http_basic']}\nprinter talks to 203.0.113.40:9100\n{hashes}\n")
        p = soc_lab.soc("S2", "m2", "notes.md")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(notes)
        self.assertTrue(soc_lab.s2_m2().passed, soc_lab.s2_m2().render())
        p.write_text(notes + "password was SAMPLE-not-real\n")
        self.assertFalse(soc_lab.s2_m2().passed)


if __name__ == "__main__":
    unittest.main()
