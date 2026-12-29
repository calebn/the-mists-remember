# The Mists Remember

A gothic horror comic drawn from our party’s *Curse of Strahd* campaign. Each issue follows what the characters knew when the session ended.

## Issue 0 · The Hollow Farm Rescue

When the ground gives way at Hollow Farm, six travelers follow a rope into the dark. A boy lies still beside a lantern on a ledge far below.

[Read **The Hollow Farm Rescue** on Psychopomp Comics](https://psychopompcomics.com/comics/curse-of-strahd/issue0) · [Read all 26 pages here](Issues/000/)

[<img src="Issues/000/Cover.png" width="350" alt="A rope drops from a fence post into a chasm above a glowing lantern.">](Issues/000/)

## Issue 1 · Five Hours Left

[Read **Five Hours Left** on Psychopomp Comics](https://psychopompcomics.com/comics/curse-of-strahd/issue1) · [Read all 12 pages here](Issues/001/) · [Series](https://psychopompcomics.com/curse-of-strahd)

[<img src="Issues/001/Cover.png" width="350" alt="Five Hours Left. A red scarf blows through the iron gates of a moonlit manor.">](Issues/001/)

Every room in Daggerford is taken. The party settles for a dry hayloft. By the time the rain stops, a scarf has led them to a house with a warning written on the wall.

The [issue folder](Issues/001/) includes the published cover, pages, editable lettering and panel layout. The page grid measures 1024 × 1536. Each layout row gives its bottom edge followed by the horizontal positions of any vertical dividers. In the lettering files, a vertical bar indicates a line break.

## Making a comic from a session

Run the [script bake-off](Templates/Writers/README.md) to compare a close account of play with a story written for a newcomer. An independent judge reviews both. The editor combines them into one reading draft.

The [campaign bible](Campaign/README.md) records character decisions and what the party knows. The [production workflow](https://github.com/calebn/comic-workflow) handles script approval, Blender staging, continuity review and lettering. The [issue guide](Issue%20guide.md) covers scene transitions, the seven caption questions, and visual continuity. Start with the [story template](Templates/Story.md) and keep a [panel index](Templates/panels.tsv) during production.

### Reading the script

Copy the template to a private working folder and draft the pages under `## Reading draft`. Read the captions alone to hear the narrator’s voice. Then hide them to see whether the action still makes sense. These commands use Git, Python 3.12 and the standard library. The writing tools work without private asset access.

```sh
git submodule update --init Studio
python3 Studio/tools/read_story.py captions Templates/Story.md
python3 Studio/tools/read_story.py without-captions Templates/Story.md
PYTHONPATH=Studio/tools python3 -m unittest test_read_story
```

Replace the template path with your working draft when reviewing a script.

## Public editions

This repository contains selected releases and reusable production materials. Keep recordings, session notes, player references, unpublished drafts, proof files and access links in the separate production archive. For another issue, add only the released cover, numbered pages, lettering and layout in a new issue folder. Inspect the staged files before pushing.

## Production setup

Start any agent with [AGENTS.md](AGENTS.md). The links in `.agents/skills/` point to the pinned workflow and the series reviewers.

See the [project layout](Studio/Project%20layout.md) for source images, generated files, and the files each stage needs. Initialize the shared tools with `git submodule update --init Studio`. Run `./comic files` to check a public checkout or `./comic files --production` to include restored assets.

The [published issue](Issues/001/) contains 12 pages. The working reference is the 14-page third edition. Its draft closing state and incomplete release review remain separate from publication approval.

Start on macOS with Git, Python 3.12, [uv](https://docs.astral.sh/uv/), ImageMagick 7 and Poppler. A full restore needs a **read** grant on the private production Space. Keep it in your credential manager. Supply the access and secret keys to the process as `COMIC_ASSET_KEY` and `COMIC_ASSET_SECRET` through the credential manager. On the production Mac the launcher reads the existing Keychain item instead. Avoid saving credentials in this checkout or in shell history.

```sh
git clone https://github.com/calebn/the-mists-remember.git
cd the-mists-remember
./comic setup
```

Setup checks out the pinned workflow, installs the locked environments, restores the three private directories and runs the production doctor. A matching page proof verifies lettering and composition. The doctor reports the handoff and Blender environment separately.

| Command | Purpose |
| --- | --- |
| `./comic doctor` | Compare the public identity guide with the restored profiles, check staging and reletter the reference page. |
| `./comic proof 09` | Compare a specific page with the saved artwork. |
| `./comic ready S01-105` | Read the profiles and staging clearance for a panel. |
| `./comic blender` | Install the separate Python 3.13 staging environment on Apple Silicon. |
| `./comic run --help` | Show all commands. Paths passed to `run` are relative to Studio. |
| `./comic restore` | Fetch the campaign's asset versions in a clean Studio. Save local changes first. |
| `./comic save` | Upload changed private assets and update the public asset manifest after success. Requires write access. Review and commit the manifest separately. |

The [Studio submodule](https://github.com/calebn/comic-workflow) records the code version. [Campaign/assets.lock](Campaign/assets.lock) pins the Art, Examples and Issues directories through DVC. [Production settings](Campaign/production.json) select the active edition, proof page, and storage destinations. No keys belong in those files. Change [Identity.json](Campaign/Identity.json) and its restored copy together. Review every new reference path before committing publicly.

To update an existing production checkout, save the current workspace first. Pull the campaign's changes and rerun `./comic setup`. If the doctor reports a mismatch, keep the edited workspace and compare it with a fresh checkout. Never use a forced clean in Studio. It contains ignored working files. Use an independent backup for raw sessions, private inputs outside the three asset directories, and any unfinished local changes.

### Prepare a shot packet

Run these commands from the campaign root in a hydrated checkout. For a staged panel, set `panel` to its ID and `work` to a new private directory. The first command runs the active edition's readiness checks and writes a starter file. It preserves an existing draft.

```sh
./comic packet "$panel" --draft --out "$work"
```

Edit `$work/view.json` against the cleared camera and [pose brief](Issue%20guide.md#at-the-board-and-again-on-the-ink). Keep the panel and render digest. Condense the take to one visible action, specify the style and describe each actor's visible appearance. Include anatomical sides, occlusion and contacts where they matter. Remove names of offscreen speakers and owners.

For each actor, list visible trait keys from [Identity.json](Campaign/Identity.json) in `traits`. Keep the portrait first in `references` and choose the registered studies needed for this angle. The prompt uses your appearance wording. The packet keeps the selected trait values and full guides for review. For a contact detail, add a top-level `contacts` object mapping the item key to an exact PNG path from its reviewed handling views.

```sh
./comic packet "$panel" --view "$work/view.json" --pose "$work/pose.json" --out "$work"
```

Omit `--pose` if the matching `.pose.json` sits beside the indexed shot. The command rechecks readiness and verifies the pose against the Blender file. After a successful run, use `prompt.txt` and attach the images in `packet.json`'s `references` order. Rebuild after any input changes. Keep the packet private because it records local paths and review evidence. The command stops before image generation.

#### Local rendering inputs

Add optional scene fields to the view. Use `scene_setting` and `scene_lighting` for short descriptions and `scene_has_candle` for a JSON boolean. Each actor can provide `hood_state` (`none`, `lowered` or `raised`), `expression` and `visible_props` (distinct prop keys). An empty list means the shot shows none. Omit unknown fields. The lighting and expression default to the shot light and the Director's acting cue when present.

The packet exposes the scene fields at the top level and the actor fields under `actors_meta`. Use `selected_traits` for the visible identity checks. Review omissions against the camera. The complete `contacts` record includes hidden and offscreen items. Only `contact_references` lists the selected detail images. The packet identifies the approved `camera_reference`, optional `lit_guide` and `pose_brief`, and separate `pose_axes` for the head, chest and hips.

Keep `prompt.txt` for the image-reference workflow. A local renderer must validate the metadata against its own prompt rules and match the shot to its projected masks and camera. These fields alone do not establish a new rig's clearance.

For an MPFB scene without shot notes, append `--actors` and the visible rig names to the pose brief command. Use the actor name with or without the `MPFB_` prefix. Check the result against the camera before accepting a migrated pose. A new Blender file still needs its own staging review.

### Verify the campaign

[Direction](Campaign/Direction.md) records the approved visuals, prop checks, scene examples and delivery conventions. [Style](Campaign/style.json) sets credits, lettering, palette and the existing reader route. [Production settings](Campaign/production.json) identify the cast model, example and archived editions. Keep new editions outside the archive list.

The [campaign rules](Campaign/rules/) run inside the pinned workflow. Use `costume.py` for ownership and carried states, `staging.py` for pose checks and render evidence, `details.py` for rigid projections and `review.py` for the artist's observations. The [hat reference generator](Campaign/hat_sheet.py) runs from Studio. Treat these files as executable code. Inspect changes before running a checkout from another source.

After setup, run the checks from the campaign root.

```sh
./comic doctor
(
    cd Studio
    .lettering/bin/python -B -m unittest discover -s tools
    PYTHONPATH=tools .lettering/bin/python -B -m unittest discover -s ../Campaign/tests
)
```

### Preview and delivery

For a requested private preview, install both browsers with `Studio/.lettering/bin/python -m playwright install chromium webkit`. Run `./comic preview check` locally. A hosted preview also needs the separate preview Keychain item. Preview expiration applies only to the temporary Space. The production Space is versioned. Keep preview receipts local and publish finished pages only after approval.
