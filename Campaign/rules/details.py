from .costume import DETAILS, SHIELD_SOURCES, check_cast as check_cast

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
    if owner != "Regnor" and "shield_model" in shot["cast"].get("Regnor", {}):
        cast = {**shot["cast"], "Regnor": dict(shot["cast"]["Regnor"])}
        cast["Regnor"].pop("shield_model")
        detail_shot = {**shot, "cast": cast}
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
