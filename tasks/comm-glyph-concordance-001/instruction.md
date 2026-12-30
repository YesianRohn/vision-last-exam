# Restore the four corners of a palaeographic concordance

A catalogue of 64 ancient Chinese character entries was laid out in an 8 by 8 square. Its row, column and block indexes survive, but both the packet order and the card order inside each packet have been lost. A separate sheet of additional examples was cut **through the middle of each entry**, leaving 81 fragments in unknown quarter turns. Reconstruct the three indexes and the cut sheet.

You only need to match entries. No modern Chinese readings, translations or claims of direct descent between specimens are required.

## Three indexes

In `/workspace`, each of A1.png through A8.png, B1.png through B8.png and C1.png through C8.png has **two columns by four rows of cards**. Number the eight cards on a page 1 through 8 in reading order, left to right, then top to bottom. The ID is the page stem followed by the one-digit slot. For example, on a hypothetical page X9, X96 would mean the right card on the third row.

Each card shows three different examples filed under one character in a single period. All three indexes cover the same 64 entries exactly once each.

- A shows oracle-bone forms. Each page covers one whole original row. Its row number is lost.
- B shows bronze forms. Each page covers one whole original column. Its column number is lost.
- C shows Warring States forms. The original grid is partitioned into eight non-overlapping blocks, each two rows high and four columns wide, starting at the upper left. Each page covers one whole block. The correspondence between C pages and blocks is unknown.

The three examples within a card stay together and these index cards are upright. Page numbers are identifiers only. The eight cards on each page have been shuffled independently.

## The cut sheet

Each entry of the original grid also had a square of four **other** specimens in this fixed arrangement, shown upright.

| Entry | Left | Right |
| --- | --- | --- |
| Top | Oracle bone | Bronze |
| Bottom | Warring States | Small seal |

Vertical and horizontal cuts down the middle of every entry separated its four specimens. Consequently the four quadrants of a fragment come from **different neighboring entries**. The fragments form a 9 by 9 grid of intersections, including the outside border. There is no wraparound. Each fragment has been independently rotated by a multiple of 90 degrees as a unit. There are no reflections.

Files D1.png through D9.png each show **three columns by three rows of fragments**. Number the nine slots in the same reading order and use the same ID convention. All 81 fragments were shuffled together. In the restored orientation, blank outer quadrants point outside the table. Inside a fragment the thin cross separates its quadrants. Wide gray gutters separate cards or fragments.

After turning each fragment upright, for an entry at row r, column c, the four pieces to reunite are as follows. All indices start at 1.

| Form | Position of fragment in the restored 9 by 9 grid | Quadrant within that fragment |
| --- | --- | --- |
| Oracle bone | (r, c) | bottom right |
| Bronze | (r, c+1) | bottom left |
| Warring States | (r+1, c) | top right |
| Small seal | (r+1, c+1) | top left |

Specimens are distinct printed exemplars. The same entry can change orientation, proportions and even apparent components between periods. Compare recurring junctions, enclosed spaces and attached strokes across variants. A fragment must work for **all** entries it touches. Use the index memberships and neighboring fragments to resolve local ambiguities.

## Answer

Write `/workspace/answer.json` as one JSON object. Output every restored grid as rows, always top to bottom and left to right, **including B**. Keys denote restored rows, not source filenames.

- Keys A1 through A8, B1 through B8 and C1 through C8 each hold an array of eight card IDs for that row of the original 8 by 8 grid.
- Keys D1 through D9 each hold an array of nine strings for that row of the restored 9 by 9 grid. Each string must be the fragment ID, an @ sign and the **clockwise rotation to apply to the supplied fragment to restore it**. The only allowed suffixes are `@0`, `@90`, `@180` and `@270`. For example, `Z92@270` in a fictitious bank means turn that fragment a quarter turn counterclockwise.

There are 33 keys. There are no rotation suffixes in A, B or C. Use every source ID exactly once in its own bank. IDs are exact case-sensitive strings, without added spaces. Object key order does not matter. Array order matters. For syntax only, a row in a fictitious three-column bank might be `"Z7": ["Z84", "Z39", "Z92"]`.

Submit a regular file of at most 1,048,576 bytes, UTF-8 without BOM. No symbolic links, duplicate keys, non-finite numbers, extra fields or missing entries. Reward is 1 only for the complete exact reconstruction. All other submissions score 0.
