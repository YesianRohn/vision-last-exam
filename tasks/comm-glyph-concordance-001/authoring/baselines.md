### Classical baselines

Run the following commands from the task directory. The recorded runs used Python 3.11.9, NumPy 2.2.6, OpenCV 5.0.0 and SciPy 1.14.1. Prediction and grading are separate processes.

```sh
export OPENBLAS_NUM_THREADS=1
out=$(mktemp -d)
python authoring/baselines.py environment/assets "$out/blind"
python authoring/measure.py tests/reference.json "$out/hints.json" --emit-hints
python authoring/baselines.py environment/assets "$out/assisted" --hints "$out/hints.json"
python authoring/measure.py tests/reference.json "$out/blind"
python authoring/measure.py tests/reference.json "$out/assisted"
```

All ten blind predictions were produced before extracting any hints. In the **assisted diagnostic**, the solver receives 97 privileged values extracted from the reference. They specify eight row assignments for A pages, eight column assignments for B pages and all 81 corrective angles in fragment-ID order. This leaves the within-page permutations, C packet layout and D positions unknown. It tests whether knowing these two kinds of alignment suffices for a classical method. These scores depend on privileged information and are excluded from the blind evaluations.

**Method.** Threshold below 128, crop the foreground box, normalize to 48 by 48 and compare cosine similarities. Each setting uses either direct matching or the better of direct and horizontally reflected *exemplar* matches. No fragment is reflected. Descriptor scores combine the strongest and mean match to the three exemplars on a card and are standardized across candidate cards. Same-period comparisons receive triple weight.

The blind solver initializes A and B by packet number and frees their order after initialization. It tries four rotations for each D candidate at each intersection, respecting blank quadrants. It alternates between an assignment of fragments to intersections and nested assignments of cards to regions and pages to rows, columns or blocks, for at most 20 iterations. This is a local heuristic. An incorrect starting page order can propagate to the entire board. The scores establish neither a performance bound nor uniqueness.

| Features | Blind | Blind + reflection | Assisted | Assisted + reflection |
| --- | ---: | ---: | ---: | ---: |
| 12- and 24-pixel occupancy | 14 | 15 | 48 | 53 |
| Nine-bin gradients on a 6 by 6 grid | 12 | 17 | 118 | 127 |
| Horizontal and vertical projections | 9 | 4 | 78 | 48 |
| Distance field | 5 | 7 | 32 | 56 |
| Mean standardized scores | 14 | 7 | 82 | 110 |

Each score counts exact restored positions out of 273. D requires the correct ID and angle together. All twenty predictions earned reward 0. Gradients with exemplar reflection performed best in both settings. The blind run recovered 4/64 A, 4/64 B, 3/64 C and 6/81 D positions (17/273). With hints it recovered 30/64, 29/64, 31/64 and 37/81 (127/273). Even the best blind rotation estimate alone, from the reflected ensemble, got 50/81 angles right and placed only 5/81 fragments correctly.
