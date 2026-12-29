# Blind self-evaluation

Each session was started independently with the model explicitly set to gpt-6.3-astra and reasoning effort high. The solver received the task prompt and copies of the input images, could inspect intermediate results and execute local Python, and was instructed to use no online resources, other task files, downloaded weights or external fonts. It reported zero web searches and no external data use. This was a local Codex evaluation outside Harbor, without enforced network or filesystem isolation. Solve times were not compared. The evaluator used the final answer saved before scoring. No correctness feedback was sent during solving.

| Session | Reward | Diagnostics without partial credit | Submitted values |
| ---: | ---: | --- | --- |
| 1 | 0 | 10/10 profiles, 27/30 lines, 285/288 characters | [JSON](blind-1.json) |
| 2 | 0 | 10/10 profiles, 29/30 lines, 287/288 characters | [JSON](blind-2.json) |

In session 1 the agent classified the profiles correctly, fitted an elliptical defocus model to the controls and inspected constrained Fourier reconstructions. Its answer had the expected row lengths and exact character count. It misread two open forms as closed ones and missed the second of two touching stems. See the held-out original checks in [README.md](README.md). Two earlier Codex GPT-6 sessions scored zero with 287/288 and 285/288 characters. Those are separate from the requested model evaluation. A smaller single-profile feasibility trial had succeeded. Session 2 recovered every profile, 29 of 30 complete lines and 287 of 288 characters. Both trials failed at exactly the same position in F, line 3, character 9. Both camera transcripts and the withheld sharp photograph agree at this location. See the separate analysis of adjacent stems. The two-trial result is evidence about this input, not a model-wide failure rate. [Session 1 method](trial-1.md). [Session 2 method](trial-2.md).

## Verification

The archived JSONs are for reviewer use only. Object formatting has been normalized. The raw submission and normalized file digests are distinguished in evaluation.json. Run the following from the task root, changing the session number if needed.

    python3 tests/evaluate.py authoring/blind-1.json /tmp/reward.txt /tmp/report.json

The model-visible workspace contains only PNG files, with only IHDR, IDAT and IEND chunks. Both a fixed assignment from sorted public identifiers and a corresponding file-size ordering without opening the images scored zero. Each used constant guesses for unknown fields. These two negative controls do not prove absence of all shortcuts. Reordering JSON keys preserved full credit. Extra keys, wrong value types and the empty object scored zero. The sorted asset digest covers one line per image with filename, one space, lowercase SHA-256 and LF. The binary outcomes describe these sessions only.
