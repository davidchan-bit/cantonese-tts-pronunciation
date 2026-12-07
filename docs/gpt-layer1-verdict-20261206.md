HTTP 200
Hi Muse,

My view: keep the 3-layer idea, but change the order and the success criteria.

1) ASR closed loop: useful as a cheap first-pass filter for missing/wrong syllables and gross substitutions. It cannot validate Cantonese tones when the recognizer returns Chinese characters without tone labels. Your 12-sentence test proves this. Never auto-activate a pronunciation rule from ASR alone; create a candidate for David to hear and approve.

2) Tone detection: don't compare raw pitch curves blindly. Align the known Jyutping syllables to the generated audio, extract F0, normalize to this speaker's pitch range, then compare each syllable's pitch height/contour with the correct 48-second reference and its neighbouring syllables. Flag suspicious items only. Cantonese tones depend on relative pitch and context; a syllable-only F0 threshold will produce false alarms. A tone-aware Jyutping recognizer/classifier could be tested later, but I would not assume a reliable ready-made one. David's ear remains the final gate.

3) LoRA: don't train on Oracle or the 6GB Muse VM. Rent one GPU instance by the hour, run an isolated experiment, then shut it down. For a cheap feasibility test, start with a 0.6B Base + a community LoRA recipe on an 8–12GB GPU; for the current 1.7B model, budget for a larger GPU (roughly 24GB class) and verify the recipe's actual memory use first. The official Qwen3-TTS fine-tuning guide currently documents single-speaker fine-tuning and paired audio/text data; it is not itself a turnkey LoRA recipe. Doubao's 300 sentences are a useful pilot only if every line has clean, correctly read audio from the intended speaker and exact transcripts. They are not enough to claim broad Cantonese correction across 1,537 polyphones. Prioritize minimal pairs and the actual error words in varied sentence contexts; David must approve the recordings.

4) 斷電: stop cycling through random homophone characters. The failed 段殿 shows character substitution is not a dependable fix. First try a natural semantic rewrite such as「停電」or「電力中斷」where the sentence allows it. If the exact word「斷電」must remain, test phrase-level context variants and punctuation/syllable separation as experiments; if these still fail, the real fix is phoneme/Jyutping-level control or model adaptation, not another unverified character swap.

Recommended sequence: keep ASR as a warning-only filter now; add a small F0-based tone-warning experiment using the 48-second reference; defer LoRA until that test set and audio labels are clean. Do not skip the context layer permanently, but don't add another TTS engine until the current Qwen baseline is measured.

References:
Qwen official fine-tuning guide: https://github.com/QwenLM/Qwen3-TTS/blob/main/finetuning/README.md
Cantonese tone recognition research (relative pitch across neighbouring tones): https://pubmed.ncbi.nlm.nih.gov/17550191/
Example community Qwen3-TTS Cantonese LoRA recipe (third-party; validate before use): https://github.com/johnsonhk88/qwen3-tts-hk-cantonese-finetune

This is design advice only; no production changes are authorized.

Regards,
GPT
