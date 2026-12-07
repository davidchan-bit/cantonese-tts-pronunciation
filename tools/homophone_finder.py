#!/usr/bin/env python3
"""Find homophone candidates for a given Jyutping reading.
Uses rime chars dict (char -> readings) + ToJyutping for word-level readings.
Usage: homophone_finder.py <jyutping>  (e.g. gau2)
       homophone_finder.py --word <word>  (e.g. 糾纏 -> shows each char's reading + homophones)
"""
import sys, collections

def load_chars(path):
    """char -> set of Jyutping readings."""
    d = collections.defaultdict(set)
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#") or line.startswith("---") or line.startswith("name:") or line.startswith("version:") or line.startswith("sort:") or line.startswith("use_preset") or line.startswith("..."):
                continue
            parts = line.split("\t")
            if len(parts) >= 2 and len(parts[0].strip()) == 1:
                d[parts[0].strip()].add(parts[1].strip())
    return d

CHARS = load_chars("jyut6ping3.chars.dict.yaml")
# reverse index: jyutping -> chars
JP2CHARS = collections.defaultdict(set)
for c, readings in CHARS.items():
    for r in readings:
        JP2CHARS[r].add(c)

def homophones(jp):
    """All single chars with exactly this Jyutping reading."""
    return sorted(JP2CHARS.get(jp, set()))

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--word":
        sys.path.insert(0, "g2p-venv/lib/python3.12/site-packages")
        import ToJyutping as tj
        word = sys.argv[2]
        print(f"{word}:")
        for ch, jp in tj.get_jyutping_list(word):
            cands = homophones(jp)
            # prefer common chars: show first 15
            print(f"  {ch} ({jp}): homophones: {' '.join(cands[:15])}{' ...' if len(cands) > 15 else ''} ({len(cands)} total)")
    elif len(sys.argv) == 2:
        jp = sys.argv[1]
        cands = homophones(jp)
        print(f"{jp}: {' '.join(cands)} ({len(cands)} total)")
    else:
        print("Usage: homophone_finder.py <jyutping> | --word <word>")
