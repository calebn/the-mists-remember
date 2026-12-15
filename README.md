# The Mists Remember

A gothic horror comic drawn from our party’s *Curse of Strahd* campaign. Each issue follows what the characters knew when the session ended.

[Read **Five Hours Left** on Psychopomp Comics](https://psychopompcomics.com/comics/curse-of-strahd/issue1) · [Read all 12 pages here](Issues/001/) · [Series](https://psychopompcomics.com/curse-of-strahd)

[<img src="Issues/001/Cover.png" width="350" alt="Five Hours Left. A red scarf blows through the iron gates of a moonlit manor.">](Issues/001/)

## Issue 1 · Five Hours Left

Every room in Daggerford is taken. The party settles for a dry hayloft. By the time the rain stops, a scarf has led them to a house with a warning written on the wall.

The [issue folder](Issues/001/) includes the published cover, pages, editable lettering and panel layout. The page grid measures 1024 × 1536. Each layout row gives its bottom edge followed by the horizontal positions of any vertical dividers. In the lettering files, a vertical bar indicates a line break.

## Making a comic from a session

The [issue guide](Issue%20guide.md) covers scene transitions, the seven caption questions, and visual continuity. Start with the [story template](Templates/Story.md) and keep a [panel index](Templates/panels.tsv) during production.

### Reading the script

Copy the template to a private working folder and draft the pages under `## Reading draft`. Read the captions alone to hear the narrator’s voice. Then hide them to see whether the action still makes sense. These commands use Python 3.10 or later and the standard library.

```sh
python3 tools/read_story.py captions Templates/Story.md
python3 tools/read_story.py without-captions Templates/Story.md
python3 -m unittest discover -s tools
```

Replace the template path with your working draft when reviewing a script.

## Public editions

This repository contains selected releases and reusable production materials. Keep recordings, session notes, player references, unpublished drafts, proof files and access links in the separate production archive. For another issue, add only the released cover, numbered pages, lettering and layout in a new issue folder. Inspect the staged files before pushing.
