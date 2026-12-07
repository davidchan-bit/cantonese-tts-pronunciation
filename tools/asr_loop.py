#!/usr/bin/env python3
"""
ASR 閉環第一層（approach 1）— 自動初篩，唔係自動生效。

流程：測試句 → Qwen3-TTS 合成（seed 42，生產條件）→ SenseVoice 轉寫
→ OpenCC 繁轉簡 → 逐字比對 → 報告邊句有字面差異（大錯）。

重要限制（今晚已證實）：
- ASR 分唔到聲調。音、斷電兩題轉寫全啱字，但 David 耳判係錯。
  所以 PASS 只代表「冇大錯」，唔代表讀音啱；聲調錯一定要 David 親耳判。
- 呢個 loop 只捉「讀錯音節」（例如銀行→連孔、業→義務）。
- 檢出嘅候選規則一律入 pending，David 確認先轉 active，絕不自動生效。

用法：
  ./asr-loop-venv/bin/python asr_loop.py <testset.json> <out-prefix>
  testset.json: [{"id": "q01", "text": "銀行話下晝三點先開門。", "target": "銀行"}, ...]
輸出：<out-prefix>_report.json + <out-prefix>_summary.txt
"""
import difflib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

from opencc import OpenCC

TTS_URL = "http://127.0.0.1:8898/v1/audio/speech"
SSH_CONF = str(Path.home() / "workspace/stage-d/D0-environment/ssh-config-stage-d")
REMOTE_DIR = "/tmp/dict-batch1"
LOCAL_DIR = Path.home() / "workspace/voice-dict-test/batch1"
CC = OpenCC("t2s")


def synth(text: str, name: str, seed: int = 42) -> str:
    payload = {"model": "qwen3-tts", "input": text, "voice": "zhou-pakho",
               "language": "zh", "response_format": "mp3", "seed": seed}
    req = urllib.request.Request(
        TTS_URL, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        audio = r.read()
    out = LOCAL_DIR / f"{name}.mp3"
    out.write_bytes(audio)
    return str(out)


def transcribe_remote(mp3_name: str) -> str:
    """Transcribe one mp3 already on Oracle; return transcription text (or '')."""
    cmd = (f"python3 /tmp/transcribe_test.py {REMOTE_DIR}/{mp3_name} "
           f"2>/dev/null | grep TRANSCRIPTION | sed 's/TRANSCRIPTION: //'")
    r = subprocess.run(["ssh", "-F", SSH_CONF, "stage-d-2222", cmd],
                       capture_output=True, text=True, timeout=180)
    return r.stdout.strip()


def norm(s: str) -> str:
    """Strip punctuation/space for comparison; keep CJK chars."""
    drop = set("，。、；：？！,.!?;:'\"「」『』（）() \t\n　")
    return "".join(ch for ch in s if ch not in drop)


def diff_spans(expected: str, got: str):
    """Return list of (expected_span, got_span) for differing regions."""
    sm = difflib.SequenceMatcher(None, expected, got, autojunk=False)
    spans = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            spans.append((expected[i1:i2], got[j1:j2]))
    return spans


def main():
    if len(sys.argv) < 3:
        print("usage: asr_loop.py <testset.json> <out-prefix>", file=sys.stderr)
        sys.exit(1)
    testset = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    prefix = sys.argv[2]

    # 1. Synthesize all
    local_files = []
    for item in testset:
        name = f"{prefix}_{item['id']}"
        p = synth(item["text"], name)
        local_files.append(p)
        print(f"synth {item['id']}: OK {Path(p).stat().st_size} bytes")

    # 2. scp to Oracle
    subprocess.run(["scp", "-F", SSH_CONF, *local_files, f"stage-d-2222:{REMOTE_DIR}/"],
                   check=True, capture_output=True, timeout=120)
    print(f"scp: {len(local_files)} files -> Oracle")

    # 3. Transcribe + compare
    results = []
    for item in testset:
        name = f"{prefix}_{item['id']}.mp3"
        got_raw = transcribe_remote(name)
        expected_s = CC.convert(item["text"])
        e, g = norm(expected_s), norm(got_raw)
        spans = diff_spans(e, g)
        status = "PASS" if not spans else "FLAG"
        results.append({
            "id": item["id"], "target": item.get("target", ""),
            "text": item["text"], "transcription": got_raw,
            "status": status, "diff_spans": spans,
        })
        print(f"{item['id']} [{item.get('target','')}] {status} "
              f"diff={spans if spans else '-'}")

    # 4. Report
    report = {
        "prefix": prefix,
        "note": ("PASS = 無字面差異（未檢出大錯），唔代表聲調啱；"
                 "FLAG = 轉寫同預期唔同，候選錯字，須 David 親耳確認先入規則。"),
        "results": results,
    }
    rep_path = Path(f"{prefix}_report.json")
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    n_flag = sum(1 for r in results if r["status"] == "FLAG")
    summ = [f"ASR 閉環報告 {prefix}: {len(results)} 句，FLAG {n_flag}，PASS {len(results)-n_flag}"]
    for r in results:
        summ.append(f"  {r['id']} [{r['target']}] {r['status']} "
                    f"{'diff=' + str(r['diff_spans']) if r['diff_spans'] else ''}")
    summ.append("限制：ASR 分唔到聲調；PASS 唔等於讀音啱，聲調錯須 David 親耳判。")
    Path(f"{prefix}_summary.txt").write_text("\n".join(summ) + "\n", encoding="utf-8")
    print("\n".join(summ))
    print(f"report: {rep_path}")


if __name__ == "__main__":
    main()
