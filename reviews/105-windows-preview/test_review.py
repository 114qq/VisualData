"""Small negative controls for the read-only package review helpers."""
from io import BytesIO
import unittest
from zipfile import ZipFile

from binary_map import category, check_register
from compare import SCRIPTS, check_metadata, entries
from delivery import check_guide, pck


class ReviewTests(unittest.TestCase):
    def records(self):
        return [[s, "sha256=" + "A" * 43, "108355"] for s in sorted(SCRIPTS)] + [
            ["numpy/version.py", "sha256=" + "B" * 43, "100"]
        ]

    def updated(self):
        rows = self.records()
        for row in rows[:2]:
            row[1] = "sha256=" + "C" * 43
        return rows

    def test_only_two_install_script_hashes(self):
        self.assertEqual(set(check_metadata(self.records(), self.updated())), SCRIPTS)
        for index, field, value in [(2, 1, "sha256=" + "C" * 43), (1, 2, "12"),
                                    (0, 0, "renamed"), (0, 1, "md5=bad")]:
            with self.subTest(index=index, field=field):
                after = self.updated()
                after[index][field] = value
                with self.assertRaises(ValueError):
                    check_metadata(self.records(), after)

    def test_no_unexpected_records(self):
        with self.assertRaises(ValueError):
            check_metadata(self.records(), self.updated()[:-1])
        with self.assertRaises(ValueError):
            check_metadata(self.records(), self.updated()[::-1])
        with self.assertRaises(ValueError):
            check_metadata(self.records(), self.records())

    def test_duplicate_windows_file_names(self):
        with ZipFile(BytesIO(), "w") as archive:
            archive.writestr("a/Path", b"a")
            archive.writestr("A/path", b"b")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                entries(archive)

    def test_unknown_pack(self):
        with self.assertRaises(ValueError):
            pck(b"not a PCK")

    def test_stale_guide_button_even_when_visible_id_is_correct(self):
        root = "https://github.com/114qq/VisualData"
        run = f'href="{root}/actions/runs/7"'
        packages = {}
        html = ""
        for index, name in enumerate(("windows", "web")):
            info = dict(id=index, source="build", run=7, expires=f"date{index}", sha256=f"digest{index}")
            packages[name] = info
            html += (f'<a {run} data-artifact="{index}" data-expires="date{index}">Download</a>'
                     f'<a {run}>Artifact {index}</a><a href="{root}/commit/build">build</a>digest{index}')
        check_guide(html, packages)
        for old, new in [('data-artifact="0"', 'data-artifact="9"'), ("date0", "date1"),
                         ("/runs/7", "/runs/6"), ("/commit/build", "/commit/old"), ("digest0", "digest1")]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check_guide(html.replace(old, new, 1), packages)

    def test_unknown_binaries_do_not_fall_back_to_assets(self):
        for suffix in (".EXE", ".dll", ".wasm", ".pyd", ".lib"):
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, "Unknown binary"):
                category("Web/new" + suffix, {}, {})

    def test_register_requires_exactly_one_owner_row_per_group(self):
        row = dict(group="engine", observed_input_and_build="input",
                   license_or_notice_to_verify="notice", unresolved_provenance_and_obligation="gap",
                   required_supplier="builder")
        check_register([row], {"engine"})
        for rows in ([], [row, row], [dict(row, group="other")], [dict(row, required_supplier=" ")],
                     [dict(row, license_or_notice_to_verify=None)], [{"group": "engine"}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                check_register(rows, {"engine"})


if __name__ == "__main__":
    unittest.main()
