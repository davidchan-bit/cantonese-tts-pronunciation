#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""補丁自測：規則驗證 + 改寫正確 + 唔會亂改"""
import sys
from tts_patch import check, apply

fails = []

def t(name, cond, extra=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {name}{('  ' + extra) if extra else ''}")
    if not cond:
        fails.append(name)

print("=== 1. 規則 G2P 驗證 ===")
for r in __import__("tts_patch").load()["rules"]:
    t(f"{r['word']} 規則", check(verbose=False))
    break
t("全部規則通過", check(verbose=False))

print("\n=== 2. 改寫行為 ===")
out, hotfix, ch, un = apply("銀行卡綁定唔成功，差唔多要再試一次。")
t("銀行 → 銀航", "銀航卡" in out, out)
t("差唔多 → 叉唔多", "叉唔多" in out)
t("hot_fix 有兩條", len(hotfix["replace"]) == 2)

out2, *_ = apply("埋單總共廿蚊。")
t("埋單不被誤改", out2.strip() == "埋單總共廿蚊。", out2)

out3, _, _, un3 = apply("我返屋企先。")
t("屋企列為未修", any(m["word"] == "屋企" for m in un3))

print("\n=== 3. 邊界 ===")
out4, *_ = apply("")
t("空字串安全", out4 == "")

print(f"\n結果：{'PASS' if not fails else 'FAIL ' + str(fails)}")
sys.exit(0 if not fails else 1)
#（注：内容由AI生成）
