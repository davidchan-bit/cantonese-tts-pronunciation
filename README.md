# Qwen3-TTS Cantonese Pronunciation Correction

## 粵語介紹

呢個項目係為咗修正 Qwen3-TTS 讀錯香港粵語發音而設嘅。

Qwen3-TTS 冇粵拼輸入，佢靠自己內置嘅 G2P 模型去決定每個字點讀——但係呢個模型有唔少粵語字讀錯（錯聲調、錯讀音、吞咗韻尾）。我哋嘅做法係喺合成之前，將已知讀錯嘅字換成 Qwen 讀得啱嘅同音字。顯示文字同字幕永遠保留原文，淨係送去 TTS 嗰段文字先至做替換。

字典入面每條規則都要經過真人耳測先至生效，ASR 只係初步篩選，唔可以自動啟用。最終評分永遠係人耳，唔係機器。

## 普通话介绍

本项目用于修正 Qwen3-TTS 读错香港粤语发音的问题。

Qwen3-TTS 没有粤拼输入，它依靠内置的 G2P 模型来决定每个字的读音——但这个模型有不少粤语字读错（错声调、错读音、吞韵尾）。我们的做法是在合成之前，把已知读错的字换成 Qwen 能读对的同音字。显示文字和字幕永远保留原文，只有送去 TTS 的那段文字才做替换。

字典里的每条规则都要经过真人耳测才能生效，ASR 只是初步筛选，不能自动启用。最终评分永远是人耳，不是机器。

## English introduction

A pronunciation-correction dictionary, verification tooling, and test set for
Hong Kong Cantonese speech synthesis with
[Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS).

Qwen3-TTS has no Jyutping/phoneme input channel, so it decides the reading of
each character with its own internal grapheme-to-phoneme (G2P) model — and that
model gets a noticeable number of Cantonese words wrong (wrong tone, wrong
reading, dropped final consonants). This project corrects those errors at the
text layer: before synthesis, known misread words are replaced with
homophones the engine reads correctly. Display text and subtitles always keep
the original words; only the text sent to TTS is substituted.

## What is in here

| Path | What it is |
|---|---|
| `dictionary/pronunciation_corrections.json` | The correction dictionary (v4 format). 33 entries: 32 active, 1 pending. |
| `dictionary/schema.md` | Dictionary format and workflow (pending → active). |
| `dictionary/confirmed-entries.md` | Confirmed entries with evidence. |
| `dictionary/candidate-entries.md` | Untested candidates. |
| `tools/asr_loop.py` | ASR closed-loop verifier: synthesize → transcribe → diff → report. First-pass filter only. |
| `tools/homophone_finder.py` | Finds homophone candidates from the rime-cantonese dictionary. |
| `tools/tts_patch.py`, `selftest.py`, `patch_rules.json` | Patch-rule framework with a G2P verification gate. |
| `tests/testset12.json` | 12 test sentences + 1 bonus (numbers + English code-switching). |
| `tests/testing-protocol.md` | A/B testing protocol. |
| `tests/loopA_orig_report.json` | First ASR-loop run: 13 sentences, 4 flagged, 9 passed. |
| `docs/lessons.md` | Hard-won lessons (read this first). |
| `docs/gpt-guide.md`, `docs/gpt-supplement.md`, `docs/gpt-layer1-verdict-20261206.md` | Advisory notes on the three-layer approach. |
| `docs/cantonese-reference.md` | Cantonese Jyutping reference tables (EDB-sourced). |
| `docs/cantonese-reference-sources.md` | Free Cantonese teaching-material sources. |

## Key lessons (from `docs/lessons.md`)

- **G2P pass ≠ TTS pass.** A candidate that is an exact homophone by
  ToJyutping can still be misread by Qwen3-TTS, because the engine has its
  own internal G2P. G2P only screens candidates; the final arbiters are a
  live TTS test and a human ear.
- **ASR cannot judge tones.** SenseVoice returns characters without tone
  labels, so it cannot distinguish e.g. `hong4` from `hang4`. The ASR loop
  is a first-pass filter for missing/wrong syllables only. It must never
  auto-activate a rule.
- **Verify under production conditions.** Pronunciation can be seed-dependent:
  a word that reads correctly under a random seed can fail under the fixed
  production seed (42). Test with the exact seed, voice, and parameters the
  production system uses.
- **Literary vs colloquial readings （文白異讀）.** 斷電 must be read with the
  literary reading `dyun6`, not the colloquial `tyun5`. Context decides.
- **The human ear is the only final scorer** for tone-level errors.

## Dictionary workflow

1. A misread word is found (by ear, or flagged by the ASR loop).
2. Find homophone candidates with `homophone_finder.py`, verify each with
   ToJyutping, then test each candidate with a live TTS synthesis.
3. Add the working substitution as `pending` — it does nothing yet.
4. A human listens to the substitution in context. Only after it reads
   correctly in **at least 3 different contexts** with no side effects does
   it become `active`.
5. The synthesiser applies only `active` entries, longest match first.

See `dictionary/schema.md` for the exact JSON format.

## What is deliberately NOT in this repo

- No audio files (reference recordings, synthesised samples).
- No voice-clone reference audio (real people's voices).
- No copyrighted teaching materials (LSHK PDFs etc.) — only links to sources.
- No API keys, tokens, or credentials.
- No production bot code.

## Licence

MIT. See `LICENSE`.
