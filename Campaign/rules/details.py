from .costume import DETAILS, SHIELD_SOURCES, held_sunrise, check_cast as check_cast
from .staging import HORN_SOURCES, upturned_horns

OWNERS = {
    **DETAILS,
    "Ru": "horns",
    "Wulfric": "pendant",
    "Krustus": "hat",
    "Garrik": "cog",
}


def needs_guide(owner, pose):
    return owner in OWNERS and (
        owner != "Krustus" or pose.get("hat", {}).get("socket") != "off"
    )


def archive_pose(pose, change):
    if "pendant" in change:
        pose["pendant"] = change["pendant"]


def renderer(job):
    if job["who"] == "Wulfric" and held_sunrise(job["shot"]):
        return "held_sunrise.py"
    if job["who"] == "Ru" and upturned_horns(job["shot"]["cast"]):
        return "ru_horn_render.py"
    if job["who"] == "Regnor" and job["shot"]["cast"]["Regnor"].get("shield_model"):
        return "shield_model.py"
    return "costume_render.py"


def assets(models_dir, sha):
    files = [
        "rigid_render.py",
        "rigid_pose.py",
        "hat_pose.py",
        "continuity.py",
        "Rigid/Fittings.blend",
        "Party.blend",
        "Hat of Vermin/Hat of Vermin.blend",
    ]
    return {f: sha(models_dir / f) for f in files}


def costume_pass(archived, owner, shot=None):
    if owner == "Wulfric" and shot and shot.get("sunrise_bearer") == owner:
        return False
    return owner in DETAILS or (owner == "Wulfric" and not archived)


def projection(archived, owner, shot, files, models_dir, sha):
    refs = files
    if owner == "Wulfric" and held_sunrise(shot):
        refs = refs | {"held_sunrise.py": sha(models_dir / "held_sunrise.py")}
    if costume_pass(archived, owner, shot):
        refs = {
            **files,
            **{
                f: sha(models_dir / f)
                for f in ("wardrobe.py", "costume_render.py", "keepsakes.py")
            },
        }
    if owner == "Regnor" and shot["cast"][owner].get("shield_model"):
        refs = refs | {name: sha(models_dir / name) for name in SHIELD_SOURCES}
    detail_shot = shot
    if owner == "Ru" and upturned_horns(shot["cast"]):
        refs = refs | {name: sha(models_dir / name) for name in (*HORN_SOURCES, "ru_horn_render.py")}
    if owner != "Ru" and upturned_horns(shot["cast"]):
        cast = {**shot["cast"], "Ru": dict(shot["cast"]["Ru"])}
        cast["Ru"].pop("horn_model")
        detail_shot = {**shot, "cast": cast}
    if owner != "Regnor" and "shield_model" in shot["cast"].get("Regnor", {}):
        cast = {**detail_shot["cast"], "Regnor": dict(detail_shot["cast"]["Regnor"])}
        cast["Regnor"].pop("shield_model")
        detail_shot = {**detail_shot, "cast": cast}
    return detail_shot, refs


def check_design(models_dir, load, sha):
    rigid = models_dir / "Rigid"
    data = load(rigid / "approval.json")
    if (
        data.get("status") != "approved"
        or data.get("bands_per_horn") != 3
        or data["library"] != sha(rigid / "Fittings.blend")
        or data["sheet"] != sha(rigid / "Turnaround.png")
    ):
        raise ValueError("Review Ru’s revised model and turnaround")
