"""Check review handoffs on a changed pose and on Wulfric’s iris color."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import panel_review as rounds
from series import review_rules
from continuity_review import prepare
from scene_review import create, load


def mock_ink(test):
    stub = patch(
        "panel_review.proof_state.ink",
        return_value={
            "brief": {"panel": "fixture", "visible": {}},
            "handling": {"survey": "Empty street", "items": {}},
            "census": {"reader": "independent census", "observed": {}, "uncertain": []},
        },
    )
    stub.start()
    test.addCleanup(stub.stop)


def write_reports(issue, key, observations, issues=None):
    packet = rounds.run(issue, key, "start")
    base = Path(packet["folder"])
    for role in packet["assignments"]:
        report = {
            "snapshot": packet["snapshot"],
            "role": role,
            "requested_model": "test-" + packet["assignments"][role]["family"],
            "effort": "medium",
            "reviewer": "reader-" + role,
            "evidence": "The street is empty under the lamp.",
            "findings": (issues or {}).get(role, []),
        }
        if role == "director":
            report.update(
                first_read="The gate draws the eye.",
                rhythm="Stillness before the knock.",
                page_read="The gate is still clear on the phone page.",
                performance={},
            )
        if role == "staging":
            report["characters"] = {}
            report["handling"] = {"survey": "No figures at the gate.", "items": {}}
            report["environment"] = "The gate remains closed."
        if role == "identity":
            report["identity"] = observations
            for field in ("face_likeness", "hair_makeup", "wardrobe"):
                report[field] = {
                    actor: dict(status="pass", reference="Portrait under the hat",
                                evidence="Tight iris crop hides the rest.")
                    for actor in packet["art_cast"]
                }
            for actor in {"Wulfric", "Krustus"}.intersection(packet["art_cast"]):
                report["wardrobe"][actor].update(
                    hat_state="Portrait default carried from the gate.",
                    brim_to_brow="Iris crop excludes the brow.",
                    brim_to_ear="Both ears outside frame.",
                )
            if "Wulfric" in packet["art_cast"]:
                report["wardrobe"]["Wulfric"].update(
                    capelet_drape="Iris crop excludes the shoulder.",
                    capelet_phone="Only the eye appears on the phone page.",
                )
        if role in packet["art_reviews"] and role != "identity":
            report["image_deslop"] = dict(
                status="pass", evidence="Lamp stands clear of gate.",
                edges="Iron outline continues past lamp.", materials="Grain stops at hinge.",
                native="No seam around hinge.", phone="Gate reads against street."
            )
        create(base / f"{role}.json", report)
    return base


def verdict(issue, key, decisions=None):
    path = Path(rounds.run(issue, key, "judge")["ballot"])
    data = load(path)
    data.update(
        judge="independent",
        requested_model="test-sol",
        effort="medium",
        reason="Checked the shot and neighbors.",
        decisions=decisions or {},
    )
    path.write_text(json.dumps(data))
    return path


class RoundTest(unittest.TestCase):
    def setUp(self):
        mock_ink(self)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.issue = Path(tmp.name)
        (self.issue / "panels.tsv").write_text(
            "panel_id\tpage\tshot_file\tidentity_cast\n"
            "S02-001\t1\ta.json\t\nS02-002\t2\t\tnone\n"
        )
        self.key = "S02-002"
        (self.issue / "Pages").mkdir()
        for n in ("01", "02"):
            (self.issue / f"Pages/{n}.png").write_bytes(b"proof")
        create(self.issue / "a.json", {"cast": {"Ru": {"position": [0, 0, 0]}}})
        (self.issue / "a.png").write_bytes(b"shot")
        prepare(self.issue)

    def run_action(self, action):
        return rounds.run(self.issue, self.key, action)

    def test_unrigged_extras_are_reviewed(self):
        self.assertEqual(review_rules.art_cast({"appearance_cast": "Tobin, Ru"}, {"Ru": {}}),
                         ["Ru", "Tobin"])

    def test_each_department_is_required_before_judgment(self):
        base = write_reports(self.issue, self.key, {})
        for role, field in (("identity", "face_likeness"), ("identity", "hair_makeup"), ("identity", "wardrobe"),
                            ("staging", "image_deslop")):
            path = base / f"{role}.json"
            original = path.read_text()
            report = load(path)
            del report[field]
            path.write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, field):
                self.run_action("judge")
            path.write_text(original)
        self.assertIn("$image-deslop", review_rules.art_tasks({"direction": {}})["director"])

    def test_hat_evidence_follows_the_last_action(self):
        for actor, state, brow, ear in (
            ("Krustus", "Held inverted since the rat emerged.",
             "Bare brow, hat in hand.", "Both ears clear of the held brim."),
            ("Wulfric", "Still tipped back after his salute.",
             "Forehead exposed.", "Rear edge close above ear."),
        ):
            note = dict(status="pass", reference="Previous cut", evidence=state,
                        hat_state=state, brim_to_brow=brow, brim_to_ear=ear)
            if actor == "Wulfric":
                note.update(capelet_drape="Fold overlaps sleeve below collar.",
                            capelet_phone="Same double edge in both phone views.")
            report = dict(role="identity", wardrobe={actor: note},
                          hair_makeup={actor: dict(note)})
            review_rules.check_art(report, [actor], rounds.check_fields)
            for key in ("hat_state", "brim_to_brow", "brim_to_ear"):
                value = note.pop(key)
                with self.assertRaisesRegex(ValueError, key):
                    review_rules.check_art(report, [actor], rounds.check_fields)
                note[key] = value

    def test_collar_and_hat_alone_do_not_clear_wulfrics_capelet(self):
        note = dict(status="pass", reference="Wulfric sheet", evidence="High collar at jaw.",
                    hat_state="Worn as before.", brim_to_brow="Clears brow.",
                    brim_to_ear="Above ear.", capelet_drape="Fold overlaps sleeve.",
                    capelet_phone="Both views show the folded edge.")
        report = dict(role="identity", wardrobe={"Wulfric": note},
                      hair_makeup={"Wulfric": dict(note)})
        for key in ("capelet_drape", "capelet_phone"):
            self.assertIn(key, review_rules.art_tasks({})["identity"])
            value = note.pop(key)
            with self.assertRaisesRegex(ValueError, key):
                review_rules.check_art(report, ["Wulfric"], rounds.check_fields)
            note[key] = value

    def test_appearance_needs_the_right_cast_and_specific_evidence(self):
        report = {"role": "identity", "hair_makeup": {}, "wardrobe": {}}
        for field in ("hair_makeup", "wardrobe"):
            with self.assertRaisesRegex(ValueError, field):
                review_rules.check_art(report, {"Ru": {}}, rounds.check_fields)
            report[field]["Ru"] = dict(status="pass", reference="Ru portrait", evidence="ok")
            with self.assertRaisesRegex(ValueError, "evidence"):
                review_rules.check_art(report, {"Ru": {}}, rounds.check_fields)
            report[field]["Ru"]["evidence"] = "Shadow covers her left ear."
        review_rules.check_art(report, {"Ru": {}}, rounds.check_fields)

    def test_face_mismatch_routes_to_generation_even_with_clean_hair_and_wardrobe(self):
        index = self.issue / "panels.tsv"
        index.write_text(index.read_text().replace("none", "Wulfric"))
        traits = self.run_action("start")["profiles"]["Wulfric"]["traits"]
        observations = {"Wulfric": {trait: {"observed": "hidden", "evidence": "Extreme close crop."} for trait in traits}}
        base = write_reports(self.issue, self.key, observations)
        path = base / "identity.json"
        report = load(path)
        report["face_likeness"]["Wulfric"].update(
            status="revise", evidence="The jaw is rounder than in the portrait.",
            repair="Restore angular jaw.", preserve="Keep the hat.", retest="Compare the profile."
        )
        path.write_text(json.dumps(report))
        verdict(self.issue, self.key)
        result = self.run_action("check")
        self.assertEqual(result["next"], "generate")
        self.assertEqual(result["actions"][0]["department"], "face_likeness Wulfric")
        create(base.parent / "repair-progress.json", {
            "defects": ["jaw"],
            "attempts": [
                {"attempt": str(n), "technique": "portrait", "targets": ["jaw"],
                 "comparison": {"jaw": "unchanged"}, "new_defects": [],
                 "evidence": "The jaw still reads round in profile."}
                for n in range(3)
            ],
        })
        stalled = self.run_action("check")
        self.assertEqual(stalled["repair_progress"]["next"], "investigate")
        self.assertEqual(stalled["next"], "generate")
        with self.assertRaisesRegex(ValueError, "Restore angular jaw"):
            self.run_action("accept")

    def test_open_finish_blocks_acceptance_even_with_empty_judge_ballot(self):
        base = write_reports(self.issue, self.key, {})
        path = base / "staging.json"
        report = load(path)
        report["image_deslop"].update(status="revise", repair="Restore iron outline.",
                                      preserve="Keep grain.", retest="Inspect hinge.")
        path.write_text(json.dumps(report))
        verdict(self.issue, self.key)
        self.assertEqual(self.run_action("check")["next"], "generate")
        with self.assertRaisesRegex(ValueError, "Restore iron"):
            self.run_action("accept")

    def test_shield_review_needs_state_visibility_and_reason(self):
        base = write_reports(self.issue, self.key, {})
        packet = load(base / "packet.json")
        packet["frames"][self.key]["shield"] = {"state": "stowed", "mark": None}
        self.assertIn("shield.state", rounds.roles(packet)["staging"])
        path = base / "staging.json"
        report = load(path)
        with self.assertRaisesRegex(ValueError, "stowed"):
            rounds.read_report(base, "staging", packet)
        note = {
            "state": "stowed",
            "visibility": "hidden",
            "evidence": "Front view. The cloak covers the far edge.",
        }
        report["shield"] = note
        path.write_text(json.dumps(report))
        self.assertEqual(rounds.read_report(base, "staging", packet)["shield"], note)
        for key, bad, error in (
            ("state", "carried", "stowed"),
            ("visibility", "unknown", "visibility"),
            ("visibility", "mismatch", "repair"),
            ("evidence", "", "evidence"),
        ):
            path.write_text(json.dumps(dict(report, shield={**note, key: bad})))
            with self.assertRaisesRegex(ValueError, error):
                rounds.read_report(base, "staging", packet)
        note["visibility"] = "mismatch"
        report["findings"] = [
            {
                "prop": "shield",
                "evidence": "Bare back",
                "repair": "Restore the stowed shield over the cloak.",
            }
        ]
        path.write_text(json.dumps(report))
        rounds.read_report(base, "staging", packet)

    def test_visible_shield_requires_a_body_registered_measurement(self):
        note = {
            "state": "carried",
            "visibility": "visible",
            "evidence": "Left arm.",
            "surface": "edge",
            "observations": {"occlusion": "Arm hides the face."},
        }
        report = {"shield": note, "findings": []}
        with self.assertRaisesRegex(ValueError, "scale"):
            review_rules.review_staging(report, {"shield": {"state": "carried"}}, rounds.check_fields)
        note["scale"] = {"partial": "Ru hides the point. Rim meets the lower cuff."}
        review_rules.review_staging(report, {"shield": {"state": "carried"}}, rounds.check_fields)
        note["scale"]["ink_px"] = 7
        with self.assertRaisesRegex(ValueError, "partial"):
            review_rules.review_staging(report, {"shield": {"state": "carried"}}, rounds.check_fields)
        scale = note["scale"] = {
            "landmarks": "Shoulders aligned. Crest to tip.",
            "guide_px": 100,
        }
        for value in (None, 0, -6, True, float("nan"), float("inf")):
            scale["ink_px"] = value
            with self.assertRaisesRegex(ValueError, "positive"):
                review_rules.review_staging(report, {"shield": {"state": "carried"}}, rounds.check_fields)
        for value in (90, 100, 110):
            scale["ink_px"] = value
            review_rules.review_staging(report, {"shield": {"state": "carried"}}, rounds.check_fields)
        for value in (89, 111):
            scale["ink_px"] = value
            with self.assertRaisesRegex(ValueError, "mismatch"):
                review_rules.review_staging(report, {"shield": {"state": "carried"}}, rounds.check_fields)

    def test_visible_surface_and_stowed_contact_are_required(self):
        note = {
            "state": "stowed",
            "visibility": "visible",
            "evidence": "Back view",
            "scale": {"partial": "Cloak hides lower rim; rim meets shoulder."},
        }
        report = {"shield": note, "findings": []}
        with self.assertRaisesRegex(ValueError, "surface"):
            review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note.update(
            surface="front",
            observations={"profile": "arched", "rim": "brass", "field": "navy"},
        )
        with self.assertRaisesRegex(ValueError, "emblem"):
            review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note["observations"]["emblem"] = "Upright gold hand and eye."
        with self.assertRaisesRegex(ValueError, "starburst"):
            review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note["observations"]["starburst"] = "Gold rays taper out behind the gauntlet."
        with self.assertRaisesRegex(ValueError, "handedness"):
            review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note["observations"]["handedness"] = "Low left thumb, four upright fingers, short right pinkie."
        with self.assertRaisesRegex(ValueError, "stowed_contact"):
            review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note["stowed_contact"] = {"edge": "Raised lip.", "folds": "Folds pass behind."}
        with self.assertRaisesRegex(ValueError, "shadow"):
            review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note["stowed_contact"]["shadow"] = "Narrow shadow over pale cloth."
        review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)
        note.update(surface="reverse", observations={"back": "Plain, no rays."})
        review_rules.review_staging(report, {"shield": {"state": "stowed"}}, rounds.check_fields)

    def test_start_assigns_missing_reports_with_empty_cast_defaults(self):
        result = self.run_action("start")
        self.assertEqual(set(result["assignments"]), {"identity", "staging", "story"})
        self.assertEqual(
            {role: item["family"] for role, item in result["assignments"].items()},
            {"identity": "luna", "staging": "terra", "story": "luna"},
        )
        self.assertTrue(
            all(item["effort"] == "medium" for item in result["assignments"].values())
        )

    def test_start_uses_cast_defaults_when_profiles_exist(self):
        index = self.issue / "panels.tsv"
        index.write_text(
            index.read_text().replace("S02-002\t2\t\tnone", "S02-002\t2\t\tWulfric")
        )
        result = self.run_action("start")
        self.assertTrue(result["profiles"])
        self.assertEqual(
            {role: item["family"] for role, item in result["assignments"].items()},
            {"identity": "terra", "staging": "sol", "story": "luna"},
        )

    def test_start_resumes_partial_reports_and_routes_complete_round(self):
        base = write_reports(self.issue, self.key, {})
        result = self.run_action("start")
        self.assertEqual(result["assignments"], {})
        self.assertEqual(result["next"], "judge")
        story = base / "story.json"
        report = load(story)
        story.unlink()
        self.assertEqual(set(self.run_action("start")["assignments"]), {"story"})
        for invalid in ("not json", json.dumps({**report, "snapshot": "stale"})):
            story.write_text(invalid)
            self.assertEqual(set(self.run_action("start")["assignments"]), {"story"})
        story.write_text(json.dumps(report))
        self.assertEqual(self.run_action("judge")["judge_assignment"]["family"], "sol")
        verdict(self.issue, self.key)
        result = self.run_action("start")
        self.assertEqual(result["next"], "check")
        self.assertIsNone(self.run_action("judge")["judge_assignment"])

    def test_judge_first_then_move_actor(self):
        issues = {
            "staging": [{"evidence": "Ru blocks the door.", "repair": "Move Ru left."}],
            "story": [{"evidence": "Text covers Ru.", "repair": "Raise balloon."}],
        }
        base = write_reports(self.issue, self.key, {}, issues)
        with self.assertRaisesRegex(ValueError, "judge"):
            self.run_action("check")
        verdict(
            self.issue,
            self.key,
            {
                "staging-1": {
                    "route": "reblock",
                    "reason": "The lock must be visible.",
                },
                "story-1": {"route": "letter", "reason": "Retest after staging."},
            },
        )
        result = self.run_action("check")
        self.assertEqual(result["next"], "reblock")
        self.assertEqual([a["repair"] for a in result["actions"]], ["Move Ru left."])
        with self.assertRaisesRegex(ValueError, "reblock"):
            self.run_action("accept")
        (self.issue / "a.json").write_text('{"cast":{"Ru":{"position":[1,0,0]}}}')
        with self.assertRaisesRegex(ValueError, "new review round"):
            self.run_action("check")
        self.assertNotEqual(str(base), self.run_action("start")["folder"])

    def test_reviewer_and_judge_must_be_independent_and_reports_current(self):
        base = write_reports(self.issue, self.key, {})
        path = verdict(self.issue, self.key)
        data = load(path)
        data["judge"] = "reader-story"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "outside"):
            self.run_action("accept")
        data["judge"] = "judge"
        path.write_text(json.dumps(data))
        self.run_action("accept")
        entry = load(self.issue / "Review.draft.json")[self.key]
        self.assertEqual(entry["status"], "pending")
        self.assertEqual(entry["round_receipt"], self.run_action("check")["receipt"])
        story = base / "story.json"
        story.write_text(json.dumps({**load(story), "evidence": "Changed report."}))
        with self.assertRaisesRegex(ValueError, "Reports changed"):
            self.run_action("check")
        with self.assertRaisesRegex(ValueError, "Reports changed"):
            self.run_action("judge")
        story.unlink()
        with self.assertRaisesRegex(ValueError, "Missing story"):
            self.run_action("check")

    def test_reasoned_dismissal_and_unanswered_finding(self):
        write_reports(
            self.issue,
            self.key,
            {},
            {"story": [{"evidence": "No caption.", "repair": "Add caption."}]},
        )
        path = verdict(self.issue, self.key)
        with self.assertRaisesRegex(ValueError, "each finding"):
            self.run_action("check")
        data = load(path)
        data["decisions"]["story-1"] = {
            "route": "dismiss",
            "reason": "The scripted beat is silent.",
        }
        path.write_text(json.dumps(data))
        self.assertEqual(self.run_action("check")["next"], "pass")

    def test_mismatch_needs_judgment_then_fresh_proof_and_fresh_reviews(self):
        index = self.issue / "panels.tsv"
        index.write_text(index.read_text().replace("none", "Wulfric"))
        traits = self.run_action("start")["profiles"]["Wulfric"]["traits"]
        notes = {
            "Wulfric": {
                name: {"observed": "hidden", "evidence": "Crop shows only his eye."}
                for name in traits
            }
        }
        notes["Wulfric"]["eyes"] = {
            "observed": "gold",
            "evidence": "Gold iris under the brim.",
        }
        base = write_reports(
            self.issue,
            self.key,
            notes,
            {
                "identity": [
                    {
                        "evidence": "Gold iris.",
                        "repair": "Repaint the iris and compare at full size.",
                    }
                ]
            },
        )
        path = verdict(
            self.issue,
            self.key,
            {"identity-1": {"route": "dismiss", "reason": "Could be reflected light."}},
        )
        self.assertEqual(self.run_action("check")["next"], "inspect")
        data = load(path)
        data["decisions"]["identity-1"].update(
            route="generate", reason="The entire iris is gold."
        )
        path.write_text(json.dumps(data))
        result = self.run_action("check")
        self.assertEqual(result["next"], "generate")
        self.assertEqual(len(result["actions"]), 1)
        self.assertIn("expected 'red'", result["guidance"][0])
        self.assertIn("deep red", result["guidance"][0])
        with self.assertRaisesRegex(ValueError, "deep red"):
            self.run_action("accept")
        (self.issue / "Pages/02.png").write_bytes(b"corrected proof")
        with self.assertRaisesRegex(ValueError, "new review round"):
            self.run_action("check")
        notes["Wulfric"]["eyes"] = {
            "observed": "red",
            "evidence": "Deep red iris around a dark pupil.",
        }
        self.assertNotEqual(write_reports(self.issue, self.key, notes), base)
        verdict(self.issue, self.key)
        with self.assertRaisesRegex(ValueError, "Stale draft"):
            self.run_action("accept")
        (self.issue / "Review.draft.json").rename(self.issue / "superseded.json")
        prepare(self.issue)
        self.run_action("accept")
        self.assertEqual(
            load(self.issue / "Review.draft.json")[self.key]["identity"], notes
        )
        self.assertEqual(
            load(base / "identity.json")["identity"]["Wulfric"]["eyes"]["observed"],
            "gold",
        )

    def test_reblock_invalidates_even_pending_inspection(self):
        write_reports(
            self.issue,
            self.key,
            None,
            {
                "staging": [
                    {
                        "evidence": "Pose hides the face.",
                        "repair": "Turn toward camera.",
                    }
                ]
            },
        )
        verdict(
            self.issue,
            self.key,
            {
                "staging-1": {
                    "route": "reblock",
                    "reason": "Correct the silhouette first.",
                }
            },
        )
        self.assertEqual(self.run_action("check")["next"], "reblock")

    def test_neighbor_change_cannot_inherit_completed_status(self):
        write_reports(self.issue, self.key, {})
        verdict(self.issue, self.key)
        self.run_action("accept")
        path = self.issue / "Review.draft.json"
        draft = load(path)
        draft[self.key]["status"] = "pass"
        path.write_text(json.dumps(draft))
        (self.issue / "Pages/01.png").write_bytes(b"revised neighbor")
        with self.assertRaisesRegex(ValueError, "new review round"):
            self.run_action("accept")
        write_reports(self.issue, self.key, {})
        verdict(self.issue, self.key)
        self.run_action("accept")
        self.assertEqual(load(path)[self.key]["status"], "pending")

    def test_same_reviewer_cannot_sign_for_two_roles(self):
        base = write_reports(self.issue, self.key, {})
        path = base / "staging.json"
        path.write_text(json.dumps({**load(path), "reviewer": " READER-story "}))
        with self.assertRaisesRegex(ValueError, "different reviewer"):
            self.run_action("judge")

    def test_approval_requires_worker_and_judge_model_records(self):
        base = write_reports(self.issue, self.key, {})
        story = base / "story.json"
        report = load(story)
        del report["requested_model"]
        story.write_text(json.dumps(report))
        path = verdict(self.issue, self.key)
        data = load(path)
        del data["effort"]
        path.write_text(json.dumps(data))
        self.assertEqual(self.run_action("check")["next"], "inspect")
        with self.assertRaisesRegex(
            ValueError, "story.*requested_model.*judge.*effort"
        ):
            self.run_action("accept")

    def test_duplicate_reviewers_need_separate_assignments(self):
        base = write_reports(self.issue, self.key, {})
        path = base / "story.json"
        path.write_text(json.dumps({**load(path), "reviewer": "reader-staging"}))
        self.assertEqual(
            set(self.run_action("start")["assignments"]), {"staging", "story"}
        )
