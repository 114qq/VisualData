import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

from validate_independent_review_set import validate_review_set

TARGET = "a" * 40
AUTHOR = "implementer"


def package():
    return {
        "schema_version": "1.0",
        "task_id": "P02.6.9",
        "target_commit": TARGET,
        "author_id": AUTHOR,
        "status": "awaiting_review",
        "reviews": [],
    }


def review(reviewer, provider, session, path, digest, **overrides):
    item = {
        "reviewer_id": reviewer, "provider": provider, "model": "model-x",
        "model_version": "unknown", "session_id": session,
        "reviewed_commit": TARGET, "clean_checkout": True, "fresh_context": True,
        "no_shared_conclusions": True, "verdict": "approve",
        "report_path": path, "report_sha256": digest,
    }
    item.update(overrides)
    return item


class IndependentReviewSetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        schema_path = Path(__file__).with_name("independent-review-set.schema.json")
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "research" / "reviews").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def add_report(self, name, body):
        path = self.root / "research" / "reviews" / name
        path.write_text(body, encoding="utf-8")
        return f"research/reviews/{name}", hashlib.sha256(path.read_bytes()).hexdigest()

    def validate(self, value):
        return validate_review_set(value, self.schema, self.root)

    def test_empty_package_is_valid_but_awaiting_review(self):
        result = self.validate(package())
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["status"], "awaiting_review")
        self.assertEqual(result["independent_reviewers"], 0)

    def test_two_distinct_providers_and_reviewers_complete_set(self):
        p = package()
        p["status"] = "reviewed"
        path1, hash1 = self.add_report("one.md", "independent report one")
        path2, hash2 = self.add_report("two.md", "independent report two")
        p["reviews"] = [
            review("agent-one", "provider-one", "session-one", path1, hash1),
            review("agent-two", "provider-two", "session-two", path2, hash2),
        ]
        result = self.validate(p)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["independent_reviewers"], 2)
        self.assertEqual(result["provider_count"], 2)

    def test_reviewed_requires_two_reviewers(self):
        p = package()
        p["status"] = "reviewed"
        path, digest = self.add_report("one.md", "report")
        p["reviews"] = [review("agent-one", "provider-one", "s1", path, digest)]
        self.assertFalse(self.validate(p)["ok"])

    def test_reviewed_requires_two_providers(self):
        p = package()
        p["status"] = "reviewed"
        a, ah = self.add_report("a.md", "a")
        b, bh = self.add_report("b.md", "b")
        p["reviews"] = [
            review("agent-a", "same-provider", "s1", a, ah),
            review("agent-b", "same-provider", "s2", b, bh),
        ]
        self.assertTrue(any("two providers" in e for e in self.validate(p)["errors"]))

    def test_duplicate_reviewer_is_rejected(self):
        p = package()
        a, ah = self.add_report("a.md", "a")
        b, bh = self.add_report("b.md", "b")
        p["reviews"] = [
            review("agent-a", "p1", "s1", a, ah),
            review("agent-a", "p2", "s2", b, bh),
        ]
        self.assertTrue(any("duplicate reviewer_id" in e for e in self.validate(p)["errors"]))

    def test_author_cannot_review_own_work(self):
        p = package()
        path, digest = self.add_report("a.md", "a")
        p["reviews"] = [review(AUTHOR, "p1", "s1", path, digest)]
        self.assertTrue(any("author cannot review" in e for e in self.validate(p)["errors"]))

    def test_commit_mismatch_is_rejected(self):
        p = package()
        path, digest = self.add_report("a.md", "a")
        p["reviews"] = [review("agent-a", "p1", "s1", path, digest, reviewed_commit="b" * 40)]
        self.assertTrue(any("does not match target_commit" in e for e in self.validate(p)["errors"]))

    def test_report_hash_mismatch_is_rejected(self):
        p = package()
        path, _ = self.add_report("a.md", "real report")
        p["reviews"] = [review("agent-a", "p1", "s1", path, "0" * 64)]
        self.assertTrue(any("does not match artifact bytes" in e for e in self.validate(p)["errors"]))

    def test_unsafe_report_path_is_rejected(self):
        p = package()
        p["reviews"] = [review("agent-a", "p1", "s1", "../outside.md", "0" * 64)]
        self.assertTrue(any("unsafe report_path" in e for e in self.validate(p)["errors"]))

    def test_symlink_escape_is_rejected(self):
        outside = self.root.parent / "outside-review.md"
        outside.write_text("outside", encoding="utf-8")
        link = self.root / "research" / "reviews" / "escape.md"
        link.symlink_to(outside)
        p = package()
        p["reviews"] = [review(
            "agent-a", "p1", "s1", "research/reviews/escape.md",
            hashlib.sha256(outside.read_bytes()).hexdigest()
        )]
        self.assertTrue(any("resolves outside" in e for e in self.validate(p)["errors"]))

    def test_shared_context_is_not_independent(self):
        p = package()
        path, digest = self.add_report("a.md", "a")
        p["reviews"] = [review("agent-a", "p1", "s1", path, digest, no_shared_conclusions=False)]
        self.assertTrue(any("must not share conclusions" in e for e in self.validate(p)["errors"]))

    def test_report_must_be_from_clean_checkout_and_fresh_context(self):
        p = package()
        path, digest = self.add_report("a.md", "a")
        p["reviews"] = [review("agent-a", "p1", "s1", path, digest, clean_checkout=False)]
        self.assertTrue(any("clean_checkout=true" in e for e in self.validate(p)["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
