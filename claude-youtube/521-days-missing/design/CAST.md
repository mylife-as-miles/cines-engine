# 521 Days Missing: the cast

Built in the author's character editor, Beyond Engine (github mylife-as-miles/Beyond-Engine, the author's choice of
20 December 2026), exported as rigged GLB, posed in Blender and finished in the channel's statue look: matte stone
skin and clothes in quiet cold tones, blank statue eyes (`claude-youtube/noir-kit/cast.py`, `stone()`). Every character
has real hair, with eyebrows and lashes, not bald heads or sculpted caps (the author, 20 December 2026). The hair takes
the same stone tone as the rest.

**21 December 2026: new clothes and hair.** The author asked why the clothes were bad and then for new clothes and hair
made with the updated Beyond Engine. The first set was body skin pushed outward by a script (`tailor.py`), so it looked
padded and nothing hung. Those pieces are retired. Every garment is now a real one: from the editor's wardrobe, or cut
from a sewing pattern (the editor's tailoring tools, or a GarmentCode specification imported into them) and draped by
the NeDO cloth solver on the posed body.
Every person is generic: no likeness of any real person, no reference photographs of anyone in the case, no names on
anything. The accused is never a figure (DECISIONS.md). The other child is never shown.

| Character | Who | Body | Hair | Clothes | Poses | Seen |
| --- | --- | --- | --- | --- | --- | --- |
| `teen` | The girl (15 when she disappeared, 17 at the rescue) | Female, about 163 cm, slight | Dark, straight, a little past the shoulders, full at the crown and nape: no scalp or skin showing through from behind when the head is bowed | The editor's washed hoodie in dark cold grey, **hood down**; the editor's cargo jeans, dark, hardware kept quiet; plain dark boots or plain flat shoes (not the canvas high-tops: their shape copies one brand) | `sit_floor` (on the floor, knees up, head bowed over a blank phone held low in both hands); `stand` | **Only from behind or in silhouette.** No facial feature from any film camera. |
| `parent` | The other player's parent (never identified) | Woman, about 165 cm, average, 40s | Dark brown, shoulder length, soft wave, one even colour (no pale streaks) | Thin knit cardigan, open, over a plain top; casual straight trousers; house shoes | `call_hold` (seated at a table, phone held up in front of her in both hands); `stand` (phone to the ear) | From behind |
| `agent_a` | Federal agent, seated, listening | Man, about 180 cm, solid, 40s | Short dark side-parted office cut, clean neckline and sideburns | Charcoal single-breasted suit: notched lapels, square shoulders, flat front; white shirt with a real collar, dark tie; dress shoes. No insignia, no lanyard | `seated` (leaning in to a laptop, forearms on the table) | Profile, three-quarter, over the shoulder |
| `agent_b` | Federal agent, standing | Woman, about 168 cm, slim, 30s | Dark, smooth low ponytail, clean hairline | Dark navy trouser suit, plain blouse, flat shoes | `stand` (arms folded, weight on one leg) | Low angle, three-quarter |
| `agent_c` | Federal agent, by the window | Man, about 185 cm, lean, 50s | Short grey hair, a little receded | Mid-grey suit, pale shirt, open collar, no tie; dress shoes | `stand` (one hand in a pocket or hanging naturally) | Soft, background, three-quarter |
| `deputy` | County deputy or state trooper (not in V2; build last) | Man, about 178 cm, broad, 30s | Cropped, tight fade | Plain dark uniform shirt with a collar, trousers, belt; no patches, badges or text; boots | `seated` (one hand on the desk) | From behind |
| `mother` | An adult woman waiting, never a likeness of the girl's mother (not in V2; build last) | Woman, about 162 cm, slight, 40s | Dark, low ponytail or bun | Plain mid-length wool coat over trousers and a jumper; boots | `stand` | From behind |

## Checks before a character goes into a stage

- Hands at the framing each stage uses: each hand attached to its forearm and sleeve, resting with weight, same
  material as the arm (handbook lesson: a hand with no arm leading into it reads as placed).
- The teen: render from behind, both sides at eye height and three-quarter behind, enlarged on the head: nothing of a
  face from any film camera, and no pale scalp or skin patch showing through the hair.
- Clothes do not clip through the body in the pose (shoulders, elbows, knees, the seat).
- Real height in metres after import, and feet on the floor.
- Hair, eyebrows and lashes are on and came through the export; the hair sits on the head without gaps at the
  hairline or poking through a hood or collar.
- Clothes hang: cloth bridges the hollows of the chest, waist and back, folds at elbow, waist and knee, and falls
  straight from the seat and thigh. It never traces the buttocks, breasts or belly like a second skin.
- Edges are clean: lapels, plackets, cuffs and hems are smooth continuous lines with a visible thickness.
- Seated poses are draped in the seated pose, not bent from the standing drape.
