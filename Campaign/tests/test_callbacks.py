"""A distant visual clue should travel with the panel that calls back to it."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import panel_review as rounds
from scene_review import ROOT, direct, gather, index, load
from test_panel_review import mock_ink
from test_script_review import approved_fixture
from test_page_design import design_fixture


class CallbackTest(unittest.TestCase):
    def setUp(self):
        mock_ink(self)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.issue = Path(tmp.name) / "test"
        shutil.copytree(ROOT / "Examples/Gate", self.issue)
        approved_fixture(self.issue)
        self.folder = self.issue / "Scenes/gate-rat"
        self.plan = load(self.folder / "plan.json")
        self.plan["references"] = ["panels.tsv"]
        self.target = self.plan["panels"][1]
        self.key = self.target["id"]
        self.ref = "S01-001"
        path = self.issue / "panels.tsv"
        header, first, last = path.read_text().splitlines()
        earlier = first.replace("S01-115", self.ref).replace("\t3\t4\t", "\t1\t1\t")
        first = first.replace("\t3\t4\t", "\t2\t1\t")
        last = last.replace("\t3\t5\t", "\t2\t2\t")
        path.write_text(f"{header}\n{earlier}\n{first}\n{last}\n")
        for ext in ("png", "json"):
            shutil.copyfile(
                self.issue / f"Blocking/S01-115.{ext}",
                self.issue / f"Blocking/{self.ref}.{ext}",
            )
        (self.issue / "Pages").mkdir()
        for page in ("01", "02"):
            (self.issue / f"Pages/{page}.png").write_bytes(b"proof")
        self.prompt = "Does the charm stay on the same side of the hat?"
        self.link({self.ref: self.prompt})
        design_fixture(self.issue)

    def link(self, links):
        self.target["callbacks"] = links
        (self.folder / "plan.json").write_text(json.dumps(self.plan))

    def test_bad_comparisons_stop_at_direction(self):
        for refs in (
            ["A"],
            {"missing": "Check"},
            {self.key: "Check"},
            {self.ref: "todo"},
        ):
            with self.subTest(refs=refs):
                self.link(refs)
                with self.assertRaisesRegex((TypeError, ValueError), "callback"):
                    direct(self.issue, "gate-rat")
        self.plan["panels"][0]["callbacks"] = {self.key: "Later appearance"}
        self.link({})
        with self.assertRaisesRegex(ValueError, "earlier"):
            direct(self.issue, "gate-rat")

    def test_reference_staging_is_bound_to_the_later_board(self):
        self.assertIn(self.prompt, direct(self.issue, "gate-rat"))
        rows = index(self.issue)
        frames, before = gather(self.issue, self.folder, rows)
        self.assertIn(self.ref, frames[-1][2]["callbacks"])
        (self.issue / f"Blocking/{self.ref}.png").write_bytes(b"new staging")
        self.assertNotEqual(before, gather(self.issue, self.folder, rows)[1])

    def test_referenced_insert_needs_a_rough_even_in_a_different_scene(self):
        index_path = self.issue / "panels.tsv"
        index_path.write_text(
            index_path.read_text().replace("Blocking/S01-001.json", "", 1)
        )
        design_fixture(self.issue)
        rows = index(self.issue)
        with self.assertRaisesRegex(ValueError, "earlier insert"):
            gather(self.issue, self.folder, rows, moves={})
        insert = self.issue / "Scenes/earlier/plan.json"
        insert.parent.mkdir()
        insert.write_text(
            json.dumps({"panels": [{"id": self.ref, "insert": "Pages/01.png"}]})
        )
        frames, before = gather(self.issue, self.folder, rows, moves={})
        self.assertIn(self.ref, frames[-1][2]["callbacks"])
        (self.issue / "Pages/01.png").write_bytes(b"new rough")
        self.assertNotEqual(before, gather(self.issue, self.folder, rows, moves={})[1])

    def test_only_linked_rounds_follow_the_earlier_proof(self):
        def start(key):
            return rounds.run(self.issue, key, "start")

        current = start(self.key)
        self.assertEqual(current["callbacks"], {self.ref: self.prompt})
        self.assertEqual(current["frames"][self.ref]["page"], "Pages/01.png")
        self.assertEqual(len(current["frames"]), 3)
        (self.issue / "Pages/01.png").write_bytes(b"new proof")
        self.assertNotEqual(current["snapshot"], start(self.key)["snapshot"])
        self.link({})
        unlinked = start(self.key)
        self.assertNotIn(self.ref, unlinked["frames"])
        (self.issue / "Pages/01.png").write_bytes(b"other change")
        self.assertEqual(unlinked["snapshot"], start(self.key)["snapshot"])

    def test_preview_keeps_the_first_read_blind_and_deduplicates_pages(self):
        clean = self.issue / "Panels" / self.key / "clean.png"
        clean.parent.mkdir(parents=True)
        clean.write_bytes(b"clean")
        packet = rounds.run(self.issue, self.key, "start")
        html = Path(packet["preview"]).read_text()
        self.assertIn("400px", html)
        self.assertIn(f"Panels/{self.key}/clean.png", html.split("<details>")[0])
        self.assertNotIn(self.prompt, html.split("<details>")[0])
        self.assertEqual(html.count('src="../../../Pages/02.png"'), 1)
        self.assertIn('src="../../../Pages/01.png"', html)
        self.assertIn(self.prompt, html)

    def test_staging_needs_a_specific_comparison_for_each_link(self):
        packet = rounds.run(self.issue, self.key, "start")
        base = Path(packet["folder"])
        report = {
            "role": "staging",
            "snapshot": packet["snapshot"],
            "reviewer": "supervisor",
            "evidence": "Hat visible.",
            "environment": "Gate still closed.",
            "handling": {"survey": "The hat is worn and hands are out of frame.", "items": {}},
            "findings": [],
        }
        report["pose_read"] = {
            name: dict(
                ink=dict(hips="hidden", chest="hidden", head="hidden"),
                guide=dict(hips="hidden", chest="hidden", head="hidden"),
                occlusion="Only the hat is inside the fixture crop.",
                landmarks="Brim and pin are the only visible landmarks.",
                contacts="No limbs in frame.", phone="Pin still visible.",
                status="pass", evidence="The hat fills the frame.",
            )
            for name in ("Aethelgard", "Krustus")
        }
        report["image_deslop"] = dict(
            status="pass", evidence="Hat reads clearly.", edges="Continuous brim.",
            materials="Pin distinct from felt.", native="No seams.", phone="Pin still clear.",
        )
        for notes in (
            {},
            {"wrong": "Seen"},
            {self.ref: "pending"},
            {self.ref: "The charm stays beside the pin."},
        ):
            report["callbacks"] = notes
            (base / "staging.json").write_text(json.dumps(report))
            self.assertEqual(
                "staging" in rounds.assignments(packet, base),
                notes.get(self.ref) != "The charm stays beside the pin.",
            )
