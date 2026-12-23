import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "shot_packet.py"


class ShotPacketTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "Campaign").mkdir()
        shutil.copy(SCRIPT, self.root / "Campaign/shot_packet.py")
        self.issue = self.root / "Studio/Issues/Test"
        self.issue.mkdir(parents=True)
        self.write("Campaign/production.json", {"edition": "Issues/Test"})
        self.write(
            "Campaign/Identity.json",
            {
                "Wulfric": {
                    "references": ["Art/portrait.png", "Art/study.png"],
                    "traits": {"eyes": {"value": "red", "guide": "Deep red iris"}},
                }
            },
        )
        for name in (
            "Campaign/README.md",
            "Campaign/Direction.md",
            "Issue guide.md",
            "Studio/Art/portrait.png",
            "Studio/Art/study.png",
            "Studio/Issues/Test/shot.png",
            "Studio/Issues/Test/shot.blend",
        ):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture")
        (self.issue / "panels.tsv").write_text(
            "panel_id\tshot_file\tidentity_cast\nP1\tshot.json\tWulfric\n"
        )
        self.write("Studio/Issues/Test/shot.json", {"camera": {"pixels": [640, 320]}})
        self.view = {
            "panel": "P1",
            "action": "He turns.",
            "style": "Watercolor",
            "actors": {
                "Wulfric": {
                    "appearance": "Red eyes beneath a black hat.",
                    "traits": ["eyes"],
                    "references": ["Art/portrait.png", "Art/study.png"],
                }
            },
        }
        self.view["render"] = hashlib.sha256(b"fixture").hexdigest()
        self.write("view.json", self.view)
        self.proof = {
            "brief": {
                "panel": "P1",
                "reference": "shot.png",
                "render": self.view["render"],
                "visible": {"Wulfric": {}},
                "direction": {},
                "take": "He turns.",
            }
        }
        self.ready()

    def ready(self, extra=""):
        launcher = self.root / "comic"
        launcher.write_text(
            "#!/bin/sh\ncat <<'END'\n"
            + json.dumps(self.proof)
            + "\n"
            + extra
            + "\nEND\n"
        )
        launcher.chmod(0o755)
        axis = {"facing": "left", "view": "profile"}
        self.write(
            "Studio/Issues/Test/shot.pose.json",
            {
                "blend_sha256": hashlib.sha256(b"fixture").hexdigest(),
                "actors": {
                    "Wulfric": {
                        "axes": {name: axis for name in ("Hips", "Chest", "Head")}
                    }
                },
            },
        )

    def write(self, path, data):
        (self.root / path).write_text(json.dumps(data))

    def run_cli(self, *extra):
        return subprocess.run(
            [
                sys.executable,
                str(self.root / "Campaign/shot_packet.py"),
                "P1",
                "--view",
                str(self.root / "view.json"),
                "--out",
                str(self.root / "out"),
                *extra,
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_packet_orders_references_and_records_evidence(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = json.loads((self.root / "out/packet.json").read_text())
        self.assertEqual(
            packet["references"],
            [
                str(self.root / "Studio/Art/portrait.png"),
                str(self.root / "Studio/Art/study.png"),
                str(self.issue / "shot.png"),
            ],
        )
        self.assertEqual(
            packet["selected_traits"]["Wulfric"]["eyes"],
            {"value": "red", "guide": "Deep red iris"},
        )
        self.assertEqual(
            packet["evidence_sha256"][str(self.issue / "shot.png")],
            hashlib.sha256(b"fixture").hexdigest(),
        )
        prompt = (self.root / "out/prompt.txt").read_text()
        self.assertIn("640:320", prompt)
        self.assertIn("He turns.", prompt)
        self.assertNotIn("Deep red iris", prompt)
        self.assertIn("Reference 3: indexed camera", prompt)

    def test_stale_camera_or_missing_pose_blocks_packet(self):
        (self.issue / "shot.png").write_bytes(b"new camera")
        self.assertNotEqual(self.run_cli().returncode, 0)
        (self.issue / "shot.png").write_bytes(b"fixture")
        (self.issue / "shot.pose.json").unlink()
        self.assertNotEqual(self.run_cli().returncode, 0)

    def test_contact_and_lighting_are_scoped(self):
        self.proof["handling"] = {
            "items": {
                "wine": {
                    "view": "arm.png and reverse.png",
                    "contact": "Glove holds base.",
                }
            }
        }
        self.ready('{"lit":"lit.png"}\nDirector')
        for name in ["arm", "lit"]:
            (self.issue / f"{name}.png").write_bytes(b"guide")
        self.view["contacts"] = {"wine": "arm.png"}
        self.write("view.json", self.view)
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = json.loads((self.root / "out/packet.json").read_text())
        self.assertEqual(
            [Path(p).name for p in packet["references"]][-3:],
            ["arm.png", "lit.png", "shot.png"],
        )
        self.assertEqual(packet["lit_guide"], str(self.issue / "lit.png"))
        self.assertEqual(packet["contacts"]["wine"]["contact"], "Glove holds base.")
        self.assertEqual(
            packet["contact_references"]["wine"], str(self.issue / "arm.png")
        )
        self.view["contacts"]["wine"] = "shot.png"
        self.write("view.json", self.view)
        self.assertNotEqual(self.run_cli().returncode, 0)

    def test_off_camera_name_in_action_is_rejected(self):
        path = self.root / "Campaign/Identity.json"
        registry = json.loads(path.read_text())
        registry["Ru"] = {}
        self.write("Campaign/Identity.json", registry)
        self.view["action"] = "He turns toward Ru."
        self.write("view.json", self.view)
        self.assertIn("off-camera character Ru", self.run_cli().stderr)
        self.view["action"] = "He turns toward a rustic desk."
        self.write("view.json", self.view)
        self.assertEqual(self.run_cli().returncode, 0)

    def test_draft_uses_cleared_cast_and_preserves_edits(self):
        args = [
            sys.executable,
            str(self.root / "Campaign/shot_packet.py"),
            "P1",
            "--draft",
            "--out",
            str(self.root / "draft"),
        ]
        subprocess.run(args, check=True)
        path = self.root / "draft/view.json"
        view = json.loads(path.read_text())
        self.assertEqual(view["render"], self.view["render"])
        self.assertEqual(list(view["actors"]), ["Wulfric"])
        path.write_text("edited")
        self.assertNotEqual(
            subprocess.run(args, capture_output=True, check=False).returncode, 0
        )
        self.assertEqual(path.read_text(), "edited")

    def test_structured_fields_leave_artist_prompt_unchanged(self):
        self.proof["brief"]["direction"] = {
            "acting": {"Wulfric": {"expression": "stern"}}
        }
        self.ready()
        self.write(
            "Studio/Issues/Test/shot.json",
            {
                "camera": {"pixels": [640, 320]},
                "environment": {"light": "soft daylight"},
                "sunrise_bearer": "Wulfric",
            },
        )
        self.assertEqual(self.run_cli().returncode, 0)
        prompt = (self.root / "out/prompt.txt").read_text()
        path = self.root / "out/packet.json"
        packet = json.loads(path.read_text())
        self.assertEqual(packet["actors_meta"]["Wulfric"], {"expression": "stern"})
        self.assertEqual(packet["scene_lighting"], "soft daylight")
        self.assertNotIn("scene_has_candle", packet)
        self.assertNotIn("sunrise_bearer", packet)
        self.view.update(
            scene_setting="oak hall", scene_lighting="rain", scene_has_candle=False
        )
        actor = {
            "expression": "smile",
            "hood_state": "lowered",
            "visible_props": ["wine"],
        }
        self.view["actors"]["Wulfric"].update(actor)
        self.write("view.json", self.view)
        self.assertEqual(self.run_cli().returncode, 0)
        packet = json.loads(path.read_text())
        self.assertEqual(packet["scene_setting"], "oak hall")
        self.assertEqual(packet["scene_lighting"], "rain")
        self.assertIs(packet["scene_has_candle"], False)
        self.assertEqual(packet["actors_meta"]["Wulfric"], actor)
        self.assertEqual((self.root / "out/prompt.txt").read_text(), prompt)

    def test_invalid_renderer_metadata(self):
        for fields in (
            {"hood_state": "up"},
            {"expression": True},
            {"visible_props": "cup"},
            {"visible_props": ["cup", " cup"]},
        ):
            with self.subTest(fields=fields):
                view = json.loads(json.dumps(self.view))
                view["actors"]["Wulfric"].update(fields)
                self.write("view.json", view)
                self.assertNotEqual(self.run_cli().returncode, 0)
        self.view["scene_has_candle"] = 1
        self.write("view.json", self.view)
        self.assertNotEqual(self.run_cli().returncode, 0)

    def test_invalid_view_fails_without_output(self):
        for change in (
            lambda v: v.update(panel="P2"),
            lambda v: v["actors"]["Wulfric"].update(traits=["unknown"]),
            lambda v: v["actors"]["Wulfric"].update(references=["Art/other.png"]),
            lambda v: v["actors"].clear(),
        ):
            view = json.loads(json.dumps(self.view))
            change(view)
            self.write("view.json", view)
            self.assertNotEqual(self.run_cli().returncode, 0)
            self.assertFalse((self.root / "out").exists())

    def test_pose_must_match_blend_and_adds_facing(self):
        axis = {"facing": "left", "view": "profile"}
        pose = {
            "blend_sha256": "bad",
            "actors": {
                "Wulfric": {"axes": {name: axis for name in ("Hips", "Chest", "Head")}}
            },
        }
        self.write("pose.json", pose)
        self.assertNotEqual(
            self.run_cli("--pose", str(self.root / "pose.json")).returncode, 0
        )
        pose["blend_sha256"] = hashlib.sha256(b"fixture").hexdigest()
        self.write("pose.json", pose)
        result = self.run_cli("--pose", str(self.root / "pose.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("head left (profile)", (self.root / "out/prompt.txt").read_text())


if __name__ == "__main__":
    unittest.main()
