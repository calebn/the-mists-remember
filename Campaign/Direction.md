# The Mists Remember campaign direction

Read this with the [shared comic skill](../Studio/Skills/campaign-comic/SKILL.md) in the hydrated Studio. Run production commands from `Studio/`. See the [Studio setup](../Studio/README.md) and the [issue guide](../Issue%20guide.md).

## Story and evidence

Use concrete third-person past tense for captions. Leave room for the party's humor and for action to carry a beat without narration. Apply the seven caption questions in the issue guide.

For a recurring object, check the [starting assignments](../Studio/Art/Models/Visible%20props.md) before looking at its last illustration. Track the owner, current holder, and visible transfer. Keep table jokes, reported opinions, and explicitly stated thoughts distinct. Put speculation in its speaker's voice. Limit clues and locations to what the players knew at this point. Crop closer when the source leaves the surroundings uncertain.

## Character and costume references

Use the [approved party heights](README.md#the-company) from Issue 002 onward. Use the private Party heights lineup for comparison. Set `height_inches` to 68 in each new Krustus cast entry so both the board and hat projection match the 5′8″ rig. Measure at the crown. Keep earlier editions at their original scale. Recheck the punch at the dent on the new mark.


Follow the [new cast workflow](../Issue%20guide.md#new-cast) for NPCs, characters and creatures as they appear. Keep full 3D models and perspective studies together under the private Studio `Art/Models/` library. Use stable names across issues and match each study to its model version. Check for an existing approved design before building a new one.

Apply the [model and pose checks](../Issue%20guide.md#model-and-pose-checks) to returning cast too. Use the private [cast gallery](../Studio/Art/Models/Atelier/Index.html), [study limits](../Studio/Art/Models/Atelier/Review/Scope.md) and [file checks](../Studio/Art/Models/Atelier/Review/Checks.json) alongside the pinned party model. Use the shared lineup for scale and individual views for construction. Keep the production master pinned until separately approved. Carry open findings into the shot brief.

For example, check Garrik’s outer beard fittings against his portrait and keep the larger strap cog separate. The matching far link is inferred. Lower his chin over the book and check both fittings against the cowl and its piping. Allow the cowl to hide a link. Inspect the geometry underneath. For Wulfric, check his jaw above the standing collar during a stair turn and both hands on [Silverthorn](#silverthorn--silver-ivory-lunar) at its approved size.

Use the [repeat-revision checks](../Issue%20guide.md#prevent-repeat-revisions) when choosing the first view of a recurring design, comparing it across scenes and repairing a group of panels. Keep feature-specific evidence with the existing reviews.

Start with the [identity registry](Identity.json) and the [character cards](../Studio/Art/Characters/Identity.html). Use the [pinned party model](../Studio/Art/Models/Party.blend), [posing guide](../Studio/Art/Models/Posing%20guide.md), [costume sheet](../Studio/Art/Models/Rigid/Costumes.png), and [mounting rules](../Studio/Art/Models/Rigid/README.md). Check the projected layer and the finished ink for the registered rigid features. Stage any cropped or reflected character in the shot before painting.

- **Ru.** Turn the head bone so both horns follow their mounts. Trace each horn from its broad root through the backward sweep and dip to a slender upturned point. Use the [24 views](../Studio/Art/Models/Rigid/Ru%20upturn%20v2/Turnaround.png) and the [source portrait](../Studio/Art/Sources/Ru.jpeg). The original turnaround misses the final upward curve. Set `"horn_model": "upturn-v2"` on Ru in new shot specifications and verify the projection. Compare the silhouette at phone size and name any occlusion. Check all three bands on a fully exposed horn. At the window in 9.6 the far tip clears the braid. Hair, gold bands, and highlights must read clearly at proof size without suggesting another tip. Use one patterned scarf. In the [earring study](../Studio/Art/Characters/Ru%20earrings.png), each exposed ear has two gold coins at the lobe and a small red drop toward the tip. Track the pair behind the jaw in an upward view. Hair can hide them. Keep braid ornaments and scarf fringe distinct. For Ru’s finger cymbals, put one loop on her thumb and one on her middle finger. The domed backs face the finger pads. Show a gap between the opposing cups before the beat. At contact the open faces close together, with the two rims aligned around a single seam. Reject side-by-side discs that touch at just one point. The rig's hoop marks ear position. In 4.1 her reaching right hand shows its back with the thumb above. Recheck the hand when the view changes. In the earlier 9.6 art, inspect the arm at the curtain and the hook behind her head at full resolution.
- **Aethelgard.** Keep one quiver. In the approved rear view, the bow sits outside the quiver on screen left. Compare front, profile, and rear views. At phone size, check the cloak overlap, especially in 12.4. The old stair shot 08-04-v02 has the accessories on the opposite shoulder. Use it for actor placement. Track the hood and ragged banner separately. Her Tattered Banner is a handkerchief-sized piece of loose red cloth. Use the Issue 2 letter comparison as the size reference. The cloth body measures 20.4 × 25.8 cm before the ragged ends, just larger than the 18 × 24.2 cm letter. Keep this size in wide shots. Leave out the pole, staff, finial and stand. In the wind scene, the folds gather at her fingers and open toward the torn edge. Keep the spread raven and the shield with a keep visible. Only Ru’s scarf flies away.
- **Krustus.** Compare the nose in profile with the side study. Look for a broad, freckled tip and a fleshy nostril wing. Match the portrait’s wiry silver-gray beard. A rounded silhouette still needs a ragged edge with wisps at different lengths. Reject an evenly trimmed beard. It is wider than it is long, full at the cheeks and rounded just below the chin. Keep the moustache distinct. Check the silhouette in profile and with his chin down. Reject chest-length points in older references. His clothes show years of mending. Follow the [wardrobe study](../Studio/Art/Characters/06%20Krustus%20Krandle.png) for one heavy rust-red wool mantle. The patched corner trails at his right when he stands. Let that corner fray and show a few loose threads at a cuff. Keep the rest of the sewn edge continuous through the folds. The brown tunic has a small tear at the hem and the trousers have a repaired knee. Avoid repeated points along every fold. The worn Hat of Vermin has one barred feather, berries, a tooth, and a tree charm on his right. Keep the stone crest in hand when shown. Leave the cloth neckline free of pendants and buckled straps. Use the [eight-angle reference](../Studio/Art/Models/Hat%20of%20Vermin/Reference.png). To rebuild the sheet from its renders with the lettering environment active, run `python3 ../Campaign/hat_sheet.py` from Studio. The [sheet layout script](hat_sheet.py) lives with the campaign.
- **Wulfric.** Keep his broad black hat plain. Match the [portrait](../Studio/Art/Characters/03%20Wulfric%20Lucifer.png) at the jaw, ear and nape. The stiff black standing collar rises above the separate shoulder capelet. Reject a rolled cowl or a low neckline. Follow the sheet’s overlapping black cloth from the collar seam over the shoulder. The folds shift with the arm and end in intact sewn edges. Keep the sleeve distinct. A smooth rigid dome needs repair even when the collar passes. The starting keepsake is the Wolf's Tooth. Preserve the printed medallion and light for historical review. Consult the keepsake register for the distinction between the printed scene and the checked starting assignments. In 3.9 trace the door hand to its sleeve and account for his other hand in his pocket.
- **Regnor.** The starting keepsake is the Sunrise Medallion. Check it separately from the hand-and-eye emblem on the shield. Match the [Regnor character sheet](../Studio/Art/Characters/04%20Regnor%20Toebor.png) for his ivory cloak with sewn navy-trimmed edges. The hood hangs down at his nape, and the clasp sits at his throat. Follow the shield review below.
- **Garrik and VI.** Follow the original portrait for the sweep of black hair behind the ears to the nape. The compact beard falls in broad downward locks with a slight bend at the tips. Keep the moustache legible. Check the side and back as well as the front and reject tight coils on both head and beard. Preserve the small gold beads in the outer beard locks when visible. His original portrait shows a short link under the near bead. A matching link on the far side is a modeling interpretation. Garrik's strap cog sits on his right, and the book opens toward him to read. VI has five legs. Keep five separate contact points when the silhouette announces the leg count, and include VI in the 3D cast when visible.

Other travelers start with intact clothing. Distinguish temporary water or dirt from damage, and track actual damage through repair. A cloak edge, banner, and scarf fringe belong to separate pieces.

**Hat fit.** Follow the last scripted hat action through the next cuts until another action changes it. Use the portrait default only in the absence of an active change. Wulfric’s plain brim tips forward over the brow with the pointed ear still distinct in profile. Use the hatted inset on his character sheet. Krustus’s felt settles close to the hair above the ears while the front lifts clear of his brows. Use his source portrait. Compare both brim-to-brow and brim-to-ear positions in the shot camera and ink. Record pushed-back, tilted, held and removed states against their establishing action, including through occlusion.

For the [character continuity check](../Studio/Skills/campaign-comic/references/character-state.md), use `Ru.scarf` with `worn` or `off`, `Regnor.shield` with `carried`, `raised`, `stowed` or `set-aside`, and `Krustus.hat` with `Head`, `Hand.R`, `Hand.L` or `off`. The series rules compare those fields with the rig when declared.

## Regnor's shield review

Read the shot state before painting. Include the matching view of the shield in the art request. For a rear view of the stowed shield preserve its blue face and palm emblem outside the cloak. For a rear view of the carried shield show only the visible plain back or rim by his left forearm. Keep its angle tied to the pose.

On the independent staging pass compare the projected guide and the actual ink. When the frame includes `shield`, record `shield.state` from that frame, `shield.visibility` as `visible`, `hidden` or `mismatch`, and specific `shield.evidence` in `staging.json`. Name the crop edge, body or fabric hiding it. A clear stretch of bare cloak where the guide shows a stowed shield is a mismatch. Add `"prop": "shield"` to that finding with a localized repair and retest. If the painted view conflicts with the camera, settle the shot first.

Use the [portrait and costume study](../Studio/Art/Models/Regnor/README.md). For a visible shield, record `shield.surface` and describe the ink in `shield.observations`. Choose the matching view.

- `front` requires `profile` for the broad shallow arch, `rim` for aged brass and rivets, `field` for scuffed navy, `emblem` for the upright gold gauntlet with one eye and a cuff, `starburst` for the gold rays behind the hand and `handedness` for the thumb, four fingers and pinkie or the reason the angle hides them. For a frontal view, the thumb is low and splayed on viewer left, four fingers stand upright, the shorter pinkie is on viewer right, and the eye is centered. Do not mirror the emblem. Allow occlusion and projection. Keep rays off the clasp and prayer token.
- `reverse` requires `back`. Keep the back plain brown with the same curved crown.
- `edge` requires `occlusion`. Identify the sliver and what hides each face.

For every visible stowed shield record `shield.stowed_contact` with separate observations for `edge`, `shadow` and `folds`. Look for a raised side edge casting a narrow shadow on the cloak. Cloth must continue behind the rim. If the panel reads as embroidery or an inset, lift the silhouette clear, restore the shadow and retest the lower point at phone size. Report missing elements as a shield mismatch. If the crop hides a detail, describe why.

Register the projection to Regnor using the shoulder line and belt for a rear view or the forearm and elbow for a carried view. Apply a single uniform scale to the complete model view. Fit the overlay to Regnor’s landmarks. Compare the same two rim landmarks at the same zoom, allowing for foreground occlusion. For a visible measurable span supply `shield.scale` with `landmarks`, `guide_px` and `ink_px`. If the drawing differs by more than 10% in either direction, mark a mismatch and specify the target span and the anchor to preserve. This tolerance is an editorial check. For a fragment with no reliable span, supply `scale.partial` naming what hides the rest and where the rim contacts the visible arm or cloak. A wholly hidden shield still needs a named cause. A change in apparent size due to camera depth or rotation is already included in the guide.

## Hero introductions

At script review, give each full-page introduction one unmistakable instant from play and a point of view that belongs to that character. Decide what the reader should feel before they see the name. Vary the timing across the cast. Anticipation, impact, a joke about to land and a held moment of danger each have their own rhythm. Use a distinct name treatment and one selective color accent that comes from the character or the scene. Keep class lines, bio captions and companion information legible in the series style.

**Director’s poster test** — Would the player want to frame this page? Record the answer and the visible reason in the Director’s take at the small proof, then in the Director’s performance and phone read at ink review. Hide the lettering and point out the character’s expression, the line of movement and the effect on the scene. Read all the introductions together at phone size. If two could trade names and still work, strengthen the more generic performance. If the answer is hesitant, name the change that would earn a yes and send the shot back for another pass.

**Face check for every introduction** — At phone width, cover the name and identify the featured character and their expression. Check again with all lettering visible. Preserve the gaze toward the action. A clear profile can work if the eye, nose and mouth remain readable. If a brim, hair, limb, prop, shadow or caption hides the performance, change the camera or the obstruction and retest. Check the actual ink even if the posed model passed.

The Script Supervisor checks each visible limb from shoulder or hip to contact, how weight is supported, and which direction the equipment travels with the body. Verify physical distance in the set and visible distance in the page camera. Account for any foreshortening and natural occlusion. Recheck the cuts on both sides. Return physically unclear poses to blocking, lost acting to ink and covered action to lettering. Check the corrected image again with its neighbors before promoting it.

Treat graphic flourishes as part of the printed page. Sound ripples, streaks, type textures and color accents can express a moment without adding a spell, an injury, a light source or a change of location to the story.

### The rim rescue

For the shared lift, follow Regnor’s right forearm and Wulfric’s left forearm under Tobin’s arms. Check each brace separately. Regnor’s left palm rests on the bank. Preserve the droop of Tobin’s arms over the supports. Reject a fist pinching the back of his shirt or an untraceable palm. Read the lift at phone width between the shelf and farmhouse carries.

## Rehearsals and callbacks

### The gate and the rat

Keep the same two-shot. Aethelgard stays left and concentrates on the lock. Krustus stays right and treats the rat as a serious solution. His hat stays off. He has a full head of unruly silver-gray hair. Show continuous locks from the forehead over the crown into the side and nape hair. Check the rear view again at the scarf pickup. Reject a visible bald patch even if an older blocking model shows bare scalp. His right hand supports the inverted hat with the brim above its solid crown. His left hand lifts and releases the rat. Its tail grazes her curls. Keep the small drop of her head in view through the release.

The handoff tracks the rat against the previous panel while both actor marks stay fixed. Check the grip, release, and trajectory on the board. Use the [brief](../Studio/Examples/Gate/Scenes/gate-rat/plan.json), [board](../Studio/Examples/Gate/Scenes/gate-rat/board.jpg), and [reviewed takes](../Studio/Examples/Gate/Scenes/gate-rat/review.json).

### The compliment at the door

Keep Aethelgard's cautious landing and Wulfric's gloved hand moving the door in one frame. Wulfric looks back at her while his weight is already moving through the doorway. Let his compliment land over that casual action. Hide the balloon and check whether their actions still carry the joke.

### The hayloft

Establish the paired doors and braces before Krustus enters. Leave the doors open through his apology. Use the lightning silhouette as the reference for the flash. The storm becomes visible through the existing opening. Keep the lantern at its post through the flash. Preserve Garrik's wall, the lantern, and the wet corner in the reverse. Play established the door. The paired leaves and landing are illustrative decisions.

Use the [set](../Studio/Art/Models/Hayloft.blend), [location card](../Studio/Art/Locations/Hayloft.json), and [rehearsal views](../Studio/Examples/Hayloft/README.md). The [open shot specification](../Studio/Examples/Hayloft/Open.json) shows the door angle before the flash.

### Lighting in the curtain scene

Bring the window light in after the curtain opens. For a blackout, use a black lit guide with readable neutral and depth guides.

### Visual callbacks

In Issue 001 Edition 2, use `S01-143` to compare the hoop, children, smock, and black tangle of stitches. Use `S01-160` to distinguish the embroidered scene from the lace marked K. Check each working edition's index before reusing a callback. In the den, test whether the threatening snarl reads at phone width before the display base is revealed.

## Archive and delivery

Preserve the first edition and the original page digests of Issue 001 Edition 2. The two archived editions keep their historical delivery checks. Use the separate geometry check to inspect unresolved archive work. Reconstructed archive poses are estimates for comparison. Use the actual indexed shot for production revisions in a new edition directory.

Plan each page around the order of the reveals. Ink normally reaches the edges. Let darkness hold a silence, isolate an inscription or delay a punchline when the story calls for it. Record the specific beat for substantial open space or a nontraditional layout and verify the result at full page and phone width. Check the actual ink inside each frame for lost clues, cropped gestures, doubled lettering and speakers who appear to answer too early. Separate panels with thin dark gutters and keep folios and production labels in working boards or reader navigation. Character introductions use a full-bleed splash with a stylized name and the approved bio in on-art captions. Reserve room for those captions on the model-based small proof and check the face, gesture and action at phone width after lettering.

Defer motion production until the campaign ends. Prepare finished issues for PsychoReader using the [reader export guide](../Studio/Skills/campaign-comic/references/psychopomp.md). Compare the export against the approved lettered pages. Keep PDFs, working assets, and source material private. Publish only when requested. See the [Studio guide](../Studio/README.md) for private delivery and workspace setup.

## Silverthorn · silver-ivory-lunar

Where Silverthorn is visible, use cool silver with ivory, midnight-blue enamel and small gold lunar inlays. Keep the pointed silver silhouette visible when the framing allows. Compare the front and rear character studies and the unlettered ledge close-up. Preserve occlusions. Use the Silverthorn master at unit scale. It measures 80 cm from pommel to point and 51.8 cm across the bow. Keep the swept pistol grip beneath the stock, the carved ivory tail above the wrist and the long blade projecting forward. Fit the glove to the grip and check the guard from below. Retire the brown proxy from new shots. The DM illustration governs the celestial motifs. The player’s photograph guides the cooler finish. Read the metallic glint as reflected light. The separate dagger, pendant and floating lights retain their own story beats.

## Weather at the crossing

At Hollow Farm in Faerûn the sky and the air in the pit are dry. The cave floor may hold shallow pools. Tie each splash to a boot, a fall, or the creature disturbing the surface. Keep the distant stone, silhouettes, hats and clothes clear of rain streaks. Match the cool blue-white dancing lights across the shelf. Check the clean panels in sequence, especially the climb, the rescue and the doorstep. A dry Blender setting alone cannot confirm the weather painted in the ink.

The first isolated drop beside Ethie’s lifted boot starts the crossing. The sheet of rain divides dry dirt from Io’s cobbles in the next panel. Keep the boot suspended across that seam. Only then show sustained rain, wet clothing and the lantern above the eaves in Daggerford. This is the visual bridge approved for the comic. The players did not act out the crossing at the table.

### Daggerford festival crowd

The street opening establishes dancing townsfolk in the rain. Use the [Highharvestide studies](../Studio/Art/Models/Highharvestide/README.md) for the private blocking. ReelCap and ReelHem numbers pair the eight background marks. They describe one drawing of the crowd. Their number, clothing and lantern arrangement are illustrative choices. Keep each pair separated in silhouette, preserve the visible lifted boot and leave the wet approach clear. The dance does not establish any named character or a link to the manor.

### Dining-room window

For new dining-room work use the DiningBay set and its matching location card. Dining remains the source for previously signed boards. Keep the wood straight and fixed. Thick, undulating tendrils of veined flesh rise from beneath the house outside intact glass. Paint them in dusky flesh tones with plum shadows in the blue window light. The hue is a lighting choice. Keep them distinct from hair, vines and rope. For the tap insert stay on the right pane. Match the rising right forearm, two extended fingers and low sloping sill from the preceding wide shot. Keep the curtain and left jamb outside the insert. Show the rise, downward turn and continuing motion across the reveal, assent and tap. Preserve the gap between fingertips and coils. Ru touches only the pane. Reject metal strips, repeated fasteners, joints that read as studs and any suggestion that the tap triggers a response. Compare the sequence silently at phone size.
