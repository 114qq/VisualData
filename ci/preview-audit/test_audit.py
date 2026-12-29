"""Small negative controls. No owner artifacts or network required."""
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from audit import GODOT, MS_SIGNER, verify_engines, verify_signatures
from engines import parse
from references import TEMPLATES, sha, verify


def fixture():
    out = BytesIO()
    sums = {"Windows/VDCodePrompt.exe": sha(b"gui"), "Windows/VDCodePrompt.console.exe": sha(b"console")}
    with ZipFile(out, "w") as z:
        for suffix in (".js", ".wasm", ".audio.worklet.js", ".audio.position.worklet.js"):
            z.writestr("godot" + suffix, suffix.encode())
            sums["Web/index" + suffix] = sha(suffix.encode())
    data = dict(zip(TEMPLATES, (b"gui", b"console", out.getvalue()), strict=True))
    observations = {}
    for target in ("Windows", "Web"):
        sums[target + "/GODOT-NOTICES.txt"] = sha(b"notice")
        observations[target] = dict(os=target, release=True, template=True,
                                    revision=GODOT, sha256=sha(b"notice"))
    return sums, data, observations


class ProvenanceTests(unittest.TestCase):
    def test_same_size_wrong_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "example"
            f.write_bytes(b"123")
            verify(f, sha(b"123"), 3)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify(f, sha(b"124"), 3)
            with self.assertRaisesRegex(ValueError, "Size"):
                verify(f, sha(b"123"), 2)

    def test_each_release_file_is_bound(self):
        sums, data, observed = fixture()
        self.assertEqual(len(verify_engines(sums, data, observed)), 6)
        for key in sums:
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_engines({**sums, key: sha(b"other")}, data, observed)

    def test_only_actual_target_release_counts(self):
        for key, bad in (("os", "Windows"), ("template", False), ("release", False), ("revision", "")):
            sums, data, observed = fixture()
            observed["Web"][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_engines(sums, data, observed)

    def test_reject_missing_or_duplicate_report(self):
        for n in (0, 2):
            with self.assertRaises(ValueError):
                parse(["VDCODE_NOTICE {}"] * n)

    def test_signed_file_set_bytes_and_publisher(self):
        items = [dict(file=f"test-{n}.dll", status="Valid", signer=MS_SIGNER, sha256=sha(str(n).encode()))
                 for n in range(44)]
        sums = {"Windows/codec/_internal/" + it["file"]: it["sha256"] for it in items}
        self.assertEqual(len(verify_signatures(items, sums)), 44)
        for change in (dict(status="NotSigned"), dict(file="test-1.dll"),
                       dict(signer="Other"), dict(sha256=sha(b"wrong"))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_signatures([{**items[0], **change}, *items[1:]], sums)


if __name__ == "__main__":
    unittest.main()
