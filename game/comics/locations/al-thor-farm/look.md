# Location card — The al'Thor farm (Book 1)

Draft, Dec 30, 2026. Repo-only file. The visual reference for the farm in the Westwood where Rand and Tam live: the eagle view of the Chapter 1 interlude, and the Winternight scenes of Chapter 5.

Up: [Interlude storyboard, Chapter 1](../../ch01-opening.md) · People: [Rand](../../characters/rand/look.md) · [Tam](../../characters/tam/look.md) · [Bela](../../characters/bela/look.md) · Forest: [The Westwood](../westwood/look.md) · Object: [The cart](../../objects/tam-cart/look.md) · Study card: [WoT — The Two Rivers](../../../../world/two-rivers.md)

A small, tidy, lonely farm. Two men alone, farming in the Westwood, which most Two Rivers folk think odd. Seen from above, it is a small clearing in a forest that goes on forever: that loneliness is the point of the eagle view, and it makes Winternight worse.

## From the text

| Element | What the text says | Where |
| --- | --- | --- |
| Setting | In the Westwood, where few farm: Tam and Rand are thought out of the ordinary both for being two men alone and for farming there. Westwood farms grow fewer toward the Sand Hills | Ch. 1, 5 |
| House | Not big; most rooms on one floor, "a neat rectangle with no wings or additions"; two bedrooms and an attic storeroom under the steep thatch; stout wooden walls, the whitewash almost gone after the winter storms; thatch tightly mended; doors and shutters snug | Ch. 5 |
| Inside | A big stone fireplace; a broad oak table long enough for a dozen; cabinets and chests Tam made; high-backed chairs; Tam's cushioned reading chair before the fire; a shelf of books by the door | Ch. 5 |
| Yard | House, barn and stone sheep pen form the points of a triangle around the farmyard; a few chickens scratch at the cold ground | Ch. 5 |
| Sheep | An open shearing shed and a stone dipping trough next to the pen; a heavy-horned ram and a black-faced flock | Ch. 5 |
| Tabac | The tall cone of a tight-walled curing shed, hard by the fields between the farmyard and the trees | Ch. 5 |
| Barn | Bela's stall next to the cow; a bench in front where Tam mends harness | Ch. 5 |
| Other | A smokehouse; a well; a vegetable garden behind the house; split wood stacked against the side of the house, most stacks reaching the eaves; a chopping block | Ch. 5 |
| Fields | Brown where crops should be sprouting; pastures not greening | Ch. 1, 5 |
| Way out | To reach the Quarry Road at night, Rand makes his way through the woods to it: the farm is not on the road | Ch. 6 |
| Distance | The cart leaves the village in the day and reaches the farm when the sun is "halfway down from its noonday high"; the text gives no distance, but it is a morning's or an afternoon's walk at Bela's pace | Ch. 1, 4–5 |

## Choices the game makes

| Element | Choice | Why |
| --- | --- | --- |
| Lane | A thin cart lane, about 80 m long, from the yard through the trees to the Quarry Road, which passes south of the farm running west to east. From above it is almost invisible under the trees | The cart must reach the road; the text never shows the way, and Ch. 6 keeps the farm off the road (user, Dec 30) |
| Layout | House to the west of the yard (long side east-west, front to the south), barn to the north-east, sheep pen to the south-east; shearing shed and trough beside the pen; smokehouse west of the house; garden north of the house; two fields to the east; the curing shed at the north edge of the fields | The triangle and the neighbours the text names; directions are free |
| Sizes | House 13 × 7 m, walls 2.7 m, steep thatch; barn 18 × 9 m; pen 14 × 10 m of 1.3 m stone walls; curing shed a 10 m cone | "Not big"; a barn for a cow, a mare, a cart and hay; a tall cone |
| Clearing | About 150 × 110 m, ragged at the edges, bare winter trees and a few pines around it | Room for the yard and two fields, small against the forest |
| Fields | Bordered by low hedges | Hedge-bordered fields are the Two Rivers' pattern near the village (Ch. 1); the text says nothing for the Westwood |
| Ground | The land slopes gently down to the east | As around Emond's Field (Ch. 1) |

## Block-out

`tools/scenes/al_thor_farm.py` builds this layout in 3D with the block renderer (`tools/blockout.py`). It writes to `blockout/`:

| File | What |
| --- | --- |
| `farm-plan.png` | Top-down plan with labels and a 20 m scale bar, to check against the text |
| `eagle-clay.png` | Shaded view from the eagle camera, to check the layout by eye |
| `eagle-depth.png`, `eagle-edges.png` | ControlNet guides: depth, and outlines with a tree crown drawn over the forest roof |
| `eagle-mats.png` | Material per pixel, for masks; since Dec 31 the canopy has the Westwood's kinds (crown, pine, snag), used for the panel 2 repaint of the mix |
| `travellers-*.png` | The eagle view zoomed 21x on Rand, Tam, Bela and the cart (`render(win=...)`), with cast shadows: guides for their region repaint |
| `road-*.png`, `roadtrav-*.png` | Panel 3: a few metres up, some 45 m behind the travellers, looking east along the Quarry Road; and that view zoomed 8x on the travellers. In these road views only, the canopy surface along the road gives way to real trees from the [Westwood card](../westwood/look.md) (`tools/westwood.py`: bare, pine clumps, dead), with outcrops, bramble and snow in the clumps; `road-paint.png` is the colour guide. The road view leaves the travellers out (their outline became walkers); `roadtrav` has them, built from their cards, turned 22 degrees along the painted road's bend so Bela shows beside the cart |

The Westwood is a bumpy canopy surface with single trees along the edges of the clearing and the roads. The same scene can be rendered from any camera: the yard for Chapter 5, the road for Chapter 1.

**In Blender.** `python al_thor_farm.py <dir> obj` writes `al-thor-farm.obj` (17 named objects: terrain, edge trees, house, barn, sheep pen, Bela, Rand, Tam, cart...) and `cameras.json`. Then
`blender -b --factory-startup -P tools/blender/blockout_to_blend.py -- <obj> <cameras.json> al-thor-farm.blend [<render dir>]`
builds `al-thor-farm.blend`, with one camera per view (the zoomed "travellers" view as a lens shift) and a sun, and can render clay and depth guides. Its depth matches the numpy renderer's (mean difference 2 levels in 255); the edge map still comes from the numpy renderer. Once the `.blend` is edited by hand, it becomes the source and re-exporting would overwrite it. The travellers' cast shadows are baked geometry: if they move in Blender, use Blender's own shadows instead.

## Sources

From the Book 1 text in the local copy (Dec 30, 2026): Ch. 1, 4, 5, 6. All sizes and directions are game choices.
