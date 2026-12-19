#!/usr/bin/env python3
"""Agent-Brain 输出校验器：缺表、缺列、空值一律拦截。

模式与必返表（见 templates/INDEX.md）:
  lookup   普通检索表：对象/当前进度或命中项/日期/来源/缺口
  full     完整检索：项目全表（字段/内容，10 字段齐全）+ 资源表（6 列）
  resource 资源表：分类/名称/内容及附件/版本/来源/可用性
  suggest  建议新增表：编号/建议内容/建议位置/理由/重复或冲突（编号不重复）
  compare  核对表：条目/记忆或旧版/证据或新版/差异/来源
  save     保存结果表：编号/操作/位置/正式版本/回读结果或失败原因
           --approved 1 2 时编号集合必须与批准编号一致
  picks    精选收藏表：编号/名称/分类/简介/保存日期/原文或附件（可为 0 条）
  table    通用表：--columns 指定必备列

用法: python3 scripts/check_response.py full < response.md
退出码 0=通过并原样输出，1=拦截（原因到 stderr）。空值须如实标注
未验证/无权限/未找到/暂无/不适用，不得留空。
"""
import argparse
import re
import sys

PROJECT_FIELDS = ["项目", "当前进度", "待办", "目标", "技术方案",
                  "重要决定", "历史", "经验", "踩过的坑", "证据"]
RESOURCE_COLUMNS = ["分类", "名称", "内容及附件", "版本", "来源", "可用性"]
MODE_COLUMNS = {
    "lookup": ["对象", "当前进度或命中项", "日期", "来源", "缺口"],
    "resource": RESOURCE_COLUMNS,
    "suggest": ["编号", "建议内容", "建议位置", "理由", "重复或冲突"],
    "compare": ["条目", "记忆或旧版", "证据或新版", "差异", "来源"],
    "save": ["编号", "操作", "位置", "正式版本", "回读结果或失败原因"],
    "picks": ["编号", "名称", "分类", "简介", "保存日期", "原文或附件"],
}


def parse_tables(text):
    tables, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            header = [c.strip() for c in line.strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            tables.append((header, rows))
            i = j
        else:
            i += 1
    return tables


def check_columns(header, rows, required, name, allow_empty=False):
    errors = []
    missing = [c for c in required if c not in header]
    if missing:
        return [f"{name}缺列: {', '.join(missing)}"]
    if not rows and not allow_empty:
        return [f"{name}无数据行"]
    idx = {c: header.index(c) for c in required}
    for n, row in enumerate(rows, 1):
        if len(row) != len(header):
            errors.append(f"{name}第{n}行列数不符: {len(row)} != {len(header)}")
            continue
        for col in required:
            if not row[idx[col]]:
                errors.append(f"{name}第{n}行「{col}」为空值（须如实标注未验证/无权限/未找到）")
    return errors


def check_project_table(header, rows):
    if header[:2] != ["字段", "内容"]:
        return [f"项目全表表头须为「字段|内容」，实际: {'|'.join(header)}"]
    seen = {}
    errors = []
    for row in rows:
        if len(row) != 2:
            errors.append(f"项目全表行列数不符: {row}")
            continue
        seen[row[0]] = row[1]
        if not row[1]:
            errors.append(f"项目全表「{row[0]}」为空值（须如实标注未验证/无权限/未找到）")
    missing = [f for f in PROJECT_FIELDS if f not in seen]
    if missing:
        errors.append(f"项目全表缺字段: {', '.join(missing)}")
    return errors


def validate(text, mode, columns=None, approved=None):
    tables = parse_tables(text)
    if mode == "full":
        if len(tables) < 2:
            return [f"完整检索必须返回两张表（项目全表+资源表），实际 {len(tables)} 张"]
        return (check_project_table(*tables[0])
                + check_columns(tables[1][0], tables[1][1], RESOURCE_COLUMNS, "资源表"))
    if not tables:
        return ["缺表：未找到任何 Markdown 表格"]
    header, rows = tables[0]
    if mode == "table":
        return check_columns(header, rows, columns or [], "检索表")
    errors = check_columns(header, rows, MODE_COLUMNS[mode], f"{mode}表",
                           allow_empty=(mode == "picks"))
    if mode in ("suggest", "save") and not errors:
        ids = [r[header.index("编号")] for r in rows]
        if len(ids) != len(set(ids)):
            errors.append(f"{mode}表编号重复: {ids}")
        if mode == "save" and approved is not None and set(ids) != set(approved):
            errors.append(f"保存编号 {sorted(ids)} 与批准编号 {sorted(approved)} 不一致")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=list(MODE_COLUMNS) + ["full", "table"])
    ap.add_argument("--columns", default="")
    ap.add_argument("--approved", nargs="*", default=None)
    ap.add_argument("file", nargs="?", default="-")
    a = ap.parse_args()
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    cols = [c.strip() for c in a.columns.split(",") if c.strip()]
    errors = validate(text, a.mode, cols, a.approved)
    if errors:
        for e in errors:
            print(f"拦截: {e}", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
