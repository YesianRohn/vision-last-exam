# Reconcile two optical profiles and recover the e-ink records

A reading station used two calibrated optical profiles, X and Y. Its query photographs were shuffled. Identify the profile of every query, then read every line with its original letter case.

## Files

All files are 16-bit grayscale photographs in /workspace/.

- A.png through J.png are ten defocused query exposures. Each profile produced exactly five. There are no sharp query views.
- X_point.png and Y_point.png show a small dark point target and its light surrounding field, imaged with the corresponding defocused camera setting.
- X_sharp.png and X_blurred.png show a separate control display captured simultaneously by two cameras using profile X. The Y pair follows the same naming rule. The two cameras can differ in geometric scale, brightness and registration.

Within each profile the display typography, imaging setup and blur setting are consistent between the control and queries. The two profiles have different typefaces and optical blur. Use the supplied controls to identify each profile. There is no need to name the typeface.

Each display contains three upright rows of random ASCII letters, digits and spaces. Each row originally contained ten positions counting spaces. The middle row has no spaces. Remove all spaces, including internal ones, but keep the exact letter case. Read each row from left to right, in top, middle, bottom order.

## Submission

Write one UTF-8 JSON object to /workspace/answer.json. Its keys are exactly the ten uppercase query letters A through J. Each value is an object with exactly two keys. The value of "profile" is the uppercase string "X" or "Y". The value of "lines" is a list of three nonempty ASCII alphanumeric strings in the specified order. The following is a partial schematic with placeholders only.

```json
{
  "<query letter>": {
    "profile": "<profile letter>",
    "lines": ["<top>", "<middle>", "<bottom>"]
  }
}
```

Score 1 only for exact agreement on every profile assignment and all 30 strings. Otherwise score 0. JSON object order is irrelevant. Array order matters. Whitespace inside a submitted string, malformed JSON, non-finite numbers, duplicate keys, any extra or missing field, wrong types and missing answers score 0.
