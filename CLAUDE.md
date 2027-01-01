# Working on the Wheel of Time study cards

This repo mirrors a set of linked Claude Docs ("cards") that study how *The Wheel of Time* is built, with craft lessons for writing. The Docs are the source of truth; the Markdown files here are exports of them. Read this file before touching either.

## What the user does, and what Claude does

- The user pastes a chapter's text, usually followed by close-reading notes and questions on a later turn.
- **Chapter text** → make a chapter card, checked against the pasted text, then link it from the previous chapter (Next) and the Story Map.
- **Reading notes** → add a "Reader's notes" table to that chapter card (Note | Reading), then answer the questions in chat. Notes often call for new world or character cards; make them when asked or clearly implied.
- **"Make X's card"** → a new card in the matching layout below, linked from the Story Map and the chapter cards where X appears.
- After any change, export the touched cards and push them to `main` (see Upload).

## Rules for content

- **Facts from the pasted text vs memory.** Everything the pasted chapters show is checked against them. Anything from later books is from memory and must be flagged in the card's Sources section, naming the details most worth confirming.
- **Never spoil beyond what's useful, never invent.** Mark uncertain readings as readings ("often read as", "the text never says").
- **Quotes stay short** (a few words to a sentence); everything else is paraphrase. The full chapter text is **not** stored in the repo or the cards (copyright). A local copy of the books is in `books_local_only/`, ignored by git: never commit, push or quote it at length. Read a chapter from `books_local_only/text/<book>/chNN-slug.txt` (UTF-8, one paragraph per line; `text/index.md` lists every file with its word count; `clean.txt` is the whole text in one file, for searching across books). Folders run from `b00a` (The Strike at Shayol Ghul) and `b00b` (New Spring) through `b10-crossroads-of-twilight`; Books 11–14 are not in the copy. The drop caps were lost, so most chapters start with their first letter missing. `split_books.py` rebuilds `text/` from `clean.txt`.
- **Style:** plain words, short sentences, a lead sentence that states the point, tables for anything compared across items. No emoji.

## Card layouts

**Chapter card** (title `EotW Ch. N — Title`, file `chapters/b01-eye-of-the-world/chNN-slug.md`):
links lines (Up: Story Map · Previous · Next · Shadow thread; Characters: …; World: …; Tales: …), lead, Setting (Place | What it shows | What it hides), Characters (Character | Mindset | Wants | Key moment) + "Named but not on stage", a chapter-specific section if the chapter calls for one, What the reader can't decode yet (Sign | What the village sees | What it means), Reader's notes (added later), Thread setup (Thread | What Chapter N seeds | Strength), Craft lessons (numbered), Sources.

**Character card** (title `WoT Character — Name`, file `characters/name.md`):
links line, lead (the arc in one paragraph, "This card is a first version…"), Starting point (what the chapters so far show), Arc (Book | Turning point | What shifts | Why), People (Person | Role in his/her change), Senses and surroundings (signature sense, Inner senses, Places table, Objects), Peoples and powers (Group or power | Relationship over time | Effect), Craft lessons, Sources.

**World card** (title `WoT — Name`, file `world/slug.md`): links line, lead + key bullets, a section on the entity across the series (table by book), Influence (Character or thread | Effect | Card), Sources. Add a row for it in the World Index.

**Thread card** (`threads/`) and **arc card** (`arcs/bNN-slug.md`) follow the existing Shadow and Road with Elyas cards.

## Satellite cards (places, people, songs, tales, history, peoples)

Satellite cards are created when a term becomes prominent, not on every mention. A mentions index makes sure nothing is lost in between.

- **Mentions index.** `world/mentions.md` is a repo-only file (no Docs card), one row per term: Term | Kind (place, person, people, creature, song, tale, history, object, custom, power), sorted by term ignoring a leading "The" | Chapters | Card. After each new chapter card, add every newly named term and extend the Chapters column of terms named again, with a few words on how each appears. Passing names count: the chapter text is not stored, so a name left out of both the chapter card and the index is lost.
- **When a term gets its own card.** Any one of: it drives a scene, not just a mention; it appears in three or more chapters; the user asks for it; the user's notes clearly call for it. Otherwise it stays an index row.
- **Creating a card means backfilling.** Search the chapter cards and the index for the term and its variants (for Cairhien: Cairhien, Laman, Avendoraldera, Marath), and build the card's history from what they show. Fill the Card column in the index. Anything from later books is from memory and goes in Sources, as usual.
- **Updating an existing card.** Only when a chapter adds something real, such as a new row in its table, a new turn or a new fact. A plain repeat mention goes in the index only.
- **Batch it.** Do satellite work once per chapter, after the chapter card, in one pass, and name the touched cards in the chat summary.

## Claims register

Details stated from memory are tracked in one place, so they can be confirmed or corrected as the text reaches them, without rereading every card's Sources section.

- **The register.** `claims.md` is a repo-only file (no Docs card), one row per flagged claim: # | Claim | Cards | Testable from | Status. "Testable from" is the book (and, in Book 1, the rough chapter) where the text should settle it. Status is open, confirmed (Ch. N), corrected (Ch. N), reading (never settled by the text) or checked (source), for a claim far ahead confirmed outside the text.
- **At each new chapter**, after the chapter card: check only the open claims whose "Testable from" has been reached, or that the new text touches. Mark each confirmed or corrected, with a few words of paraphrase.
- **A correction** fixes the wrong statement in every card the row lists, and updates those cards' Sources lines. It goes in the same once-per-chapter pass as the satellite work. A plain confirmation changes only the register; the card's Sources line is updated the next time that card is touched anyway.
- **New claims.** Every "worth confirming" detail a new or updated card adds gets a row, with its estimated "Testable from".
- **Far-ahead claims** stay open by default. When the user asks, or when a card leans on one heavily (book numbers in a series table), it can be checked against a fan wiki and marked "checked, source".
- **Report** what was confirmed or corrected in the chat summary.

## Card registry (Docs ids)

Project id (the doc) / tab id (needed for `export`). Body node ids come from `read` on the project.

| Card | Project id | Tab id | Repo file |
| --- | --- | --- | --- |
| Wheel of Time — Story Map | 39c6027a-ad85-4a4a-8b9b-9c7af47546d2 | 8a2acc57-5afb | story-map.md |
| WoT — World Index | 5b2343ae-b46d-4ef0-8d13-ef16ffa35c00 | 2ed67aa7-5f97 | world/index.md |
| WoT Thread — The Shadow | 1c097efe-6a0a-437d-b7e6-35af9c2de4bb | 18b6d287-7995 | threads/shadow.md |
| WoT Thread — The Pattern and Ta'veren | 1852367b-2b9d-47a6-942c-b49722e65d45 | 8f22a443-6360 | threads/pattern.md |
| WoT Arc — The Road with Elyas | d4f39380-5995-4fee-89a1-fa7fd471483d | c3a79596-1be6 | arcs/b01-road-with-elyas.md |
| WoT Arc — Leaving Emond's Field (Ch. 1–10) | 55242753-ed1b-42b7-9777-26f0c51b6827 | 7e44d358-032c | arcs/b01-leaving-emonds-field.md |
| EotW Ch. 1 — An Empty Road | 5dca8815-5775-4ff1-b47a-b3151f5fe2fb | 74b41172-ef2a | chapters/b01-eye-of-the-world/ch01-an-empty-road.md |
| EotW Ch. 2 — Strangers | 65155d34-2b1e-4a0a-a896-47af022ceb2e | 168826be-c3a2 | chapters/b01-eye-of-the-world/ch02-strangers.md |
| EotW Ch. 3 — The Peddler | 444d692b-1f2f-46bd-8118-59cda6d643b1 | c952e22e-bc99 | chapters/b01-eye-of-the-world/ch03-the-peddler.md |
| EotW Ch. 4 — The Gleeman | d1d3a376-c069-4076-9311-0621e38c479b | 82f83a62-598f | chapters/b01-eye-of-the-world/ch04-the-gleeman.md |
| EotW Ch. 5 — Winternight | 9004528d-7269-4c32-924c-9d40d183e819 | bd5f4698-95f7 | chapters/b01-eye-of-the-world/ch05-winternight.md |
| EotW Ch. 6 — The Westwood | 879f8a0d-3334-42d6-9064-b032ddc569f9 | 0fb53c69-5871 | chapters/b01-eye-of-the-world/ch06-the-westwood.md |
| EotW Ch. 7 — Out of the Woods | 6cbdc39d-c76f-495c-ab2c-2a1ea63ef8a0 | d42eb4d4-9cc5 | chapters/b01-eye-of-the-world/ch07-out-of-the-woods.md |
| EotW Ch. 8 — A Place of Safety | 9dc03a7a-9fc0-49c9-bfac-8fa79acb02c8 | 07222c67-027a | chapters/b01-eye-of-the-world/ch08-a-place-of-safety.md |
| EotW Ch. 9 — Tellings of the Wheel | 105eb0f7-17e2-44b6-92f0-ca10db0cf154 | 7f0e2156-b216 | chapters/b01-eye-of-the-world/ch09-tellings-of-the-wheel.md |
| EotW Ch. 10 — Leavetaking | 39b17ef8-5a54-4f6b-8731-5fb2f80f63ff | f7394626-f716 | chapters/b01-eye-of-the-world/ch10-leavetaking.md |
| EotW Ch. 11 — The Road to Taren Ferry | 03498c1e-e236-4f96-8639-a039f8e7b376 | 343d7bb5-5d76 | chapters/b01-eye-of-the-world/ch11-the-road-to-taren-ferry.md |
| EotW Ch. 12 — Across the Taren | 84fd148d-210b-4525-a068-e67b25cb4b76 | 5555a51f-0557 | chapters/b01-eye-of-the-world/ch12-across-the-taren.md |
| EotW Ch. 13 — Choices | d755fb03-b515-417f-9a57-61a168304c82 | 3dd9f87d-a8a1 | chapters/b01-eye-of-the-world/ch13-choices.md |
| EotW Ch. 14 — The Stag and Lion | ee0cb340-6091-4ada-a698-6e0818c9430c | e06afe2f-0837 | chapters/b01-eye-of-the-world/ch14-the-stag-and-lion.md |
| EotW Ch. 15 — Strangers and Friends | 98f50345-aa34-4633-9a1e-3ca564480ebc | 61bedcc9-2d4d | chapters/b01-eye-of-the-world/ch15-strangers-and-friends.md |
| EotW Ch. 16 — The Wisdom | 80de9762-5e10-4ad0-8c18-beb752164547 | b0f549a9-e020 | chapters/b01-eye-of-the-world/ch16-the-wisdom.md |
| EotW Ch. 17 — Watchers and Hunters | ef579122-4646-41ee-9c5b-cb65181dc229 | 8ac67424-ed53 | chapters/b01-eye-of-the-world/ch17-watchers-and-hunters.md |
| EotW Ch. 18 — The Caemlyn Road | b8a763fd-6c68-4fef-b14d-ffd4676a5a9b | 1f497f9a-a889 | chapters/b01-eye-of-the-world/ch18-the-caemlyn-road.md |
| EotW Ch. 19 — Shadow's Waiting | dbd38ba6-44d1-44f7-bf87-8e41813d8454 | b0ca9180-107f | chapters/b01-eye-of-the-world/ch19-shadows-waiting.md |
| EotW Ch. 20 — Dust on the Wind | affa8200-6b2d-401a-ba88-bd8f34f12f0e | 0ed04bc2-0e60 | chapters/b01-eye-of-the-world/ch20-dust-on-the-wind.md |
| EotW Ch. 21 — Listen to the Wind | f31af125-f3b2-4c5d-907b-a5994a8c643d | 63a454cd-d8a6 | chapters/b01-eye-of-the-world/ch21-listen-to-the-wind.md |
| EotW Ch. 22 — A Path Chosen | cbfeb721-99b0-4376-b8cc-306410d29a87 | 9a03a929-8701 | chapters/b01-eye-of-the-world/ch22-a-path-chosen.md |
| WoT Character — Rand | 7cdd511c-0de1-4c69-bf0b-44cacc3ce25e | 165c3ba5-0a92 | characters/rand.md |
| WoT Character — Mat | 22ea6a69-5461-4268-a0fa-ce23935aed12 | 114b10cb-1e77 | characters/mat.md |
| WoT Character — Perrin | 25cf1688-25f1-429b-a6dd-1542184d0e8b | 747663dc-5dc0 | characters/perrin.md |
| WoT Character — Egwene | 025ef0fd-df8c-4aed-bfee-ebdc06238285 | 59a2417f-5134 | characters/egwene.md |
| WoT Character — Nynaeve | 7b9cc816-d9d2-43a4-81b1-872b67bc5c63 | dfe2a301-ab81 | characters/nynaeve.md |
| WoT Character — Moiraine | a71a9423-1a4f-4725-bafb-236b3158c19e | 96fe0e8a-c2cb | characters/moiraine.md |
| WoT Character — Lan | d20f9576-f2b0-457c-8b1a-9328eadbcbae | f577ca5f-4642 | characters/lan.md |
| WoT Character — Faile | 52d4e435-7f39-433c-b038-e8c9c3c98664 | 15ab2687-3143 | characters/faile.md |
| WoT Character — Padan Fain | b65e563d-050f-44f7-98e9-cdb0bc3050f2 | cd2f354a-6837 | characters/padan-fain.md |
| WoT Character — Thom | c0e01687-c497-400b-be60-ed03b667a911 | fa3e445e-fcab | characters/thom.md |
| WoT Character — Tam | 05616f06-108f-497f-aeab-332983360b52 | 9bd1b38e-7bd0 | characters/tam.md |
| WoT Character — Min | 6290fff5-bea4-4f17-9fb7-e670be9872b7 | 5ea324c1-8809 | characters/min.md |
| WoT Character — Bornhald | 215a2139-d3c0-4cdd-a911-7389ea5361fa | b41087ae-ea26 | characters/bornhald.md |
| WoT Character — Bayle Domon | 079b5ab8-9c55-45cb-ac31-bbd297870a90 | c2e25af2-6f5f | characters/bayle-domon.md |
| WoT — The Two Rivers | 6dfbe6fd-aa16-4a33-a1fb-c7c32d3be632 | 95243809-6bec | world/two-rivers.md |
| WoT — Ghealdan | f9f6ffa7-06e3-422a-8fe7-a67a5c8fb72f | 74414696-58ff | world/ghealdan.md |
| WoT — Illian | 533be7ee-a15a-4e04-957b-eb4dc2d372b9 | a2933d87-f7ef | world/illian.md |
| WoT — Tar Valon and the White Tower | 2b19d530-4845-4606-b4f8-baa4e0730584 | 4b479aa7-e9c4 | world/tar-valon.md |
| WoT — Children of the Light | 66e823a9-f28f-4cd7-8c32-16936eafa99f | a2d27180-e695 | world/children-of-the-light.md |
| WoT — Tales and Legends | f7c54d38-b260-494a-9ff3-ad8bd1914c04 | 28ec65a6-3eaa | world/tales-and-legends.md |
| WoT — Manetheren | d1a3216a-5b67-439f-991f-e729a1016aae | 9b45e123-493c | world/manetheren.md |
| WoT — Stedding | abc0b220-0444-404b-aa8f-3cefa7dac606 | 18b411fe-00c9 | world/stedding.md |
| WoT — Aes Sedai | b2bfd1de-ec51-46ee-8c6d-32c29daada7b | b66cacd2-9a8a | world/aes-sedai.md |
| WoT — Aiel | e5c21981-9b94-429b-b19e-fc9201e85c2f | fda28933-e10c | world/aiel.md |
| WoT — The Aiel War | 302a1c63-0f00-44a6-9b6b-f106885e579d | a1caebb1-b6de | world/aiel-war.md |
| WoT — Emond's Field Villagers | 38aefb21-a1c4-45db-bde0-6e2dc2edac08 | 2ee6e328-0e33 | world/emonds-field-villagers.md |
| WoT — Taren Ferry | ca193f86-f4e9-4a1d-a621-c38149bc44d0 | ab6ec96f-ef86 | world/taren-ferry.md |
| WoT — Baerlon | 8b23ca4f-44f3-4ea5-b3ab-22497e3acda9 | fdbb3073-6323 | world/baerlon.md |
| WoT — Ba'alzamon | 4f613ba7-8fd2-4f1b-b1e4-c82504a57bdf | 859a964d-cb33 | world/baalzamon.md |
| WoT — Shadar Logoth | c4d64cab-d780-4aab-835a-b1f3938c41b8 | 6da82122-8d12 | world/shadar-logoth.md |
| WoT — Saldaea | 5ea18902-8f3e-461e-be92-0e60cd4c75a3 | ca807df1-7093 | world/saldaea.md |
| WoT — Caemlyn | bafa67fe-e6a9-4cb5-a001-0c92f1bd7e3d | bdc8448a-9f7b | world/caemlyn.md |
| WoT — The Arinelle | f1720cf9-7332-43ac-85d3-74198dd5eec9 | 73fec3ac-f6de | world/arinelle.md |
| WoT — The One Power | 6a633273-05f7-4e5a-81e8-313df1611a40 | 5cbcbb64-746f | world/one-power.md |
| WoT Game — Design Document | 3a766b8b-0bea-4299-b19c-c2f9685b542d | 511ef4ec-3452 | game/design.md |

Add a row here for every new card. The doc link is `https://claude.ai/code/artifact/<project id>`.

## Working with Claude Docs

- Load the docs skill / `guide topic.index` first in a new session. New card: one `batch` birth with a pending block per section, `Artifact open` the link, then fill one section per `update`.
- Links between cards are mention chips: `"blocks":{"k":{"type":"mention","ref":"project/<id>"}}`, placed in `with` (or `source`) **beside** `from` and `as`, never inside `from`.
- Whole-block `replace` needs `ifHash` + `ifRev`; `find` targets don't. Table rows are added with `insert` `"as":"blocks"` (see `topic.editing`).
- Mentions often come back without a label and then export as the word `Doc`. Note the order of chips you sent; fix each `Doc` in the repo file by hand after export (or via `UP_TARGETS` for "Up: Doc").

## Upload to GitHub

1. `export` each changed card (`format: markdown`, `file` = tab id).
2. `python3 tools/save_exports.py "<export name>.md=<repo path>" ...` writes them and checks byte counts.
3. Replace any `Doc` placeholder with the right card title. In `threads/shadow.md`, replace the `&#91;embedded content: …\]` placeholder with `![The Shadow has one master but many competing servants](../images/shadow-chain-of-command.png)`.
4. For a new card, add its title and path to `TITLES` in `tools/link_cards.py`, and a link in `README.md`.
5. `python3 tools/link_cards.py`, then check links:
   ```
   python3 -c "
   import os,re,glob
   for f in glob.glob('**/*.md',recursive=True):
       for m in re.finditer(r'\]\(([^)#]+\.(?:md|png))\)', open(f,encoding='utf-8').read()):
           if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f),m.group(1)))): print('BROKEN',f,m.group(1))
   "
   grep -rn '\bDoc\b' --include=*.md characters chapters world threads story-map.md
   ```
6. Commit to `main` and `git push origin main`.

## State of the study

- Book 1, Chapters 1–22 have cards, and an arc card sums up Chapters 1–10 (Leaving Emond's Field). The party split in Chapter 20. Next: Chapter 23.
- Game: `game/design.md` is the design document for a private game built on the cards. The user comments it in Docs; update it there, then export. Comic-style interludes are being tested in `game/comics/` (repo-only drafts): `ch01-opening.md` is a storyboard checked against the text (the panels are described there; the old HTML mock-up was dropped). Images are made with ComfyUI (local API): `characters/<name>/look.md` holds each character's prompt block and `ref/` his reference images; `objects/<thing>/look.md` each recurring object (the cart); `locations/westwood/look.md` the one description of the forest for every panel (built in block-outs by `tools/westwood.py`); `locations/<place>/look.md` each place's layout, with a 3D block-out in `blockout/` (scene script in `tools/scenes/`, editable `.blend` via `tools/blender/`); hands are posed hand meshes from MPFB, the MakeHuman add-on installed in Blender 5.3 (`tools/blender/mpfb_hand.py` with a pose file in `tools/poses/`, placed in a scene by `tools/hand_place.py`, with an OpenPose guide of the joints); `tools/` holds the scripts; `panels/` holds each finished panel in its own folder (final 2x and 1x on top, `steps/` with the bases, re-pasted zooms and settings JSON, a `README.md` with the chain of commands) and `panels/LOG.md` logs every pass (script, settings JSON, verdict, lessons). Keep only key images in the repo; candidates can be remade from script + settings. Old test scripts and ComfyUI graphs are in `tools/archive/`. Art direction: dark, painterly or ink-and-wash, in the spirit of the Witcher games; no cartoon, superhero or manga look.
- Open ideas: cards for Whitebridge (when someone arrives there), Tinkers, Cairhien; an arc card for Winternight; the Tales card grows with each chapter.
