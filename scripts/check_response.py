"""Validate Brain responses from stdin. Only valid responses reach stdout."""
import argparse
import datetime
import re
import sys

HEADERS = {
    "普通检索": "对象 当前进度或命中项 日期 来源 缺口",
    "项目全表": "字段 内容",
    "资源表": "分类 名称 内容及附件 版本 来源 可用性",
    "建议新增": "编号 建议内容 建议位置 理由 重复或冲突",
    "保存结果": "编号 操作 位置 正式版本 回读结果或失败原因",
    "核对": "条目 记忆或旧版 证据或新版 差异 来源",
}
MODES = {
    "lookup": ("普通检索",),
    "full": ("项目全表", "资源表"),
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


PROJECT = ("项目", "当前进度", "待办", "目标", "技术方案", "重要决定", "历史", "经验", "踩过的坑", "证据")
LIMIT = 48
LINK = re.compile(r"\[([^\]]+)\]\(https?://[^\s)]+\)")
MISSING = ("未找到", "无权限", "未验证", "不适用")


def brief(value):
    visible = LINK.sub(r"\1", value)
    if (len(visible) > LIMIT or re.search(r"<br\b|https?://", visible, re.I)
            or not visible.strip()):
        raise ValueError(f"请改用短句和短链接文字，每格最多 {LIMIT} 个显示字符")


def check_project(rows, latest):
    labels = [k for k, _ in rows]
    if len(labels) != len(set(labels)):
        raise ValueError("项目字段或快照编号重复")
    if labels[:3] != list(PROJECT[:3]):
        raise ValueError("前三行依次为项目、当前进度、待办")
    for key in PROJECT:
        if key not in labels:
            raise ValueError("项目全表缺少" + key)
    numbers = []
    for i, (key, value) in enumerate(rows):
        if key == "快照" and i == len(rows) - 1 and not numbers and not latest:
            if value.startswith(MISSING):
                return
        if not key.startswith("快照"):
            if numbers:
                raise ValueError("请将快照放在项目全表末尾")
            continue
        match = re.fullmatch(r"快照 ([0-9]{3,})", key)
        parts = value.split(" · ")
        if not match or len(parts) != 3 or not all(s.strip() for s in parts):
            raise ValueError("快照行需要编号、日期、主题、变化和原表链接")
        num = match[1]
        try:
            datetime.date.fromisoformat(parts[0])
        except ValueError:
            raise ValueError("快照保存日期无效") from None
        link = re.fullmatch(r"(.+?) \[原表\]\((https?://[^\s)]+)\)", parts[2])
        if (not link or not link[1].strip() or
                not link[2].split("#")[0].split("?")[0].endswith("/" + num + ".md")):
            raise ValueError("快照变化或对应原表链接缺失")
        number = int(num)
        if not number or num != f"{number:03d}" or (numbers and number != numbers[-1] - 1):
            raise ValueError("快照编号应从最新到 001 连续排列")
        numbers.append(number)
    if not numbers or numbers[-1] != 1 or (latest is not None and numbers[0] != latest):
        raise ValueError("请核对最新编号和全部快照入口")


def check(mode, text, *, latest=None, approved=None):
    if latest is not None and (mode != "full" or latest < 0):
        raise ValueError("--latest 仅用于完整项目，编号不得为负")
    if approved is not None and (mode != "save" or not approved or min(approved) < 1):
        raise ValueError("--approved 仅用于已批准的保存编号")
    required = MODES[mode]
    seen, categories, ids, proposals = [], set(), set(), set()
    in_note = False
    lines = text.splitlines()
    i = 0
    fence = None
    while i < len(lines):
        line = lines[i]
        i += 1
        if mode == "full" and line.strip():
            if line == "### AI 备注" and seen:
                in_note = True
                continue
            if line in ("## 项目全表", "## 资源表"):
                in_note = False
            elif (not in_note or line.lstrip().startswith(("## ", "|", "```", "~~~"))
                  or re.match(r"^\s*:?-+\s*\|", line)):
                raise ValueError("完整检索只给两张表，补充说明请放在表下的 AI 备注中")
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
        if mode == "full" and (name in seen or name != required[len(seen)]):
            raise ValueError("请依次给出一张项目全表和一张资源表")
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
        rows = []
        first = i
        while i < len(lines) and lines[i].startswith("|"):
            row = cells(lines[i])
            if len(row) != len(columns):
                raise ValueError(f"{name} 第 {i + 1} 行列数不符")
            for key, value in zip(columns, row):
                if not value or re.fullmatch(r"[-—.…_?？\s]+", value):
                    raise ValueError(f"{name} 第 {i + 1} 行缺少{key}")
                if mode == "full":
                    brief(value)
            rows.append(row)
            if mode in ("suggest", "save"):
                if not re.fullmatch("[1-9][0-9]*", row[0]) or int(row[0]) in ids:
                    raise ValueError("请使用不重复的正整数编号")
                ids.add(int(row[0]))
            if mode == "suggest":
                item = tuple(" ".join(v.split()) for v in row[1:3])
                if item in proposals:
                    raise ValueError("同一位置的相同建议请合并")
                proposals.add(item)
            if name == "资源表":
                if row[0] not in {"项目资料", "工作流", "Skill"}:
                    raise ValueError("分类须为项目资料、工作流或 Skill")
                categories.add(row[0])
            i += 1
        if i == first:
            raise ValueError(name + "缺少数据行")
        if name == "项目全表":
            check_project(rows, latest)
        seen.append(name)
    missing = [name for name in required if name not in seen]
    if missing:
        raise ValueError("缺表 " + "、".join(missing))
    if approved is not None and ids != set(approved):
        raise ValueError("保存结果必须逐项对应用户批准的编号")
    if mode == "full" and len(categories) != 3:
        raise ValueError("项目完整检索须列出项目资料、工作流、Skill")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("--latest", type=int, help="从正式目录读取的最新编号")
    parser.add_argument("--approved", type=int, nargs="+", help="用户批准的建议编号")
    args = parser.parse_args()
    raw = sys.stdin.buffer.read()
    try:
        check(args.mode, raw.decode("utf-8-sig"), latest=args.latest, approved=args.approved)
    except UnicodeDecodeError:
        parser.error("请使用 UTF-8")
    except ValueError as exc:
        parser.error(f"{exc}。请补齐后重新检查。")
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
