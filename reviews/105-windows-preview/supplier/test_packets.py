"""Negative controls for #112. Never edit the original ledger or contact suppliers."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

from packets import HERE, assemble, load, write


class Packets(TestCase):
    def setUp(self):
        self.args = load(HERE.parent)
        self.groups, _, self.rows, *_ = self.args

    def test_plugin_present_only_in_106(self):
        docs = assemble(*self.args)
        self.assertEqual([item["pr"] for item in docs["P03"]["items"]], [106])
        self.assertEqual(sum(len(p["items"]) for p in docs.values()), 463)
        self.assertEqual({p["status"] for p in docs.values()}, {"BLOCKED"})

    def test_no_overwrite(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                write(assemble(*self.args), Path(tmp))

    def test_no_status_upgrade(self):
        self.rows[0]["status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "status"):
            assemble(*self.args)

    def test_no_dropped_path(self):
        self.rows[0]["sha256_116"] = "ABSENT"
        with self.assertRaisesRegex(ValueError, "absence"):
            assemble(*self.args)

    def test_no_duplicate_group(self):
        self.groups[1]["id"] = self.groups[0]["id"]
        with self.assertRaisesRegex(ValueError, "Group IDs"):
            assemble(*self.args)

    def test_no_unassigned_question(self):
        self.groups[2]["reviewer_question"] = " "
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            assemble(*self.args)


if __name__ == "__main__":
    main(verbosity=2)
