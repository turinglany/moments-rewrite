#!/usr/bin/env python3
"""moments-rewrite 硬指标校验器

校验 SKILL.md「硬指标」一节的三条规定：
  R1  感叹号 ≤ 1 个
  R2  零粗俗语言
  R3  短文（≤100 字）不重复观点

用法：
  python3 scripts/check.py 文案.md
  python3 scripts/check.py --text "文案内容"
  cat 文案.md | python3 scripts/check.py --stdin

输出原始检查报告（不转述、不给判断结论以外的修饰）；
任一 ERROR 命中即退出码 1，可作发布前拦截门禁。
R3 为语义启发式，命中标注「疑似」，需人工确认。
"""
import argparse
import re
import sys

# —— 可扩展：粗俗词表（小写匹配，已剔除易误伤的正常单字）——
VULGAR = [
    "tm", "tmd", "他妈", "他马", "傻逼", "傻b", "sb", "草泥马",
    "操你", "去死", "滚蛋", "婊子", "贱人", "狗日", "日你",
]

SHORT_LIMIT = 100  # 短文阈值（非空白字符数）

EXCLA = re.compile(r"[!！]")


def strip_ws(t):
    return re.sub(r"\s", "", t)


def rule_exclamation(text):
    hits = EXCLA.findall(text)
    return (len(hits) <= 1), len(hits)


def rule_vulgar(text):
    low = text.lower()
    found = [w for w in VULGAR if w.lower() in low]
    return (len(found) == 0), found


def sentences(text):
    # 按中英文句末 / 分号切分，保留每句原文
    parts = re.split(r"(?<=[。！？!?；;])", text)
    return [p.strip() for p in parts if p.strip()]


def content_words(s):
    # 抽取中文二元组（相邻 2 字）作为「观点关键词」指纹；
    # 用二元组而非整句，避免"合资车"被并成一句长词而无法跨句比较。
    STOP = set("的了在是与也我都这那不没就还更最把被等给让叫说是要有着个")
    grams = set()
    for run in re.findall(r"[一-鿿]+", s):
        for i in range(len(run) - 1):
            bg = run[i:i + 2]
            if not all(c in STOP for c in bg):
                grams.add(bg)
    return grams


def rule_repeat_short(text):
    """短文（≤100 字）不重复观点：启发式检测跨句重复关键词。"""
    n_chars = len(strip_ws(text))
    if n_chars > SHORT_LIMIT:
        return None, n_chars  # 非短文，规则不适用
    sends = sentences(text)
    sets = [set(content_words(s)) for s in sends]
    repeats = []
    # 跨句共享 >=1 个观点二元组即判「重复观点」，贴合"同样的观点不要描述超过一次"。
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            common = sets[i] & sets[j]
            if common:
                repeats.append((sends[i], sends[j], sorted(common)))
    return repeats, n_chars


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", help="文案文件路径")
    ap.add_argument("--text", help="直接传入文案文本")
    ap.add_argument("--stdin", action="store_true", help="从标准输入读取")
    args = ap.parse_args()

    if args.text is not None:
        text = args.text
    elif args.stdin or not args.file:
        text = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()

    print("=" * 48)
    print("moments-rewrite 硬指标校验")
    print("=" * 48)

    errors = []

    # R1 感叹号
    ok1, n_ex = rule_exclamation(text)
    print("\n[R1] 感叹号 <= 1 个")
    print(f"     实际：{n_ex} 个  ->  {'PASS' if ok1 else 'ERROR'}")
    if not ok1:
        errors.append("R1 感叹号超过 1 个")
        print(f"     命中字符：{EXCLA.findall(text)}")

    # R2 粗俗语言
    ok2, found = rule_vulgar(text)
    print("\n[R2] 零粗俗语言")
    print(f"     实际：{('发现 ' + '/'.join(found)) if found else '未发现'}  ->  {'PASS' if ok2 else 'ERROR'}")
    if not ok2:
        errors.append("R2 含粗俗词：" + "/".join(found))

    # R3 短文不重复观点
    repeats, n_chars = rule_repeat_short(text)
    print(f"\n[R3] 短文（<={SHORT_LIMIT} 字）不重复观点")
    print(f"     字数（去空白）：{n_chars}")
    if repeats is None:
        print("     非短文，规则不适用 -> SKIP")
    elif repeats:
        print("     疑似重复观点（需人工确认） -> ERROR")
        for a, b, common in repeats:
            print(f"       句A：{a}")
            print(f"       句B：{b}")
            print(f"       共有关键词：{common}")
        errors.append("R3 短文疑似重复观点")
    else:
        print("     未检出跨句重复关键词 -> PASS")

    print("\n" + "=" * 48)
    if errors:
        print(f"结果：FAIL（{len(errors)} 项 ERROR）")
        for e in errors:
            print(f"  - {e}")
        print("=" * 48)
        sys.exit(1)
    else:
        print("结果：PASS（全部硬指标通过）")
        print("=" * 48)
        sys.exit(0)


if __name__ == "__main__":
    main()
