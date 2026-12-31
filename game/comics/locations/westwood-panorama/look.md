# Location card — The wind's path: Mountains of Mist, Sand Hills, Westwood (Book 1, Chapter 1)

Draft, Dec 30, 2026. Repo-only file. The visual reference for the cold open of the Chapter 1 interlude (panel 1), and later for any wide view of the Two Rivers' western edge.

Up: [Interlude storyboard, Chapter 1](../../ch01-opening.md) · Forest: [The Westwood](../westwood/look.md) · Places: [The al'Thor farm](../al-thor-farm/look.md)

The chapter opens on a wind, not a person. It rises below the cloud-capped Mountains of Mist, blows east over the Sand Hills and beats down into the Westwood, where it finds Rand and Tam. The panel lays that path out left to right, west to east, so the reader's eye travels with the wind.

## From the text

| Feature | What the text says | Where |
| --- | --- | --- |
| Mountains of Mist | The wind is born below their peaks, which are "ever cloud-capped" and give the range its name | Ch. 1, first paragraph |
| Sand Hills | The wind blows east across them; they were once the shore of a great ocean, before the Breaking of the World | Ch. 1, first paragraph |
| Westwood | A "tangled forest"; the wind flails down into it | Ch. 1, first paragraph |
| Season | Spring is a month late; the wind is icy, as if it would rather bear snow; only evergreens show any green; patches of snow linger in deep shade | Ch. 1 |
| Light | A pale sun above the trees to the east, its light "crisply dark", as if mixed with shadow | Ch. 1 |

## Geography (from the maps in the local copy)

The maps in `books_local_only/pics` (local only, never committed) agree with the text and fix the layout. The Mountains of Mist are a north-south wall along the western edge of the Two Rivers. The Sand Hills are a narrow strip at their foot, south of where the Quarry Road reaches them. The Westwood is a north-south band east of the hills, and Emond's Field lies just beyond its eastern edge, where the Quarry Road comes out of the forest. So the wind's path runs straight west to east, and a camera to the south, looking north, sees it left to right.

## Choices the game makes

| Feature | Choice | Why |
| --- | --- | --- |
| Camera | About 400 m above the Sand Hills, just west of the Westwood's edge, looking north; the range 25–40 km off | West stays left, east right; the nearest forest is close enough to read as forest, the range far enough to stand as a wall |
| Distances | Compressed for the picture | The text gives none; the maps only give the order of the bands |
| The range | Dark rock, snow only in streaks on the highest slopes, summits lost in grey cloud | "Ever cloud-capped"; heavy snow would read as winter, not a late spring |
| Sand Hills | Rolling pale ochre hills with dry grass, in long bands like old terraces | The old sea shore, shown without water |
| Westwood | Rounded bare grey-brown crowns, dark pine spires, pale dead trees, rolling over ridges | This panel became the standard for the forest: see [the Westwood card](../westwood/look.md) |
| Sky and wind | Storm clouds; cloud and mist torn east off the peaks | The wind blows west to east. Streak lines for the wind can be inked over the panel at the lettering stage |

## Block-out

`tools/scenes/westwood_panorama.py` builds the land as height fields in bands parallel to the range (mountains, foothills, Sand Hills, Westwood) and writes to `blockout/`: `panorama-clay`, `-depth`, `-edges` (with thinned crown outlines over the near forest), `-mats`, and `-paint`, a rough colour painting used as the img2img start (depth alone cannot tell a forest from sand). `obj` exports it for Blender, as for the farm.

`ref-westwood-canopy.png` is a crop of the eagle panel's forest, used through IP-Adapter so the Westwood keeps one look across panels.

## Sources

Ch. 1 text in the local copy (Dec 30, 2026); the maps in `books_local_only/pics`, used for positions only. Nothing here quotes or copies them.
