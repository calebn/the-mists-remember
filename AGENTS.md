# The Mists Remember

## Agent setup

Follow the [shared instructions for any agent](Studio/AGENTS.md#using-any-agent). If your tool cannot load skills by name, open the linked files directly. The [production settings](Campaign/production.json) list required comic skills. Run `./comic files` from this directory to check their links. Keep the separate personal transcript workflow private.

## Choose the workflow

- **Recording, transcript or recap** — Use `$dnd-session-transcript` from `~/.agents/skills/dnd-session-transcript/SKILL.md`. Read its private `campaign.md` for the roster, voice references and publishing destinations. Use the ShareCut checkout’s `.agents/skills/` for speaker attribution and transcript refinement. Record all eight stages in the session’s private `workflow-status.md`. If the personal skill is missing, restore it from the private agents repository. Keep the transcript skill and its campaign settings outside this public checkout.
- **Comic script, artwork or review** — Use `$campaign-comic` from the [pinned Studio skill](Studio/Skills/campaign-comic/SKILL.md). Prefer this version over a global installation. For a comic-only request, use the existing verified session material without republishing the recap.
- **Recording through comic** — Run the transcript workflow first. Use the verified focused transcript, recap and synced chat when available as evidence for the script. Check open questions in the stage report and keep uncertain details out of established events. Get explicit approval of the script before staging.

Before presenting each script revision, have the Director of Photography run the [DP review](Issue%20guide.md#dp-review) on the reading draft. Record the result in the [private review table](Templates/Story.md#dp-review). Repeat the review on affected cuts after changes.

## Comic production

For Issue 3 and every later issue, use the updated Studio pin in a separate checkout from the Issue 2 relayout. Keep that relayout on its existing checkout and pin. After exact script approval and before camera commitments or blocking, require [page and sequence design](Issue%20guide.md#page-composition). Carry the selected frames and reader intent through direction, photography, ink and proof.

During source review, log every new NPC, character and creature, including unnamed figures and mobs, in the [private cast register](Templates/Story.md#new-cast). After script approval, require a [full 3D model and perspective studies](Issue%20guide.md#new-cast) for each before blocking. Verify existing assets before reuse. Recheck new forms and distinct variants.

For new and returning cast, follow the [model and pose checks](Issue%20guide.md#model-and-pose-checks) after script approval and again in the shot camera. Keep the [private model and pose record](Templates/Story.md#model-and-pose-record) with the issue. Carry unresolved angles and contacts into direction and review. Hold affected ink until the exact pose clears.

Run the [script bake-off](Templates/Writers/README.md) during story parsing and writing. Require independent transcript and reader scripts, a separate judge and one synthesis. Record the [private results](Templates/Story.md#script-bake-off) and follow the revision rules before presenting the reading draft.

Before drawing a posed figure, include the [camera pose brief](Issue%20guide.md#at-the-board-and-again-on-the-ink) and the approved render. Reblock new turns and grips. Compare head, chest, hips and contacts independently on the ink.

Apply [the repeat-revision checks](Issue%20guide.md#prevent-repeat-revisions) during planning, blocking, inking and repairs. Test a recurring treatment on a difficult example before extending it. Reconcile the exact panel list and check the final composite before closing a batch.

Require all three [art reviews](Issue%20guide.md#mandatory-art-reviews) before accepting ink, studies, standalone art or covers. For character art, prepare [Hair and Makeup](Campaign/skills/hair-makeup/SKILL.md) and [Wardrobe](Campaign/skills/wardrobe/SKILL.md) before painting. Require [separate appearance sign-offs](Issue%20guide.md#character-appearance) from the Identity reviewer on the current proof before accepting ink.

For generated art, run the [Image Deslop pass](Issue%20guide.md#image-deslop) with [$image-deslop](Campaign/skills/image-deslop/SKILL.md) on the current clean image, after repairs and on the final composite at reading size. Keep the blind census independent. Include studies, covers and standalone artwork. Keep finish findings separate from Script Supervisor continuity checks. This pass cannot approve the script, staging or release.

For an encounter, assign a Fight Choreographer during source parsing. Follow the [combat workflow](Issue%20guide.md#fight-choreography) and fill the [private encounter record](Templates/Story.md#fight-choreography). Choose coverage before scripting. Run the [montage and pacing pass](Issue%20guide.md#montage-and-pacing-pass) before presenting each draft. Recheck the approved sequence at blocking, clean art and phone size. For continuing fights, reconcile the last confirmed positions and unresolved actions before writing the next issue.

For every new or revised reading draft, run the [sequence continuity task](Issue%20guide.md#sequence-continuity) while parsing the session and again before presenting the script. Use the private section in [the story template](Templates/Story.md#sequence-continuity) for the results. Add that section to older drafts. Carry the open checks into direction, photography, and final review.

Start by reading [the campaign bible](Campaign/README.md), [series direction](Campaign/Direction.md), [identity profiles](Campaign/Identity.json), [issue guide](Issue%20guide.md) and [production settings](Campaign/production.json). These files distinguish published events, character theories, unresolved conflicts and the active working edition.

For production, run `./comic doctor`. For an uninitialized checkout, run `./comic setup` first. Use the Studio folder as the working root for the skill. Keep publisher pages and the draft edition separate. Public readers can use the writing tools and published pages without production access. If private access is missing, specify the assets needed. Never substitute a different character, prop, location, or unapproved release.

For a new issue, establish the last approved handoff, session evidence and spoiler cutoff. Keep table sources in a separate private session archive. If a closing state is still a draft, preserve its uncertainties and resolve the handoff before carrying it forward. Present the complete script to the user and wait for explicit approval of that revision before staging. Require the Director, Script Supervisor, photography check, small proof, independent reviews and judge. Keep every recheck tied to the actual file. Enduring character changes belong in both identity copies and the campaign decision notes. Verify them before saving.

Follow the [project layout](Studio/Project%20layout.md) for new sources, generated files and releases. Run `./comic files --production` before moving assets and after saving. Check any missing paths against the intended moves. Use `./comic save` for the private workspace after a production checkpoint. Review the resulting DVC pointers. Commit only deliberate public changes. Keep recordings, transcripts, table identities, source artwork, unapproved pages, signed links, temporary credentials, preview records and private Git history out of this public repository. Never force-add an ignored path. Public publication requires a separate instruction.

Keep lettering, credits and reader paths in [style.json](Campaign/style.json). Edit [campaign rules](Campaign/rules/) and their [tests](Campaign/tests/) here. Run both suites in the [verification guide](README.md#verify-the-campaign) before updating the Studio pin.
