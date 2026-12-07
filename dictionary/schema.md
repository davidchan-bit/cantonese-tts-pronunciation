# Pronunciation Dictionary Schema (v2)

File: `pronunciation_corrections.json`

```json
{
  "version": 2,
  "entries": [
    {
      "word": "銀行",
      "correct": "銀航",
      "reading": "ngan4 hong4",
      "wrong_reading": "讀成 ngan4 hang4",
      "context": "銀行（金融機構）",
      "example": "銀行話下晝三點先開門。",
      "status": "active",
      "confirmed": true,
      "created": "2026-12-06"
    }
  ]
}
```

## Fields

| Field | Meaning |
|---|---|
| `word` | The original word, as it appears in display text and subtitles. |
| `correct` | The homophone substitution, used ONLY in the text sent to TTS. |
| `reading` | Target Jyutping of the original word, with tone numbers. |
| `wrong_reading` | How the engine misreads the original (for the record). |
| `context` | Which sense / word the entry applies to (polyphones differ by word). |
| `example` | A sentence where the error was observed. |
| `status` | `pending` or `active`. |
| `confirmed` | `true` only after a human has confirmed it by ear. |
| `created` | Date the entry was added (YYYY-MM-DD). |

## Workflow

1. **add** — a new entry starts as `pending` (`confirmed: false`). It does
   nothing: the synthesiser applies only `active` entries.
2. **confirm** — after a human has heard the substitution read correctly in
   at least 3 different contexts with no obvious side effects, set
   `status: "active"` and `confirmed: true`.
3. **disable** — set `status: "disabled"` to stop applying an entry without
   deleting its record.
4. **remove** — delete the entry entirely.

## Application rules

- Apply only entries with `status == "active"`.
- Longest match first (whole-word priority): `糾纏` is matched before `纏`.
- Substitution happens only in the text sent to TTS. Display text, subtitles,
  and stored text always keep the original word.
- A substitution is per-word, not per-character: the same character can need
  different substitutions in different words （文白異讀）.
