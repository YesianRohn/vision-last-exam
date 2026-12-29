#!/usr/bin/env bash
set -euo pipefail
ws="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$ws"
# Frozen answer for harness regression. See authoring/ for independent visual evidence.
cat > "$ws/answer.json" <<'END_RESULT'
{
  "A": {
    "lines": [
      "FYz2QULueE",
      "xZAniDGknm",
      "r3TaZGT"
    ],
    "profile": "Y"
  },
  "B": {
    "lines": [
      "zMx9Z8qvSM",
      "YFbtBfjL67",
      "8i5724J5"
    ],
    "profile": "X"
  },
  "C": {
    "lines": [
      "GMbDvUgBG",
      "eFLaeU4uT6",
      "zNQG4YTS"
    ],
    "profile": "X"
  },
  "D": {
    "lines": [
      "5sqq5LwiqP",
      "uhGBFVTsVk",
      "iRzF3qchUR"
    ],
    "profile": "Y"
  },
  "E": {
    "lines": [
      "ACjG4v3Fhc",
      "L2UKbuwJE6",
      "z7U8KuWrM"
    ],
    "profile": "Y"
  },
  "F": {
    "lines": [
      "EhhxNi2dWr",
      "mKKzeLZR2e",
      "uF7ECv3ff2"
    ],
    "profile": "Y"
  },
  "G": {
    "lines": [
      "BvhcCckzuN",
      "knhkkBTfR3",
      "YD5SBYT5i"
    ],
    "profile": "Y"
  },
  "H": {
    "lines": [
      "9EGqyqebNR",
      "QBqZtixtr3",
      "qwCeqPDhL"
    ],
    "profile": "X"
  },
  "I": {
    "lines": [
      "aTAqtNZMvR",
      "PDMxqZdfEM",
      "s6s7qFytaz"
    ],
    "profile": "X"
  },
  "J": {
    "lines": [
      "zJ2ZwzaZHu",
      "Jnh2rKkRwu",
      "6UAQYhXbj"
    ],
    "profile": "X"
  }
}
END_RESULT
