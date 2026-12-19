from math import isfinite
from .costume import shield
from .staging import NON_BIPEDS


def staging_prompt(frame):
    prompt = ""
    if frame.get("pose_cast"):
        prompt = (
            " Read the clean ink first at native and phone scale. Record pose_read per"
            " pose_cast member. Give ink and guide objects, each with hips, chest and head"
            " (left/right/front/back/hidden, in screen space). Compare the camera projection"
            " to the actual ink independently. Give landmarks (nose, ear, nape, collar,"
            " shoulder line and belt), contacts (trace limbs to supports), phone, evidence"
            " and status (pass, revise or uncertain). For hidden parts include occlusion."
            " Check the current model and pose record for this angle and any open holds."
            " Compare the posed costume and prop attachments with the reverse view."
            " Check fingers, soles and garment clearance against actual surfaces."
            " Record any unresolved contact as uncertain or revise with a retest."
            " A static study cannot clear a changed grip, camera or support."
            " For changed facing or opposing head and chest, inspect the alternate view"
            " and record alternate evidence. If unresolved include repair, preserve and retest."
        )
    if "shield" in frame:
        prompt += (
            " Compare Regnor’s shield with the projected view. Record shield.state, "
            "shield.visibility (visible, hidden or mismatch) and shield.evidence. "
            "For hidden identify the occluder or frame edge. For mismatch file a finding. "
            "For visible include shield.scale with landmarks, guide_px and ink_px. "
            "Register the guide on the body before measuring the same rim span in "
            "both. For a cropped rim use partial with the occluder and contact point. "
            "For visible record surface as front, reverse or edge and observations. "
            "Front: profile, rim, field, emblem, starburst and handedness. Compare thumb and pinkie with Regnor’s handedness guide. Record any occlusion. Describe the broad arch, worn brass rivets, navy scuffs, upright gauntlet and one eye. Restore missing rays behind the hand only. "
            "Reverse: plain back without rays. Edge: name the occlusion. "
            "For visible stowed record stowed_contact with edge, shadow, folds. Show raised thickness outside cloak, "
            "contact shadow and folds passing behind. Repair any mismatch."
        )
    return prompt


def review_staging(report, frame, check_fields):
    if frame.get("pose_cast"):
        poses = report.get("pose_read")
        if not isinstance(poses, dict) or set(poses) != set(frame["pose_cast"]):
            raise ValueError("Record pose_read for each blocked biped")
        for actor, note in poses.items():
            check_pose_read(actor, note, check_fields)
        if "direction" not in frame and "image_deslop" not in report:
            raise ValueError("Staging must also review image_deslop without a Director")
    if "shield" in frame:
        check_shield_review(report, frame["shield"]["state"], check_fields)


def check_pose_read(actor, note, check_fields):
    if not isinstance(note, dict) or note.get("status") not in ("pass", "revise", "uncertain"):
        raise ValueError(f"{actor} needs a pose review status")
    check_fields(note, ("landmarks", "contacts", "phone", "evidence"), actor)
    parts = ("hips", "chest", "head")
    for source in ("ink", "guide"):
        pose = note.get(source)
        if not isinstance(pose, dict) or any(
            pose.get(k) not in ("left", "right", "front", "back", "hidden") for k in parts
        ):
            raise ValueError(f"{actor} record {source} hips, chest and head facing")
        if any(pose[k] == "hidden" for k in parts):
            check_fields(note, ("occlusion",), actor)
    ink, guide = note["ink"], note["guide"]
    changed = any(ink[k] != guide[k] and "hidden" not in (ink[k], guide[k]) for k in parts)
    opposite = {"left": "right", "right": "left", "front": "back", "back": "front"}
    if changed or opposite.get(ink["head"]) == ink["chest"]:
        if note["status"] == "pass":
            raise ValueError(f"{actor} facing conflict. Reblock or correct the ink before passing")
        check_fields(note, ("alternate",), actor)
    if note["status"] != "pass":
        check_fields(note, ("repair", "preserve", "retest"), actor)


def check_shield_review(report, expected, check_fields):
    note = report.get("shield")
    if not isinstance(note, dict) or note.get("state") != expected:
        raise ValueError(f"Compare Regnor’s shield with the blocked {expected} state")
    check_fields(note, ("evidence",), "Regnor’s shield")
    if note.get("visibility") not in ("visible", "hidden", "mismatch"):
        raise ValueError("Record shield visibility as visible, hidden or mismatch")
    if note["visibility"] == "visible":
        surface = note.get("surface")
        fields = {
            "front": ("profile", "rim", "field", "emblem", "starburst", "handedness"),
            "reverse": ("back",),
            "edge": ("occlusion",),
        }
        if not isinstance(surface, str) or surface not in fields:
            raise ValueError("Name shield surface as front, reverse or edge")
        observations = note.get("observations")
        if not isinstance(observations, dict):
            raise ValueError("Record shield surface observations")
        check_fields(observations, fields[surface], "shield surface")
        if expected == "stowed":
            contact = note.get("stowed_contact")
            if not isinstance(contact, dict):
                raise ValueError(
                    "Record stowed_contact above the cloak with edge, shadow and folds"
                )
            check_fields(contact, ("edge", "shadow", "folds"), "stowed_contact")
        scale = note.get("scale")
        if not isinstance(scale, dict):
            raise ValueError("Measure shield scale against the registered body")
        if "partial" in scale:
            check_fields(scale, ("partial",), "shield occlusion")
            if "ink_px" in scale or "guide_px" in scale:
                raise ValueError("Choose a measured span or partial occlusion")
        else:
            check_fields(scale, ("landmarks",), "shield scale")
            guide, ink = scale.get("guide_px"), scale.get("ink_px")
            for span in (guide, ink):
                if type(span) not in (float, int) or not isfinite(span) or span <= 0:
                    raise ValueError(
                        "Measure positive guide_px and ink_px on the same printed scale"
                    )
            if not 0.9 <= ink / guide <= 1.1:
                raise ValueError(
                    "Shield scale differs by over 10%. Record mismatch with a repair or recheck the body registration"
                )
    if note["visibility"] == "mismatch" and not any(
        isinstance(item, dict) and item.get("prop") == "shield"
        for item in report["findings"]
    ):
        raise ValueError(
            "Describe the shield repair in a finding with prop set to shield"
        )


def frame_details(spec):
    view = {}
    actors = sorted(spec.get("cast", {}).keys() - NON_BIPEDS)
    if actors:
        view["pose_cast"] = actors
    if "Regnor" in spec.get("cast", {}):
        carry, mark = shield(spec["cast"]["Regnor"])
        view["shield"] = {"state": carry, "mark": mark}
    return view


def review_label(frame):
    if "shield" in frame:
        prop = frame["shield"]
        label = prop["state"]
        if prop["mark"] is not None:
            label += " at " + str(prop["mark"])
        return f"Regnor’s shield · {label}"


def art_cast(row, profiles):
    extras = row.get("appearance_cast", "").split(",")
    return sorted(set(profiles) | {name.strip() for name in extras if name.strip()})


def art_tasks(frame):
    finish = "director" if "direction" in frame else "staging"
    verdict = (
        " Each note needs status (pass, uncertain, pending or revise) and specific evidence."
        " For any non-pass include repair, preserve and retest. Only a pass clears review."
    )
    tasks = {
        "identity": (
            "Use $hair-makeup and $wardrobe. Record hair_makeup and wardrobe as separate"
            " objects keyed by every name in art_cast ({} for empty cast). Each actor note"
            " needs reference and visible matches or a concrete occlusion reason."
            " Pass only the visible scope. Flag any missing required view." + verdict
        ),
        finish: (
            "Run $image-deslop separately. Record image_deslop with observations in edges,"
            " materials, native and phone (400px composite). Inspect the actual clean art"
            " and final page, including seams and texture boundaries." + verdict
        ),
    }
    if frame.get("pose_cast") and finish != "staging":
        tasks["staging"] = " Check pose_read against the current panel and both cuts."
    return tasks


def art_notes(report, profiles):
    if report["role"] == "identity":
        for field in ("hair_makeup", "wardrobe"):
            cast = report.get(field)
            if not isinstance(cast, dict) or cast.keys() != set(profiles):
                raise ValueError(f"{field} requires one review per art_cast member")
            for actor, note in cast.items():
                yield f"{field} {actor}", note, ("reference",)
    elif report["role"] == "staging" and "pose_read" in report:
        for actor, note in report["pose_read"].items():
            yield f"pose {actor}", note, ("landmarks", "contacts", "phone")
        if "image_deslop" in report:
            yield "image_deslop", report["image_deslop"], ("edges", "materials", "native", "phone")
    else:
        yield "image_deslop", report.get("image_deslop"), (
            "edges", "materials", "native", "phone"
        )


def check_art(report, profiles, check_fields):
    for label, note, fields in art_notes(report, profiles):
        if not isinstance(note, dict) or note.get("status") not in (
            "pass", "uncertain", "pending", "revise"
        ):
            raise ValueError(f"{label} needs a review status")
        check_fields(note, ("evidence", *fields), label)
        if note["status"] != "pass":
            check_fields(note, ("repair", "preserve", "retest"), label)


def art_repairs(report, profiles):
    for label, note, _ in art_notes(report, profiles):
        if note["status"] != "pass":
            route = "generate" if note["status"] == "revise" else "inspect"
            yield route, {
                "department": label,
                "evidence": note["evidence"],
                "repair": note["repair"],
                "preserve": note["preserve"],
                "retest": note["retest"],
            }


def standalone_template():
    return {
        "art_cast": None,
        "cast_evidence": "",
        "reviewer": "",
        "hair_makeup": {},
        "wardrobe": {},
        "image_deslop": dict.fromkeys(
            ("status", "evidence", "edges", "materials", "native", "phone"), ""
        ),
    }


def check_standalone(notes, check_fields):
    cast = notes.get("art_cast")
    if not isinstance(cast, list) or any(
        not isinstance(name, str) or not name.strip() for name in cast
    ) or len(set(cast)) != len(cast):
        raise ValueError("List each visible character once in art_cast. Use [] for an empty scene.")
    check_fields(notes, ("reviewer", "cast_evidence"), "Standalone art")
    for role in ("identity", "director"):
        report = dict(notes, role=role)
        check_art(report, cast, check_fields)
        for _, item in art_repairs(report, cast):
            raise ValueError(f"{item['department']} needs review. {item['repair']}")
