"""Build an auditable prompt and image reference packet for one indexed panel."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = ROOT / "Studio"


def read_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")
    return value.strip()


def local(base, name):
    name = text(name, "path")
    path = (base / name).resolve()
    if not path.is_relative_to(base.resolve()) or not path.is_file():
        raise ValueError(f"Missing or invalid file: {name}")
    return path


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def cleared_shot(panel):
    result = subprocess.run(
        [ROOT / "comic", "ready", panel], stdout=subprocess.PIPE, text=True, check=True
    )
    decoder = json.JSONDecoder()
    proof, end = decoder.raw_decode(result.stdout.lstrip())
    rest = result.stdout.lstrip()[end:].lstrip()
    guides = decoder.raw_decode(rest)[0] if rest.startswith("{") else {}
    if proof["brief"]["panel"] != panel:
        raise ValueError("Readiness check returned another panel")
    return proof, guides


def draft(panel, proof, identity):
    brief = proof["brief"]
    return {
        "panel": panel,
        "render": brief["render"],
        "action": brief["take"],
        "style": "",
        "actors": {
            name: {
                "appearance": "",
                "traits": [],
                "references": identity[name]["references"][:2],
            }
            for name in brief["visible"]
        },
    }


def scene_metadata(view, shot):
    result = {}
    if "scene_setting" in view:
        result["scene_setting"] = text(view["scene_setting"], "scene_setting")
    light = view.get("scene_lighting", shot.get("environment", {}).get("light"))
    if "scene_lighting" in view or isinstance(light, str) and light.strip():
        result["scene_lighting"] = text(light, "scene_lighting")
    if "scene_has_candle" in view:
        if not isinstance(view["scene_has_candle"], bool):
            raise TypeError("scene_has_candle must be a boolean")
        result["scene_has_candle"] = view["scene_has_candle"]
    return result


def actor_metadata(name, actor, direction):
    result = {}
    if "hood_state" in actor:
        if actor["hood_state"] not in ("none", "lowered", "raised"):
            raise ValueError(f"Invalid hood_state for {name}")
        result["hood_state"] = actor["hood_state"]
    acting = direction.get("acting", {}).get(name, {})
    expression = actor.get("expression", acting.get("expression"))
    if "expression" in actor or isinstance(expression, str) and expression.strip():
        result["expression"] = text(expression, f"{name} expression")
    if "visible_props" in actor:
        props = actor["visible_props"]
        if not isinstance(props, list):
            raise TypeError(f"{name} visible_props must be a list")
        keys = [text(key, f"{name} prop") for key in props]
        if len(set(keys)) != len(keys):
            raise ValueError(f"Duplicate visible prop for {name}")
        result["visible_props"] = keys
    return result


def build(panel, view_path, proof, guides, pose_override=None):
    production_path = ROOT / "Campaign/production.json"
    identity_path = ROOT / "Campaign/Identity.json"
    production = read_json(production_path)
    edition = (STUDIO / text(production["edition"], "edition")).resolve()
    if not edition.is_relative_to(STUDIO.resolve()):
        raise ValueError("Invalid edition path")
    index = local(edition, "panels.tsv")
    with index.open(encoding="utf-8", newline="") as source:
        matches = [
            row
            for row in csv.DictReader(source, delimiter="\t")
            if row.get("panel_id") == panel
        ]
    if len(matches) != 1:
        raise ValueError(f"Panel {panel} must occur exactly once")
    row = matches[0]
    shot_path = local(edition, row.get("shot_file"))
    if shot_path.suffix != ".json":
        raise ValueError("Shot file must be JSON")
    shot = read_json(shot_path)
    camera = shot.get("camera", {})
    pixels = camera.get("pixels")
    if (
        not isinstance(pixels, list)
        or len(pixels) != 2
        or any(type(x) is not int or x <= 0 for x in pixels)
    ):
        raise ValueError("Shot camera must specify positive pixel dimensions")
    image = local(edition, str(shot_path.with_suffix(".png").relative_to(edition)))
    pose_path = (
        pose_override.resolve(strict=True)
        if pose_override
        else shot_path.with_suffix(".pose.json")
    )
    pose = None
    if pose_path.exists():
        pose = read_json(pose_path)
        blend_path = local(
            edition, str(shot_path.with_suffix(".blend").relative_to(edition))
        )
        if pose.get("blend_sha256") != digest(blend_path):
            raise ValueError("Pose does not match indexed blend")
    else:
        pose_path = None
    identity = read_json(identity_path)
    view_path = view_path.resolve(strict=True)
    view = read_json(view_path)
    if view.get("panel") != panel:
        raise ValueError("View panel must match requested panel")
    brief = proof["brief"]
    if (
        brief["reference"] != image.relative_to(edition).as_posix()
        or view.get("render") != brief["render"]
        or digest(image) != brief["render"]
    ):
        raise ValueError("View must match the cleared camera render")
    action = text(view.get("action"), "action")
    style = text(view.get("style"), "style")
    actors = view.get("actors")
    if not isinstance(actors, dict):
        raise TypeError("actors must be an object")
    declared = text(row.get("identity_cast"), "identity_cast")
    names = (
        [] if declared == "none" else [text(n, "actor") for n in declared.split(",")]
    )
    if (
        len(set(names)) != len(names)
        or set(names) != set(actors)
        or set(names) != set(brief["visible"])
    ):
        raise ValueError("View actors must exactly match identity_cast")
    bipeds = set(names) - {"VI"}
    if bipeds and not pose:
        raise ValueError("Pose is required for biped cast")
    if pose and set(pose.get("actors", {})) != bipeds:
        raise ValueError("Pose must cover every biped in identity_cast")
    references = []
    descriptions = []
    selected = {}
    roles = []
    for name in names:
        record = identity.get(name)
        actor = actors[name]
        if not isinstance(record, dict) or not isinstance(actor, dict):
            raise TypeError(f"Invalid actor: {name}")
        appearance = text(actor.get("appearance"), f"{name} appearance")
        traits, refs = actor.get("traits"), actor.get("references")
        if (
            not isinstance(traits, list)
            or not traits
            or not all(isinstance(t, str) and t for t in traits)
            or len(set(traits)) != len(traits)
        ):
            raise ValueError(f"Invalid traits for {name}")
        if (
            not isinstance(refs, list)
            or not refs
            or not all(isinstance(r, str) and r for r in refs)
            or len(set(refs)) != len(refs)
        ):
            raise ValueError(f"Invalid references for {name}")
        if not record.get("references") or refs[0] != record["references"][0]:
            raise ValueError(f"{name} portrait must be the first reference")
        registry_traits = record.get("traits", {})
        selected[name] = {}
        for trait in traits:
            entry = registry_traits.get(trait)
            if not isinstance(entry, dict):
                raise TypeError(f"Unknown trait {name}.{trait}")
            selected[name][trait] = {
                "value": text(entry.get("value"), "trait value"),
                "guide": text(entry.get("guide"), "trait guide"),
            }
        role_numbers = []
        for ref in refs:
            if ref not in record.get("references", []):
                raise ValueError(f"Reference not registered for {name}: {ref}")
            path = local(STUDIO, ref)
            if path not in references:
                references.append(path)
            role_numbers.append(str(references.index(path) + 1))
        descriptions.append(f"{name}: {appearance}")
        roles.append(
            f"Reference {', '.join(role_numbers)}: {name} identity and appearance."
        )
    contact_refs = {}
    for key, ref in view.get("contacts", {}).items():
        item = proof["handling"]["items"][key]
        if ref not in item["view"].replace(" and ", "; ").split(
            "; "
        ) or not ref.endswith(".png"):
            raise ValueError(f"Unreviewed contact view for {key}")
        references.append(local(edition, ref))
        contact_refs[key] = str(references[-1])
        roles.append(
            f"Reference {len(references)}: {key} contact only. {item['contact']}"
        )
    lit = None
    if guides.get("lit"):
        references.append(local(edition, guides["lit"]))
        lit = str(references[-1])
        roles.append(f"Reference {len(references)}: light and shadow only.")
    references.append(image)
    roles.append(
        f"Reference {len(references)}: indexed camera frame for exact composition, perspective, and placement."
    )
    facing = []
    if pose:
        pose_actors = pose.get("actors")
        for name, record in pose_actors.items():
            axes = record.get("axes", {})
            parts = []
            for axis in ("Hips", "Chest", "Head"):
                item = axes.get(axis, {})
                direction = text(item.get("facing"), "pose facing")
                view_direction = text(item.get("view"), "pose view")
                if direction not in (
                    "left",
                    "right",
                    "depth",
                ) or view_direction not in (
                    "toward camera",
                    "away from camera",
                    "profile",
                ):
                    raise ValueError("Invalid pose axis")
                parts.append(f"{axis.lower()} {direction} ({view_direction})")
            facing.append(f"{name}: " + ", ".join(parts))
    sections = [
        (
            f"Create one finished, unlettered comic panel at {pixels[0]}:{pixels[1]}. "
            "Match the indexed camera framing, perspective, poses and crop. "
            "Draw only the listed cast. Use portraits for likeness and studies for clothing and fittings. "
            "Keep the art edge to edge, free of captions, borders and speech balloons."
        ),
        f"Action: {action}",
        *descriptions,
        *facing,
        f"Style: {style}",
        *roles,
    ]
    prompt = "\n".join(sections) + "\n"
    scene = scene_metadata(view, shot)
    metadata = {
        name: actor_metadata(name, actors[name], brief["direction"]) for name in names
    }
    scoped = [prompt, *scene.values()]
    for actor in metadata.values():
        scoped.extend([actor.get("expression", ""), *actor.get("visible_props", [])])
    drawing_text = "\n".join(value for value in scoped if isinstance(value, str))
    for name in identity.keys() - set(names):
        if re.search(rf"\b{re.escape(name)}\b", drawing_text, re.IGNORECASE):
            raise ValueError(f"Prompt names off-camera character {name}")
    evidence = [
        production_path,
        index,
        view_path,
        shot_path,
        identity_path,
        ROOT / "Campaign/README.md",
        ROOT / "Campaign/Direction.md",
        ROOT / "Issue guide.md",
        *references,
    ]
    if pose_path:
        evidence.extend([pose_path, blend_path])
    hashes = {str(p.resolve()): digest(p) for p in evidence}
    packet = {
        "panel": panel,
        **scene,
        "actors_meta": metadata,
        "contacts": proof.get("handling", {}).get("items", {}),
        "contact_references": contact_refs,
        "lit_guide": lit,
        "camera_reference": str(image),
        "pose_brief": str(pose_path) if pose_path else None,
        "pose_axes": {name: data["axes"] for name, data in pose["actors"].items()}
        if pose
        else {},
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "direction": brief["direction"],
        "take": brief["take"],
        "references": [str(p) for p in references],
        "evidence_sha256": hashes,
        "selected_traits": selected,
    }
    return prompt, packet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel")
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument(
        "--draft", action="store_true", help="Write a starter view for the cleared shot"
    )
    inputs.add_argument("--view", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pose", type=Path)
    args = parser.parse_args()
    try:
        proof, guides = cleared_shot(args.panel)
        if args.draft:
            view = draft(args.panel, proof, read_json(ROOT / "Campaign/Identity.json"))
            args.out.mkdir(parents=True, exist_ok=True)
            with (args.out / "view.json").open("x", encoding="utf-8") as target:
                target.write(json.dumps(view, indent=2, ensure_ascii=False) + "\n")
            return 0
        prompt, packet = build(args.panel, args.view, proof, guides, args.pose)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "prompt.txt").write_text(prompt, encoding="utf-8")
        (args.out / "packet.json").write_text(
            json.dumps(packet, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.CalledProcessError,
        AttributeError,
    ) as error:
        print(f"shot packet: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
