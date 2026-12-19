import unittest

from panel_review import roles
from scene_review import check_fields
from series import review_rules as rules


class PoseReadTest(unittest.TestCase):
    def test_pose_review_carries_model_limits_into_staging(self):
        packet = {"panel": "test", "frames": {"test": self.frame}}
        prompt = roles(packet)["staging"]
        for cue in ("open holds", "reverse view", "garment clearance", "changed grip"):
            self.assertIn(cue, prompt)
        self.assertNotIn("model and pose record", rules.staging_prompt({}))

    def setUp(self):
        self.frame = rules.frame_details({"cast": {"Wulfric": {}, "VI": {}}})
        self.frame["direction"] = {}
        self.note = dict(
            guide=dict(hips="left", chest="left", head="left"),
            ink=dict(hips="left", chest="left", head="left"),
            landmarks="Nose left of ear. Belt below the near shoulder.",
            contacts="Relaxed arm behind the rail. No weight on the hand.",
            phone="Chin remains separate from the standing collar.",
            evidence="The figure looks uphill with the torso.",
            status="pass",
        )
        self.report = dict(role="staging", pose_read={"Wulfric": self.note})

    def check(self):
        rules.review_staging(self.report, self.frame, check_fields)
        rules.check_art(self.report, ["Wulfric"], check_fields)
        return list(rules.art_repairs(self.report, ["Wulfric"]))

    def test_stair_pose(self):
        self.assertEqual(self.frame["pose_cast"], ["Wulfric"])
        self.assertIn("pose_read", rules.staging_prompt(self.frame))
        self.assertIn("staging", rules.art_tasks(self.frame))
        self.assertEqual(self.check(), [])

    def test_backwards_head_cannot_pass(self):
        self.note["ink"]["head"] = "right"
        with self.assertRaisesRegex(ValueError, "facing conflict"):
            self.check()
        self.note.update(status="revise", alternate="Profile shows no trunk turn.",
                         repair="Face uphill.", preserve="Keep the hoop.",
                         retest="Verify chin and rail at 400 px.")
        self.assertEqual(self.check()[0][0], "generate")

    def test_missing_and_hidden(self):
        self.note["ink"]["hips"] = "hidden"
        with self.assertRaisesRegex(ValueError, "occlusion"):
            self.check()
        self.note["occlusion"] = "Frame ends at shoulders."
        self.assertEqual(self.check(), [])
        self.report["pose_read"].clear()
        with self.assertRaisesRegex(ValueError, "pose_read"):
            self.check()

    def test_unresolved_pose_goes_to_inspection(self):
        self.note.update(status="uncertain", repair="Inspect the reverse angle.",
                         preserve="Keep the crop.", retest="Trace the elbow.")
        self.assertEqual(self.check()[0][0], "inspect")
