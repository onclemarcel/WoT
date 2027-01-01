# Look card — Rand al'Thor (Book 1, Chapters 1–22)

Draft, Dec 29, 2026. Repo-only file. The visual reference for drawing Rand in the game's comic interludes and scenes: what the text fixes, what the game chooses, and the prompt block that carries his identity.

Up: [Interlude storyboard, Chapter 1](../../ch01-opening.md) · With: [Tam](../tam/look.md) · [Bela](../bela/look.md) · [The cart](../../objects/tam-cart/look.md) · Study card: [WoT Character — Rand](../../../../characters/rand.md)

Rand must read at a glance as the odd one out in the Two Rivers: a head taller than everyone, gray eyes, a reddish tinge to dark hair, a plain farm boy who does not yet know he looks like an outlander. Nothing about him is heroic in Book 1's opening: wool, mud, a homemade bow.

## From the text

| Feature | What the text says | Where |
| --- | --- | --- |
| Height | A head taller than Tam, taller than anyone in the district; "as tall as an Aielman" (Thom) | Ch. 1, 4 |
| Build | Little of Tam in him except "a breadth of shoulder"; "an axe handle across the shoulders"; not yet at his full growth | Ch. 1, 4 |
| Eyes | Gray, from his outlander mother; mocked for them as a boy | Ch. 1, 4 |
| Hair | "The reddish tinge to his hair", from his mother, a red-haired outlander | Ch. 1, 16 |
| Cloak | Earth-coloured wool, with a hood | Ch. 1 |
| Coat and shirt | A coat he wishes were heavier; a plain shirt | Ch. 1, 5 |
| Bow and quiver | His own bow, carried with an arrow nocked; quiver belted at his hip | Ch. 1, 4 |
| Sword | From Ch. 6, Tam's sword belt: black scabbard with a bronze heron, another heron on the long hilt. He wears it awkwardly at first; the scabbard catches in his legs | Ch. 5–7, 10 |
| Horse | From Ch. 10, a tall gray (Cloud) | Ch. 10, 20 |

## Choices the game makes

The text leaves these open. They are design decisions, not facts, and can change.

| Feature | Choice | Why |
| --- | --- | --- |
| Age | Looks about 18: young, open, a little naive | Still growing (Thom, Ch. 4); the first chapters' Rand is a boy, not yet hardened. The text gives no number |
| Face | Plain, open, boyish, clean-shaven, a little sunburnt | A farm boy, not a prince; the face should stay ordinary and young |
| Hair | Dark auburn with a distinct red cast, short and shaggy; never bright ginger | "Reddish tinge"; the red must stay clearly visible, because Rand's look has to rhyme with the Aiel later on |
| Colours | Earth brown, undyed linen, a brown wool tunic (first gray-green; brown since panels 4 and 5, the user's choice, Dec 31); no bright green | The Two Rivers palette: nothing bought, everything made |
| Clothes | Medieval peasant cut: knee-length wool tunic belted at the waist, laced linen shirt, hooded cloak fastened at the shoulder, wool breeches | Words like "coat" and "shirt" alone pull image models toward modern clothes |
| Silhouette | The tallest in the village; long-limbed, broad shoulders but lean, slightly stooped as tall youths are | Height must read even in a wide shot. Perrin is half a head shorter but much broader (Ch. 3), so Rand must not look bulky |

Rand must not resemble any actor from the TV series or any published cover art (see Rights in the design document).

## By chapter

| Chapters | State | What changes in the drawing |
| --- | --- | --- |
| 1–4 | At home, festival eve | Bow, quiver, wool cloak; clean enough for the village |
| 5–6 | Winternight, the Westwood | Bloodstained shirt, then a clean one; Tam's sword now at his belt; carrying Tam on a litter; night |
| 7–10 | The burned village, leavetaking | Same clothes, more worn; sword and bow; a gray horse from Ch. 10 |
| 11–22 | The road | Travel-stained, cloak often wet; the sword worn more naturally |

## Seen small

When Rand is under about 100 px tall (panels 2, 3 and 4), a face and hair colour hardly show; the outline, the colours and the props carry him. Hair colour is painted into the colour guide, not named in the prompt: named, it moves to the other man (image log pass 38).

| What must read | How |
| --- | --- |
| A head taller than Tam, lean, a little hunched against the wind | Block-out height 1.95 m against Tam's 1.75 m |
| A long earth-brown hooded cloak, below the knees, clutched shut or streaming | Guide colour 128, 104, 76 (never grey-blue); in panel 4 it was drawn a warmer mid-brown, about 112, 80, 56, which panel 3 now follows (Dec 31) |
| A longbow taller than his shoulder in one hand | A thin bow line, held at an angle, not straight up like a staff. The nocked arrow is too small to show: drawn, the crossed lines became a crossbow (pass 43) |
| A quiver at his hip | A slim rod at the hip, feathers up (a round shape was painted as a shield) |
| Reddish-brown hair | Guide colour 128, 70, 44 on the head |

- **Far block:** a tall lean young man in a long earth-brown hooded wool cloak, a plain longbow in one hand, a quiver of arrows at his hip

## Identity block for prompts

Paste this block whenever Rand is in the frame; the scene prompt adds pose, action and state.

- **Identity:** a tall young man of about eighteen, youthful slightly naive open face, boyish, broad shoulders but lean, long limbs, (warm chestnut-auburn hair:1.45), (dark red-brown hair:1.2), short shaggy hair, (gray eyes:1.1), clean-shaven
- **Clothes, Ch. 1–4:** medieval peasant clothing, knee-length brown wool tunic belted at the waist, laced undyed linen shirt, earth-brown wool hooded cloak fastened at the shoulder, dark wool breeches, worn leather boots, quiver of arrows on the belt at the hip, plain wooden longbow taller than his shoulder
- **Avoid:** red clothing, red vest, maroon, dark brown hair, black hair, bright orange hair, ginger, beard, stubble, mature face, bulky, muscular, armor, fine clothes, heroic pose, trench coat, collared shirt, lapels, buttons, trousers, bright green

## Reference images

First pass (Dec 29, 2026): the face in `sheets/rand-body-s22.png` is closest (young, a little naive, red cast in the hair); `rand-head-s44.png` is a good face but looks too mature for the first chapters. A second pass with medieval clothes is in `sheets/*-v2-*`; the hair stayed mostly brown and "reddish" went into red vests.

Third pass (Dec 30, 2026, `sheets/*-v3-*`): a heavier weight on chestnut-auburn hair, with red clothes and dark brown hair in the negative, gives a clear red cast without bright ginger. Current references, cropped and padded to 768 px squares for IP-Adapter:

| File | Cropped from | Use |
| --- | --- | --- |
| `ref/rand-face.png` | `sheets/rand-head-v3-s22.png` | face and hair |
| `ref/rand-body.png` | `sheets/rand-body-v3-s22.png`, first figure | build, longbow (its gray-green jerkin is older than the brown tunic: keep its weight low) |

## Sources

From the Chapter 1–22 text in the local copy (Dec 29, 2026). Later changes in his look (beyond Chapter 22) are left out on purpose: add them when the study reaches them.
