import json
from .costume import SHIELD_SOURCES, check_cast, check_keepsakes, held_sunrise, shield


NON_BIPEDS = {"VI"}
HORN_MODEL = "upturn-v2"
HORN_SOURCES = ("ru_horn_model.py", "Rigid/Ru upturn v2/Fittings.blend")


def upturned_horns(cast):
    if any("horn_model" in pose for who, pose in cast.items() if who != "Ru"):
        raise ValueError("Only Ru can select a horn model")
    pose = cast.get("Ru", {})
    if "horn_model" not in pose:
        return False
    if pose["horn_model"] != HORN_MODEL:
        raise ValueError("Unknown Ru horn model")
    return True


def shot_inputs(key, shot, models_dir, sha):
    cast = shot["cast"]
    inputs = {}
    if upturned_horns(cast):
        inputs.update({name: sha(models_dir / name) for name in HORN_SOURCES})
    if cast.get("Regnor", {}).get("shield_model"):
        inputs.update({name: sha(models_dir / name) for name in SHIELD_SOURCES})
    check_cast(shot)
    check_keepsakes(shot)
    if held_sunrise(shot):
        inputs["held_sunrise.py"] = sha(models_dir / "held_sunrise.py")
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
    if held_sunrise(shot):
        expected["sunrise_mount"] = models["held_sunrise.py"]
    if upturned_horns(shot["cast"]):
        expected["horn_model"] = {name: models[name] for name in HORN_SOURCES}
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


def held_items(marks):
    extras = marks.get("set HollowFarm extras")
    items = {}
    if extras in ("S0-135", "S0-137"):
        items["Tobin"] = "Wulfric"
    elif extras == "S0-136":
        for actor in ("Wulfric", "Regnor"):
            items[f"Tobin lift by {actor}"] = actor
            items[f"Bank brace by {actor}"] = actor
    if marks.get("shield") in ("carried", "raised"):
        items["shield"] = "Regnor"
    for name, state in marks.items():
        if name.startswith("hat ") and state in ("Hand.L", "Hand.R"):
            items[name] = name.removeprefix("hat ")
    return items


def extra_chains(scene, spec):
    """Recover the passive child from the posed set meshes, including hidden limbs."""
    if spec.get("set") != "HollowFarm" or spec["environment"].get("extras") != "S0-136":
        return {}
    from mathutils import Vector

    def parts(label, count=2):
        matches = [o for o in scene.objects if o.name.split(".")[0] == "Tobin " + label
                   and not o.hide_render and o.matrix_world.translation.y < -5
                   and 0 < o.matrix_world.translation.x < 2]
        if len(matches) != count:
            raise ValueError(f"Recheck the hoist set for {label}")
        return sorted(matches, key=lambda ob: ob.matrix_world.translation.x, reverse=True)

    def ends(obj):
        middle = obj.matrix_world.translation
        delta = obj.matrix_world.to_3x3() @ Vector((0, 0, 1))
        delta = delta.normalized() * (delta.length - .4 * obj.matrix_world.to_scale().x)
        return middle - delta, middle + delta

    shoulders, waist = ends(parts("torso", 1)[0])
    chains = {"spine": [waist, shoulders, parts("head", 1)[0].matrix_world.translation]}
    for i, side in enumerate(("L", "R")):
        chains["arm." + side] = [*ends(parts("sleeve")[i]), parts("relaxed palm")[i].matrix_world.translation]
        chains["leg." + side] = [*ends(parts("thigh")[i]), parts("boot")[i].matrix_world.translation]
    for joint, limb in (("shoulders", "arm"), ("hips", "leg")):
        chains[joint] = [chains[limb + "." + side][0] for side in ("L", "R")]
    return {"Tobin": chains}
