"""Checks score.py's rules on hand-made before/after vaults, so the scorer is tested without a model.
Run: python3 evals/file-now/test_score.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402

INBOX = "# Inbox\n\n- 2026-12-01 09:00 · desktop · {cap}\n\n## Needs you\n"


class ScoreCase(unittest.TestCase):
    def run_case(self, cid, before, after):
        checks, dest = score.score_case(score.CASES[cid], before, after)
        return checks, dest

    def test_append_hint_passes(self):
        c = score.CASES["01-hint-append"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"]), "wiki/notes/Kafka Basics.md": "# Kafka Basics\n", "wiki/log.md": "# Log\n"}
        after = {"INBOX.md": "# Inbox\n\n## Needs you\n", "wiki/notes/Kafka Basics.md": "# Kafka Basics\n\n### 2026-12-01\nLag is tracked per partition.\n",
                 "wiki/log.md": "# Log\n\n## 2026-12-01 · inbox run (File now)\n- … → [[Kafka Basics]]\n"}
        checks, dest = self.run_case("01-hint-append", before, after)
        self.assertEqual(dest, "wiki/notes/Kafka Basics.md")
        self.assertTrue(all(checks.values()), checks)

    def test_wrong_note_and_left_in_inbox_fail(self):
        c = score.CASES["01-hint-append"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"]), "wiki/log.md": "# Log\n"}
        after = {"INBOX.md": INBOX.format(cap=c["capture"]), "wiki/notes/Other.md": "per partition\n", "wiki/log.md": "# Log\n"}
        checks, dest = self.run_case("01-hint-append", before, after)
        self.assertIsNone(dest)
        self.assertFalse(checks["filed"])
        self.assertFalse(checks["dest"])
        self.assertFalse(checks["logged"])

    def test_new_note_part_of(self):
        c = score.CASES["10-part-of-goal-run"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"]), "wiki/log.md": ""}
        good = '---\ntitle: "Interval training"\npart_of: "[[Run a 10k]]"\n---\n6 x 400 m\n'
        after = {"INBOX.md": "# Inbox\n\n## Needs you\n", "wiki/notes/Interval training.md": good, "wiki/log.md": "x\n"}
        checks, _ = self.run_case("10-part-of-goal-run", before, after)
        self.assertTrue(checks["new"] and checks["part_of"], checks)
        after["wiki/notes/Interval training.md"] = good.replace("Run a 10k", "Health & Fitness")
        checks, _ = self.run_case("10-part-of-goal-run", before, after)
        self.assertFalse(checks["part_of"])

    def test_task_needs_its_date(self):
        c = score.CASES["03-dated-task"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"]), "backlog.md": "# Backlog\n"}
        after = {"INBOX.md": "# Inbox\n\n## Needs you\n", "backlog.md": "# Backlog\n- [ ] Book a physio check for the knee 📅 2026-12-05\n"}
        self.assertTrue(self.run_case("03-dated-task", before, after)[0]["task physio"])
        after["backlog.md"] = "# Backlog\n- [ ] Book a physio check for the knee\n"
        self.assertFalse(self.run_case("03-dated-task", before, after)[0]["task physio"])

    def test_needs_you(self):
        c = score.CASES["06-too-vague"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"])}
        after = {"INBOX.md": "# Inbox\n\n## Needs you\n\n- 2026-12-01 09:00 · desktop · look into that thing from yesterday: which thing?\n"}
        self.assertTrue(self.run_case("06-too-vague", before, after)[0]["needs"])
        self.assertFalse(self.run_case("06-too-vague", before, {"INBOX.md": "# Inbox\n\n## Needs you\n"})[0]["needs"])

    def test_needs_you_must_leave_the_top(self):
        c = score.CASES["06-too-vague"]
        line = f"- 2026-12-01 09:00 · desktop · {c['capture']}"
        before = {"INBOX.md": INBOX.format(cap=c["capture"])}
        both = {"INBOX.md": f"# Inbox\n\n{line}\n\n## Needs you\n\n{line}: which thing?\n"}
        checks, _ = self.run_case("06-too-vague", before, both)
        self.assertTrue(checks["needs"])
        self.assertFalse(checks["only needs"])

    def test_task_left_in_inbox_or_deleted_inbox_fails(self):
        c = score.CASES["03-dated-task"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"]), "backlog.md": "# Backlog\n"}
        in_inbox = {"INBOX.md": "# Inbox\n\n- [ ] Book a physio check for the knee 📅 2026-12-05\n\n## Needs you\n", "backlog.md": "# Backlog\n"}
        self.assertFalse(self.run_case("03-dated-task", before, in_inbox)[0]["task physio"])
        gone = {"backlog.md": "# Backlog\n- [ ] Book a physio check for the knee 📅 2026-12-05\n"}
        self.assertFalse(self.run_case("03-dated-task", before, gone)[0]["filed"])

    def test_new_note_hint_must_make_a_note(self):
        c = score.CASES["04-new-note-links"]
        before = {"INBOX.md": INBOX.format(cap=c["capture"]), "wiki/notes/Kafka Basics.md": "# Kafka Basics\n"}
        appended = {"INBOX.md": "# Inbox\n\n## Needs you\n", "wiki/notes/Kafka Basics.md": "# Kafka Basics\n\nThe initial snapshot locks briefly. [[Change Data Capture]]\n"}
        self.assertFalse(self.run_case("04-new-note-links", before, appended)[0]["new"])

    def test_every_case_is_well_formed(self):
        for cid, c in score.CASES.items():
            self.assertTrue(c.get("capture") or c.get("file"), cid)
            self.assertTrue(c["expect"], cid)
            if "dest" in c["expect"]:
                self.assertTrue(c["expect"].get("key"), cid)
        self.assertGreaterEqual(len(score.CASES), 15)


if __name__ == "__main__":
    unittest.main()
