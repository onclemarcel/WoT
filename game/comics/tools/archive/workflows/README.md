# ComfyUI workflows

One workflow per pass, taken from the graph ComfyUI stored in the pass's own output image. Each file is the exact graph of one image named below. The numbers match the passes in `../../../panels/LOG.md` (passes 1–13; their images were removed from the tree and are in git history up to commit 56b95eb).

**To open one:** drag the JSON file onto the ComfyUI canvas, or use Workflow > Open. These are API-format graphs, with no node positions saved: ComfyUI lays the nodes out itself, so you may need to tidy them.

**Input images:** `LoadImage` nodes name files in ComfyUI's input folder (`C:\Users\march\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input\`). The scripts overwrite those files on each run, so a crop or mask there may come from a later run than the workflow. To remake an image exactly, run the script in `../`; it rebuilds its inputs. The workflows are for viewing and hand-tweaking.

| File | Pass | Made |
| --- | --- | --- |
| `01-style-test.json` | 1, style test | `p02-a-ink-s1001.png` |
| `02-style-test-v2.json` | 2, corrected prompt | `p02-c-mix-v2-s1001.png` |
| `03-scribble-controlnet.json` | 3, line sketch through ControlNet | `p02-cn-rv-s5555.png` |
| `04-depth-small-figures.json` | 4, first depth map | `p02-depth-cn50-s1001.png` |
| `05-depth-b.json` | 5, depth map b | `p02-depth-b-s1001.png` |
| `06-repaint-character-a.json` | 6, character repaint with IP-Adapter | `rand-d65-s1.png` |
| `07-repaint-character-b.json` | 7, soft mask and Differential Diffusion | `rand-d70-s1.png` |
| `08-depth-c.json` | 8, depth map c (mare in proportion) | `p02-depth-c-s1001.png` |
| `09-repaint-character-props.json` | 9, character repaint over painted prop guides | `rand-d70-s1.png` |
| `12-region-repaint-mare.json` | 10/12, region repaint with a depth guide | `mare-s2.png` |
| `12-region-repaint-cart.json` | 10/12, region repaint with a line-art guide | `cart-s2.png` |
| `12-region-repaint-tamlegs.json` | 11/12, region repaint without ControlNet | `tamlegs-s1.png` |
| `13-cheyenne-depth-base.json` | 13, Cheyenne + c-mix base: **the chosen style** | `p02-chey-cmix-s5555.png` |
| `sheet-v1.json`, `sheet-v2.json`, `sheet-v3.json` | Character sheets, three passes | `rand-body-s11`, `rand-body-v2-s22`, `rand-body-v3-s22` |

The templates to start from for new panels are 13 (base scene), 09 (character repaint) and 12 (region fixes). Their checkpoint should be switched to Cheyenne (28 steps, CFG 5.5, dpmpp_2m karras), as in 13.
