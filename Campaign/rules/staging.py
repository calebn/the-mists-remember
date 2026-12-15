import json
from .costume import SHIELD_SOURCES, check_cast, check_keepsakes, shield


def shot_inputs(key, shot, models_dir, sha):
    cast = shot["cast"]
    inputs = {}
    if cast.get("Regnor", {}).get("shield_model"):
        inputs.update({name: sha(models_dir / name) for name in SHIELD_SOURCES})
    check_cast(shot)
    check_keepsakes(shot)
    if "Krustus" in cast:
        hat = cast["Krustus"].get("hat", {})
        if hat.get("socket") not in {"Head", "Hand.L", "Hand.R", "off"}:
            raise ValueError(f"{key} specify Krustus’s hat socket")
        inputs["Hat of Vermin/Hat of Vermin.blend"] = hat.get("sha256")
    if "VI" in cast:
        inputs["VI.blend"] = cast["VI"].get("sha256")
    scarves = [
        p["name"] for p in shot.get("props", []) if p["name"].startswith("Scarf ")
    ]
    worn = cast.get("Ru", {}).get("scarf")
    if (
        len(scarves) > 1
        or ("Ru" in cast and scarves and worn is None)
        or (worn == "off" and "Scarf worn" in scarves)
        or (worn == "worn" and scarves != ["Scarf worn"])
    ):
        raise ValueError(f"{key} conflicting scarf states")
    return inputs


def render_inputs(shot, models, models_dir, sha, archived, receipt):
    expected = {}
    if shot["cast"].get("Regnor", {}).get("shield_model"):
        expected["shield_model"] = {name: models[name] for name in SHIELD_SOURCES}
    if set(shot["cast"]) & {"Ru", "Garrik", "Wulfric"} and (
        not archived
        or receipt.exists()
        and "fittings" in json.loads(receipt.read_text())
    ):
        expected["fittings"] = sha(models_dir / "Rigid/Fittings.blend")
    return expected


def check_transfer(previous, current, beat, shared):
    key = beat["id"]
    if not beat.get("transfer", "").strip():
        for name in shared:
            before = previous["cast"][name].get("hat", {}).get("socket")
            after = current["cast"][name].get("hat", {}).get("socket")
            if before != after:
                raise ValueError(f"{key} explain the hat transfer")


VARIANTS = {
    **dict.fromkeys(
        ("Scarf worn", "Scarf held", "Scarf flat", "Scarf flying"), "Scarf"
    ),
    **dict.fromkeys(("Banner hanging", "Banner flying"), "Banner"),
    **dict.fromkeys(("Hood up", "Hood down"), "Hood"),
}


def costume_marks(space, shot):
    result = {}
    for name, pose in shot.get("cast", {}).items():
        if "hat" in pose:
            result["hat " + name] = pose["hat"]["socket"]
        if name == "Regnor":
            state, mark = shield(pose)
            result["shield"] = [state, space, mark] if mark else state
    return result


def verify_pose(key, actor, pose, fields):
    if actor == "Regnor":
        field, actual = "shield", shield(pose)[0]
    elif actor == "Ru":
        field, actual = "scarf", pose.get("scarf", "worn")
    elif actor == "Krustus":
        field, actual = "hat", pose.get("hat", {}).get("socket")
    else:
        return
    if field in fields and fields[field] != actual:
        raise ValueError(
            f"{key} reconcile {actor} {field} with the shot. Expected {fields[field]}, staged {actual}."
        )
