# How to audit the concordance

These notes contain the solution. Only the 33 PNGs in `environment/assets` go into the image. The solver reads `instruction.md` separately.

## Source and construction

Ge et al. published [OBWX](https://doi.org/10.5281/zenodo.20037584) with catalogue entry, period and exemplar identifiers. See the [dataset paper](https://www.nature.com/articles/s41597-026-08702-1) and [NOTICE](../NOTICE). These are printed examples from the 2008 edition indexed by source 005. The record supplies the correspondences across periods. The 8 × 8 arrangement, cuts and packet permutations are constructed for this task. There is no claim that a historical document was found in these pieces.

We selected eight families of eight entries with repeated structural features such as buildings, hands, vessels, birds and drums. See the fixed list in [pack.py](pack.py). Within each entry, take source examples 01–04 in each of the first three periods and 01 in small seal. The first three form the index card. The remaining four examples occupy the cut sheet. The draw and packet permutations use fixed seeds. No model votes or hand-estimated coordinates enter the key.

- [specimens.json](specimens.json) lists relative path, x, y, width, height and original JPEG SHA-256 per specimen. Index coordinates are page-relative. D coordinates refer to a corrected 640 × 640 fragment. Origins are top left. Null means an exterior blank.
- [pages.json](pages.json) records the delivered PNG hashes. [verify.py](verify.py) checks the reference against those pages and the ledger independently of the generator. With the source tree it additionally compares every source file hash and every decoded RGB sample.
- The Docker oracle replays the logged layout to test the harness. It does no recognition. [geometry.py](geometry.py) separately checks conditional identifiability.

## Solvability and the remaining visual judgment

Match junctions and enclosures across the three examples of a card, then use their analogues in the other periods. Treat local similarities as hypotheses until the four neighborhoods agree. The following checks use 1-based positions.

1. In A41 the small enclosure sits above a forked stroke. The isolated specimen on D48 has the dot-like form of the upper mark over a fork after a 90-degree clockwise turn. B63 shows the transition from an enclosure to a dot. This is the early form of 正. A lone oracle-bone quadrant must be at the upper-left corner of the whole table. At the opposite corner D21 has the regular roof and stacked interior strokes of the seal form of 宔.
2. Compare A78 and A13. Both have a peaked roof above long supports. The small inner enclosure below the upper storey recurs on B67 and C81 for 高. The corresponding lower space stays open on B56 and C27 for 京. Even pooling these two with 亳 and 享 still permits recovery.
3. The cup on a stem and branching top make 豊 and 豐 especially close. Compare A31/B38/C43 against A12/B55/C84. In the seal examples D51 and D86 the latter has two side-by-side branching stacks. D51 in its supplied orientation also ties the top-right form of 逆 to the bottom-left form of 鳴 and bottom-right form of 家. All four are different entries.
4. Compare the extra side marks of 彭 (A42), the attached implement of 鼓 (A22) and the simpler central form of 壴 (A66). The three need not be separated to establish their layout. The A cards for these entries belong to three different rows, their B cards to three different columns and their C cards to three different blocks.

### Checking the geometry with incomplete distinctions

The following is a **conditional** check. It assumes a reader can associate examples with visual groups. A source-derived group label stands in for that observation. The program does not establish that a reader can always make it correctly from pixels.

[geometry.py](geometry.py) pools 34 entries into 14 sets, leaving 30 singletons. It uses these same 44 groups throughout A, B, C and D. Its observation adapter converts the upright ledger to the supplied quadrant order and strips locations, corrective angles and period labels before solving.

- Every A packet crosses every B packet once. Assign singleton group intersections and remove each used mark from that row and column. Propagation fills the grid. Each C packet then fits one 2 × 4 block by membership.
- When two singleton marks in a D fragment belong to different A packets, those packets must be adjacent. The edges form a path through all eight A packets. The B packets give a second path. Each path allows two directions.
- Test all four direction combinations against the ordered quadrant groups and blanks under the four turns. Only two layouts fit, related by a global half-turn. Recognizing the period of the isolated 正 corner eliminates that ambiguity. The surviving result recovers every ID and angle. Given the grid, the 196 oriented interior tuples differ pairwise in at least two places. Even three of four coarse marks suffice to locate and orient any interior fragment.

No numerical tolerance is needed. Page, slot and quarter-turn are discrete. The four corners alone admit 24 assignments before considering the ink, even granting the four corner fragments and how to turn them to satisfy the blanks. A uniform blind guess on these alone has success probability 1/24.

## Reproduction

Run in the task root with Python 3.11 and Pillow. The recorded build used Python 3.11.9 and Pillow 12.3.0. Different PNG encoders can produce different file hashes. The independent pixel check uses the delivered pages and original JPEGs.

```sh
python authoring/verify.py
python authoring/geometry.py
python authoring/trials.py

# Optional source check and rebuild after extracting OBWX.zip
src=/path/to/OBWX
tmp=$(mktemp -d)
python authoring/verify.py --source "$src"
python authoring/pack.py "$src" "$tmp/assets" "$tmp/records"
cmp "$tmp/records/key.json" tests/reference.json
cmp "$tmp/records/specimens.json" authoring/specimens.json
```

## Self-evaluation

Two independent GPT-6.3 High (gpt-6.3-astra, high reasoning) Codex agent sessions received byte-identical copies of the 33 PNGs and instruction. Local Python and image inspection were available. Both sessions were instructed to stay within their input directories, with no web search, external data or pretrained models. Both reported no web or external data use (web_search = 0). Isolation was by instruction, without an OS-level network blockade.

| Run | A /64 | B /64 | C /64 | D incl. turn /81 | Total /273 | Reward |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 64 | 64 | 64 | 81 | 273 | 1 |
| 2 | 64 | 64 | 62 | 81 | 271 | 0 |

Run 2 exchanged C73 and C75 at (5,5) and (6,5). Both belong to C7, so block membership alone cannot decide this pair. Compare the small heads and short lateral bars on C73 with the fourth Warring States specimen on D35 (top right after correction). Contrast the spreading tail strokes on C75 and the example on D89. The source files are from entries 1269 (隻) and 1397 (鳥). This pair is **not** pooled together in the grouping check. A correct independent solution is evidence of feasibility. The other trial missed only that pair. Both reproduced the entire topology, so frontier difficulty remains the main concern under §2.3.

[Submitted JSONs](trials) preserve the model answers, with line endings normalized. Run `python authoring/trials.py` to reproduce the counts and binary rewards.

The earlier development versions used a different set of characters. Two runs solved a pilot with known A/B order and upright pieces. With shuffled packets and rotated pieces on that first character set, the scores were 273/273 and 271/273. Family selection was revised after those pilots. The current board uses the fixed selection above with different permutations. Prior pilots are excluded from the current scores.

See [the baseline report](baselines.md) for ten blind settings and ten additional runs supplied with the true A/B packet order and D angles. The best blind count was 17/273. Even with those hints, the best was 127/273. Two pixel-free controls respecting packet structure, filename order and page byte-count order, got 7/273 and 2/273. One deliberately wrong turn got 272/273 and reward 0. The frozen layout got 273/273 and reward 1.
