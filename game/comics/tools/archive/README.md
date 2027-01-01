# Archived scripts

Scripts and ComfyUI graphs from the first image tests (Dec 29–30, 2026: panel A2, the travellers on the Quarry Road, log passes 1–13 in `../../panels/LOG.md`). They chose the style (Cheyenne 2.2 + c-mix) and the repaint method, then were replaced by the block-out pipeline in `../` (`blockout.py`, `scenes/`, `render_blockout.py`, `repaint_blockout_region.py`, `upscale_tiles.py`). Their images were removed from the tree on Dec 31 and are in git history up to commit 56b95eb. Kept for reference; their output paths point to the old `style-test/` folder.

`hand_closeup.py` (Dec 31) is the block-out of the first panel 5, a close-up of Rand's hand on the nock (log passes 74–84). The user found the hand and the angle odd: the bow is in his right hand in panel 4, so his left hand touches the nock, and the hairs barely show. The panel was redone as a medium close-up (`../scenes/rand_ready.py`). Its images were never committed; copy the script back to `../scenes/` to run it.
