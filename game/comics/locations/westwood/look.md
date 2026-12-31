# Location card — The Westwood (Book 1, Chapters 1–7)

Draft, Dec 30, 2026. Repo-only file. This is the one source for how the Westwood looks, in every panel and from every distance. Places inside it, such as the wind's path panorama, the al'Thor farm and the Quarry Road, take their forest from here. They do not describe it again.

Up: [Interlude storyboard, Chapter 1](../../ch01-opening.md) · Places in it: [The wind's path](../westwood-panorama/look.md) · [The al'Thor farm](../al-thor-farm/look.md)

The Westwood is a tangled, mostly bare forest at the end of a winter that will not end. The few trees that kept their needles are the only green, and they stand in tight dark clumps. Old snow survives only in their shade. Panels 1, 2 and 3 first drew three different forests: a mixed forest, a uniform grey canopy, and sparse dead poles. This card fixes one forest and shows how it reads from far, from above and from the road.

## From the text

| Feature | What the text says | Where |
| --- | --- | --- |
| Kind of forest | A "tangled forest" | Ch. 1, first paragraph |
| Green | Only trees that keep leaf or needle through the winter show any green | Ch. 1 |
| Bare trees | Bare-branched trees, which offer no hiding place | Ch. 1 |
| Under the trees | Brown webs of last year's bramble over stone outcrops | Ch. 1 |
| Snow | White patches only where tight clumps of trees keep deep shade | Ch. 1 |
| Species named | Pine and oak (the farm's firewood); pine needles underfoot at night; a fir trunk for the Bel Tine pole | Ch. 5, 6, 1 |
| Light | A pale sun above the trees to the east; its light "crisply dark", as if mixed with shadow | Ch. 1 |
| Silence | No birds, no squirrels; nothing moves but the wind | Ch. 1 |
| Edge | It thins gradually toward Emond's Field, until the last trees stand among the houses | Ch. 1 |

## The mix (a game choice)

| Kind | Share | Look | Where |
| --- | --- | --- | --- |
| Bare broadleaf trees (oak and others) | About 60% | Grey-brown trunks; a dense net of fine bare branches; from above, rounded grey-brown crowns | Everywhere: the body of the forest |
| Evergreens (pine, fir) | About 25% | Near-black green, narrow and pointed, in tight clumps of 5 to 30 trees, never scattered one by one | Clumps all through the forest; more on the ridges |
| Dead trees | About 15% | Pale grey, barkless, broken tops, few branches; some leaning | Scattered, single |
| Ground | — | Brown dead leaves and bare earth, grey stone outcrops, rust-brown bramble over the stones | Under all of it |
| Old snow | — | Small dirty white patches | Only in the shade of the evergreen clumps, on their north side |

Panel 1 (`../../panels/1-panorama/p01a-panorama-best-2x.png`) is the standard; the user approved its mix of evergreens, brown trees and dead trees (Dec 30).

## How it reads at each distance

| Distance | Panel | What must read | Prompt block |
| --- | --- | --- | --- |
| Far, kilometres | 1 | A grey-brown texture like fur over the ridges, flecked with near-black pine spires, a few pale dead poles; mist in the hollows | "a tangled forest of leafless grey-brown trees over rolling ridges, dark clumps of pines and firs, a few pale dead trees, mist in the hollows" |
| From above, about 300 m | 2 | Rounded grey-brown crowns; dark green star-shaped clumps of pines; pale grey snags with no crown; small white patches beside the clumps | "seen from above, a tangled forest of leafless grey-brown treetops, (dark green clumps of pines:1.2) among them, a few pale grey dead trees" |
| From the road, 5–50 m | 3 and later | Trunks of three kinds: grey-brown bare trees with fine branches, near-black pines in clumps, pale dead snags; bramble over stone; snow patches under the pines | "a tangled winter forest close on both sides, leafless grey-brown trees with fine bare branches, (dark clumps of pines and firs:1.2), a few pale grey dead trees, brown brambles over stone outcrops, patches of old snow under the pines" |

**Avoid** in every forest prompt: green leaves, autumn colours, a snowfield, snowy ground, burnt forest, trees in rows, palm trees, a park, jungle, fog so thick that the forest goes, one kind of tree only.

## Colours for the colour guides

| Element | RGB |
| --- | --- |
| Bare broadleaf, trunks and crowns | 112, 98, 84 |
| Evergreens | 46, 58, 46 |
| Dead trees | 170, 164, 154 |
| Ground (dead leaves, earth) | 118, 92, 64 |
| Bramble | 104, 70, 48 |
| Stone | 128, 124, 116 |
| Old snow | 206, 206, 200 |
| Fog, far distance | 196, 192, 184 |

## In the block-outs

`tools/westwood.py` builds the forest for every scene script. It chooses each tree's kind from a noise field, so the evergreens fall in clumps and the same clump sits in the same place in every view of a scene. The panel 2 eagle view and the panel 3 road view are the same stretch of forest. Each kind has its own material (`trunk` and `crown` for bare trees, `pine`, `snag`), so the material map gives one colour per kind in the colour guide and one mask per kind for repaints. A pine is a trunk with tiered cones, not one cone: a lone cone near the ground read as a rock spire. The farm scene uses seed 22: pines on 25% of the land and 24% along the road in panel 3's view. Check the share in each new view: one seed put pines on half the road.

How the panels got the mix (Dec 31, image log passes 42–53): panel 3 starts from a colour guide in these colours (img2img) with `ref-westwood-near.png` at low weight; panel 2 was repainted in nine 3x tiles over the per-kind masks, pines painted as small dark cones. At panel scale the model drew every pine as a grey round crown.

## Reference images

| File | From | Use |
| --- | --- | --- |
| `ref-westwood-far.png` | Panel 1, the forest on the ridges | IP-Adapter reference for far and high views |
| `ref-westwood-near.png` | Panel 1, the nearest trees: pines among bare and dead trees | IP-Adapter reference for road-level views |
| `../westwood-panorama/ref-westwood-canopy.png` | Panel 2, the canopy | Superseded: it has no evergreens and no dead trees |

## Sources

Ch. 1, 5, 6 and 7 in the local copy (Dec 30, 2026). The shares of each kind, the clumping and the colours are game choices made to match panel 1. The text links the snow to "tight clumps of trees"; that these are evergreens is a reading, not stated.
