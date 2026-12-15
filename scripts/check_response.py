"""Validate Brain responses from stdin. Only valid responses reach stdout."""
import argparse
import re
import sys

HEADERS = {
    "普通检索": "对象 当前进度或命中项 日期 来源 缺口",
    "项目全表": "项目 目标 进度 决定 历史 经验 待办 证据",
    "资源表": "分类 名称 内容及附件 版本 来源 可用性",
    "正式快照目录": "编号 日期 主题 变化 原表入口",
    "建议新增": "编号 建议内容 建议位置 理由 重复或冲突",
    "保存结果": "编号 操作 位置 正式版本 回读结果或失败原因",
    "核对": "条目 记忆或旧版 证据或新版 差异 来源",
}
MODES = {
    "lookup": ("普通检索",),
    "full": ("项目全表", "资源表", "正式快照目录"),
    "resource": ("资源表",),
    "suggest": ("建议新增",),
    "save": ("保存结果",),
    "compare": ("核对",),
}


def cells(line):
    line = line.rstrip()
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError("每行须以竖线开始和结束")
    return [item.strip() for item in re.split(r"(?<!\\)\|", line[1:-1])]


def check(mode, text):
    required = MODES[mode]
    seen, categories = set(), set()
    lines = text.splitlines()
    i = 0
    fence = None
    while i < len(lines):
        line = lines[i]
        i += 1
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
            continue
        marker = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if marker:
            fence = marker[1]
            continue
        if not line.startswith("## ") or line[3:].strip() not in HEADERS:
            continue
        name = line[3:].strip()
        if name not in required:
            raise ValueError("操作与表名不符，请检查" + name)
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i + 2 >= len(lines):
            raise ValueError(name + "缺表头或数据")
        columns = HEADERS[name].split()
        if cells(lines[i]) != columns:
            raise ValueError(name + "需要列 " + "、".join(columns))
        rule = cells(lines[i + 1])
        if len(rule) != len(columns) or not all(re.fullmatch(r":?-{3,}:?", v) for v in rule):
            raise ValueError(name + "分隔行错误")
        i += 2
        first = i
        while i < len(lines) and lines[i].startswith("|"):
            row = cells(lines[i])
            if len(row) != len(columns):
                raise ValueError(f"{name} 第 {i + 1} 行列数不符")
            for key, value in zip(columns, row):
                if not value or re.fullmatch(r"[-—.…_?？\s]+", value):
                    raise ValueError(f"{name} 第 {i + 1} 行缺少{key}")
            if name == "资源表":
                if row[0] not in {"项目资料", "工作流", "Skill"}:
                    raise ValueError("分类须为项目资料、工作流或 Skill")
                categories.add(row[0])
            i += 1
        if i == first:
            raise ValueError(name + "缺少数据行")
        seen.add(name)
    missing = [name for name in required if name not in seen]
    if missing:
        raise ValueError("缺表 " + "、".join(missing))
    if mode == "full" and len(categories) != 3:
        raise ValueError("项目完整检索须列出项目资料、工作流、Skill")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    args = parser.parse_args()
    raw = sys.stdin.buffer.read()
    try:
        check(args.mode, raw.decode("utf-8-sig"))
    except UnicodeDecodeError:
        parser.error("请使用 UTF-8")
    except ValueError as exc:
        parser.error(f"{exc}。请补齐后重新检查。")
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
