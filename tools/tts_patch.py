#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""粵語 TTS 讀音糾錯補丁
- apply：改寫文本 + 出 Qwen hot_fix；未修項會列出
- check：逐條規則用 canto-hk-g2p 驗證替代寫法讀音
- add：加規則（驗證唔過即拒絕）
"""
import json, os, sys
from canto_hk_g2p import Pipeline

BASE = os.path.dirname(os.path.abspath(__file__))
RULES_PATH = os.path.join(BASE, "patch_rules.json")
pipe = Pipeline()

def load():
    return json.load(open(RULES_PATH, encoding="utf-8"))

def save(d):
    json.dump(d, open(RULES_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def applied_form(rule):
    return "".join(rule["replace"].get(c, c) for c in rule["word"])

def verify_rule(rule):
    """替代寫法嘅獨立 G2P 讀音，要同目標粵拼一致"""
    return pipe.convert(applied_form(rule)).replace(" ", ""), rule["jyutping"].replace(" ", "")

def check(verbose=True):
    d, ok = load(), True
    for r in d["rules"]:
        got, want = verify_rule(r)
        good = got == want
        ok &= good
        if verbose:
            print(f"  {'PASS' if good else 'FAIL'}  {r['word']:4s} → {applied_form(r):4s}  "
                  f"G2P={got:18s} 目標={want}  [{r['status']}]")
    return ok

def apply(text, include_opt_in=False):
    d = load()
    rules = [r for r in d["rules"] if r["status"] == "active" or include_opt_in]
    rules.sort(key=lambda r: -len(r["word"]))
    changes, used = [], []
    out = text
    for r in rules:
        if r["word"] in out:
            new = applied_form(r)
            changes.append({"原詞": r["word"], "改為": new, "粵拼": r["jyutping"], "次數": out.count(r["word"])})
            out = out.replace(r["word"], new)
            used.append(r["word"])
    unresolved = [m for m in d["mark_only"] if m["word"] in text and m["word"] not in used]
    hotfix = {"replace": [{r["word"]: applied_form(r)} for r in rules if r["word"] in used]}
    return out, hotfix, changes, unresolved

def add(word, repl):
    d = load()
    rep = {k: v for k, v in (x.split("=") for x in repl.split(","))}
    rule = {"word": word, "replace": rep}
    applied = "".join(rule["replace"].get(c, c) for c in word)
    target = pipe.convert(word).replace(" ", "")
    got = pipe.convert(applied).replace(" ", "")
    if got != target:
        print(f"[拒絕] 替代寫法「{applied}」讀 {got}，同原詞 {target} 唔一致；請換字再試")
        return False
    rule.update({"jyutping": target, "status": "active", "reason": "手動新增（已通過 G2P 驗證）"})
    d["rules"].append(rule)
    d["mark_only"] = [m for m in d["mark_only"] if m["word"] != word]
    save(d)
    print(f"[新增] {word} → {applied}（{target}）")
    return True

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "apply"
    if cmd == "check":
        print("=== 規則驗證 ===")
        sys.exit(0 if check() else 1)
    elif cmd == "list":
        d = load()
        for r in d["rules"]:
            print(f"{r['word']:4s} → {applied_form(r):4s}  {r['jyutping']:16s} [{r['status']}]")
        for m in d["mark_only"]:
            print(f"{m['word']:4s} 只標記  {m['jyutping']:16s} {m['reason']}")
    elif cmd == "add":
        sys.exit(0 if add(sys.argv[2], sys.argv[3]) else 1)
    else:
        text = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else sys.stdin.read()
        include = "--opt-in" in sys.argv
        out, hotfix, changes, unresolved = apply(text, include)
        print("=== 原文 ===\n" + text.strip())
        print("\n=== 補丁後 ===\n" + out.strip())
        print("\n=== hot_fix（可直接塞 Qwen 請求）===")
        print(json.dumps(hotfix, ensure_ascii=False, indent=2))
        if changes:
            print("\n=== 改動 ===\n" + "\n".join(
                f"  {c['原詞']} → {c['改為']}（{c['粵拼']}，{c['次數']} 處）" for c in changes))
        if unresolved:
            print("\n=== 未修（無同音字，要換詞或人工錄）===")
            for m in unresolved:
                print(f"  {m['word']}（{m['jyutping']}）：{m['reason']}")
#（注：内容由AI生成）
