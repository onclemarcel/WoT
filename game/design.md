# WoT Game — Design Document

Dec 19, 2026 · @OncleMarcel

Up: [Wheel of Time — Story Map](../story-map.md)

The game brings *The Eye of the World* to life as a party-based narrative adventure: the player starts alone with Rand, uncovers a fog-covered world, and feels pulled into the story against their will. This document sets the strategy before any code. It draws on the study cards (chapters, characters, world) and on the craft lessons from Jordan that they record.

## Intent and pillars

The player should feel swept up by the story, as Rand is. Five pillars guide every design choice.

1. **Being swept up.** There is freedom between the story’s major moments, but the world closes in around the player.
2. **The world unveils itself.** A fogged map, hidden characters and hidden talents: everything opens through meetings and discoveries.
3. **The party matters more than the hero.** Each character has a talent the others lack. Puzzles require combining them.
4. **Signs before answers.** The player sees what the characters cannot read. Decoding a sign is a reward.
5. **True to the story, free in the margins.** The book’s major moments are fixed. Side quests sit in the gaps and never contradict the canon.

## Core principle: the Pattern pulls the player

The game uses the series’ Pattern to justify the fixed path through the story: when the player strays too far, the world pulls them back.

- **Pattern nodes.** The book’s major moments are fixed: Winternight, the leavetaking, the ferry, Baerlon, Shadar Logoth, the split. Between two nodes, the player is free.
- **The pulling thread.** The further the player strays from the story (in time or in space), the more events pull them back: a meeting, an attack, a rumor, a closing door. On the map, a visible thread ties the active character to the next node and grows taut.
- **Refusals lead to the same place.** Refusing to leave is possible and has consequences (a lost helper, a wound, a stronger Pursuit), but every branch returns to the node. The player speaks the choice, as Rand does.
- **The theme becomes the mechanic.** The player does not suffer a hidden constraint: they live what the characters live, a world closing in around them.

## Jordan’s lessons turned into game rules

Each rule comes from a craft lesson recorded in the study cards, mostly the Leaving Emond’s Field arc card and the cards for Chapters 1 to 10.

| Jordan’s lesson | Game rule |
| --- | --- |
| Make the reader love the home before you burn it | The first act is peaceful: farm chores, favors for the village. The player improves the farm and bonds with the villagers. Winternight destroys what they built. |
| Calm first, then the intrusion | Each area opens with a quiet loop. The threat arrives as a break in that calm. |
| Bring the world in before you send the hero out | A place appears in faint letters on the map once it is heard of (Fain, Thom, merchants), long before it can be reached. |
| Plant signs the characters cannot read | The signs journal: the rider whose cloak does not stir, the raven, Moiraine’s coin. A decoded sign earns a reward. |
| One witness, then a second | A sign seen by one character stays “doubtful”. A second witness makes it “shared” and unlocks dialogue. |
| Turn every story into fact | The book of tales: a legend moves from “tale” to “confirmed” once it is met (Trollocs, Myrddraal, Manetheren), with a knowledge bonus. |
| Remove the helpers in order | The village helpers (Haral Luhhan, Nynaeve, Bran al’Vere, Tam) are resources that fail one after another. Options shrink until only the feared stranger is left. |
| Let the hero choose what he is forced to do | Refusals are playable, but every branch converges. The player clicks “I’ll go” themselves. |
| Assemble the fellowship from people already met | A character becomes playable only after the active character has met them. |
| Tell the battle afterward | Not every fight is played. The night in the village arrives as an account, with the losses counted. |
| Let an object carry a secret | The heron-mark sword has hidden properties that are revealed as the story goes on. |
| Let the hero act before he thinks | Some checks are reflexes (throwing the kettle): they depend on Instinct, not on the player’s choice. |
| End on motion | Each act ends with a flight or a departure, never a lull. |

## Two scales: the world map and local scenes

The game alternates between a world map, for travel and choosing the active character, and local scenes in the style of Disco Elysium, for the action.

### The world map

- **Four states per place:** in the fog, heard of (faint name), seen, visited.
- **Three zoom levels:** the world, the region, the place.
- **The start:** only part of the Two Rivers is visible, closed to the west by the Mountains of Mist. Zooming in shows the al’Thor farm and the start of a road. Emond’s Field stays hidden until Rand enters it.
- **The tokens:** each character discovered appears as a token. Picking a token changes the active character and the place. At first only Rand is playable; Tam is an NPC who goes with him.
- **The Pattern’s thread:** the thread toward the next node is visible from every token.

### Local scenes

- A still image with clickable areas, dialogue, and inner voices tied to the active character’s traits.
- Each character card names a signature sense (Senses and surroundings section). It becomes that character’s own perception voice: Perrin notices what Rand misses.
- Places planned for Book 1: the al’Thor farm, Emond’s Field, the Westwood, Taren Ferry, Baerlon, Shadar Logoth.

### Time

- While the party is together, time moves by scenes and travel stages.
- After the split (Chapter 20), each group moves up to the next Pattern node, then waits for the others. This is Jordan’s chapter alternation turned into a game clock.
- Switching from one character to another does not move time forward.

## Characters: traits, veiled talents, gauges

Each character starts with four simple traits. Their own talents are unveiled as the story goes on, and the player chooses how to weight them.

### Starting traits

| Trait | What it governs |
| --- | --- |
| Body | Strength, stamina, close combat |
| Mind | Knowledge, deduction, tales and signs |
| Will | Resisting fear and the Shadow, later controlling the One Power |
| Instinct | Reflexes, perception, signature sense |

Skills and inner voices derive from these traits.

### Veiled talents

- Each character has talents written by the Pattern, shown as “???” with hints until they are revealed.
- The story decides *whether* they exist. The player decides *how to weight them* by spending points, which changes the character’s actions and reactions.
- The Arc table of each character card marks the moments when a talent can surface.

| Character | Veiled talent (examples) | First hint |
| --- | --- | --- |
| Rand | The heron-mark sword, then channeling | Tam’s fever talk, the sword that is too sharp |
| Mat | Luck, then the dagger | His pranks, Shadar Logoth |
| Perrin | Strength, then the wolves | The axe, the road with Elyas |
| Egwene | Channeling | Moiraine’s attention |
| Nynaeve | Channeling tied to anger | The Wisdom’s healings |
| Thom | Tales, juggling, knives | His reaction to Moiraine |

### Gauges

| Gauge | Rises when | Effect |
| --- | --- | --- |
| Fear | Unexplained signs, monsters | Mind and Instinct penalties |
| Fatigue | Travel, wounds, later the One Power | Fewer actions per scene |
| Shadow | The dagger, some choices | Hostile inner voices, distrust within the party |
| Pursuit | Time spent away from the story | Ambushes, ravens, Myrddraal |

### Progression

Puzzles, actions and fights earn points. The player spends them on traits and on talents already revealed.

## Puzzles and scenes, Chapters 1 to 19

Each chapter studied so far gives at least one gameplay idea. The detailed scene breakdown is still to do (see Steps).

| Chapters | Node or scene | Gameplay idea |
| --- | --- | --- |
| 1 | An Empty Road | Perception check on the black rider. On success, a “doubtful” sign enters the journal; nobody believes Rand. |
| 2 | Strangers | Mat saw the rider too: the sign becomes “shared”. Accept or refuse Moiraine’s coin. |
| 3 | The Peddler | Fain’s news makes faint names appear on the map. An inner voice warns against spending the coin. |
| 4 | The Gleeman | Listening to Thom’s tales fills the book of tales. Some names hide the real world. |
| 5 | Winternight | Defending the farm: the kettle reflex (Instinct). Listening to Narg reveals that someone is looking for Rand. |
| 6 | The Westwood | Carrying Tam (Fatigue), hiding while the Myrddraal passes. Tam’s fever words arrive out of order; the player pieces them together. |
| 7 to 9 | The burned village | Each helper asked fails a little more. The truth about the night arrives as an account. |
| 10 | Leavetaking | Gather the party from people already met, leave by night. The act ends on motion. |
| 11 and 12 | Taren Ferry | Bargain with the ferryman, cross before the pursuers. |
| 13 to 18 | Baerlon and the road | Min’s viewings (unreadable signs), Ba’alzamon’s dreams (an unavoidable nightmare layer when sleeping), the tension with the Whitecloaks. |
| 19 | Shadar Logoth | An empty city on a grid, the mist that must not be touched, Mordeth, Mat’s choice of the dagger. The party splits. |

## Side quests, gathering and Pursuit

Side quests let the player gather resources and points, but the Pursuit makes every detour costly.

- **What is gathered:** herbs for Nynaeve, metal and tools at Haral’s forge for Perrin, coins, tales, trait points.
- **Rule 1:** a side quest sits in a gap of the story. It never kills or saves a canon character.
- **Rule 2:** the Pursuit rises with time spent away from the next node. Gathering still pays, but the pursuers close in.
- **In the first act,** side quests serve the first lesson: the more the player helps the village, the more Winternight hurts.
- **Examples:** mend the farm fence, deliver brandy to the inn, find an herb for the Wisdom, learn a juggling trick from Thom.

## The study cards as source material

The repo’s cards provide almost all the content; a small script can convert them into data files.

| What the card holds | What it becomes in the game |
| --- | --- |
| Setting (place, what it shows, what it hides) | Local scenes and their hidden areas |
| Characters (mindset, wants, key moment) | NPCs, their dialogue and reactions |
| What the reader can’t decode yet | The signs journal |
| Thread setup | Story flags and Pattern nodes |
| Craft lessons | Pacing rules for each act |
| Arc of a character card | The moments when a talent surfaces |
| Senses and surroundings | The signature sense and perception voice |
| Mentions index (world/mentions.md) | The book of tales and “heard of” places |

The book’s text never enters the game: only paraphrase and very short quotes, as in the cards.

## Rendering and technology

The game runs in a browser, in TypeScript, with Ink for the narrative; the rendering grows in layers.

| Layer | Inspiration | Role | Cost |
| --- | --- | --- | --- |
| Fogged world map | Sorcery!, 80 Days, The Banner Saga | Travel, choosing the active character | Low |
| Scenes with clickable areas | Unavowed, Gobliiins | Local action, companion puzzles | Low to medium |
| Inner voices | Disco Elysium | Traits, fear, Shadow | Low (text) |
| Turn-based combat | Darkest Dungeon, Slay the Spire | Trollocs, Myrddraal | Medium |
| Grid dungeon in simple 3D | Legend of Grimrock | Shadar Logoth, later the Ways | Medium |

- The game’s repo is separate from the cards repo, and private.
- Images are made or chosen for this game; no official artwork and no images from the TV series.

## Open decisions

These questions must be settled before the first playable slice.

- [ ] Number of traits: are four enough, or is a fifth needed (Heart, for bonds between characters)?
- [ ] Combat: cards, a small grid, or dice?
- [ ] Failure: can a character die, or does failure only raise the gauges?
- [ ] Tam: an accompanying NPC, or playable during Winternight?
- [ ] Strength of the Pattern’s pull: soft (rumors) or hard (forced events)?
- [ ] Tone: very faithful to the book, or visible liberties in the side quests?
- [ ] Audience: stay private, or aim for publication (see Rights)?

## Steps

Four design steps come before the code; after that, the game grows chapter by chapter, like the study.

1. **Design bible:** this document, completed, with the open decisions settled.
2. **Scene breakdown of Chapters 1 to 10:** one table per chapter (Scene | Place | Active character | Goal | Puzzle | Sign | Reward).
3. **Paper test** of the traits and gauges, with dice, on two or three scenes.
4. **First playable slice:** from the farm to the Westwood (Chapters 1 to 6), fogged map and local scenes.
5. **The leavetaking and the party** (Chapters 7 to 12): playable characters, token switching, Pursuit.
6. **Baerlon and Shadar Logoth** (Chapters 13 to 19): dreams, the first grid dungeon, the split.
7. **The rest** at the pace of the study cards.

## Rights: private use and publication

A private game that is never distributed raises few problems in practice. A public game using The Wheel of Time needs a license from the rights holders, or an original world that keeps only the ideas. This section is a guide, not legal advice: before any publication, consult an intellectual property lawyer.

### What is protected and what is not

| Element | Protected? | Note |
| --- | --- | --- |
| Text of the novels | Yes (copyright) | No copying, no long quotes |
| Invented characters, names, places | Yes, when distinctive enough | Rand, Moiraine, Emond’s Field, Aes Sedai, Trollocs |
| Plot sequence | Yes, when followed in detail | Following the book chapter by chapter is a derivative work |
| World map, symbols, invented language | Yes | The map’s design, the emblems, the Old Tongue |
| Title, logo, “The Wheel of Time” mark | Yes (registered trademarks) | Do not use it as the game’s name |
| Images and music from the TV series | Yes, separately | The series’ production holds its own rights |
| Ideas, genres, structures | No | Fleeing a village, the reluctant chosen one, a party with complementary talents, cyclical time |
| Game mechanics | No | Fogged map, inner voices, veiled talents, Pursuit |

### Three paths to publication

| Path | What it takes | Risk |
| --- | --- | --- |
| Free fan game | Nothing official; a clear “unofficial, non-commercial” notice | Still infringement, tolerated or not: can be taken down at any time |
| Official license | Agreement from the book rights holders and the video game rights holder | Costly and unrealistic for a solo project |
| Original world inspired by it | Rename and redraw all content; keep the themes and mechanics | Low if the distance is real; beware very distinctive elements (magic split into two halves, the male half tainted) |

### What to plan for now

- **Separate the engine from the content.** The code (map, scenes, traits, gauges, Pursuit) contains no names from the series. Names, places and texts live in data files. The content can then be swapped for an original world without rewriting the game.
- **Use only assets you have rights to:** images made for the game or under a free license (noting each one’s license), free fonts, free music. The planned tools (Ink, TypeScript) are under open licenses.
- **Keep the books’ text out of the game,** as in the study cards.
- **Keep an asset register:** origin, author, license.

### To check before taking any step (from memory)

- The book rights are managed by Robert Jordan’s estate, through his company Bandersnatch Group; the US publisher is Tor.
- The film, TV and video game rights were long held by Red Eagle Entertainment (and its games arm); the TV series is produced by Amazon with Sony Pictures Television. Who holds the video game rights today is still to be confirmed.
- The rights holders’ stance on fan games is not known for certain.
