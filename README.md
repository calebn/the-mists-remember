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
