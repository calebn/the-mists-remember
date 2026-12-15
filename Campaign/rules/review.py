from math import isfinite
from .costume import shield


def staging_prompt(frame):
    if "shield" in frame:
        return (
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
    return ""


def review_staging(report, frame, check_fields):
    if "shield" in frame:
        check_shield_review(report, frame["shield"]["state"], check_fields)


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
