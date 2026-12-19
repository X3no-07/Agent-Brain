#!/usr/bin/env python3
"""校验器回归测试：缺表/缺列/缺字段/空值/重复编号/批准不一致必须拦截。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from check_response import validate  # noqa: E402

FULL = """| 字段 | 内容 |
| --- | --- |
| 项目 | 示例项目 |
| 当前进度 | 进行中 |
| 待办 | 补测试 |
| 目标 | 上线 |
| 技术方案 | Python |
| 重要决定 | 用统一模板 |
| 历史 | 2026-12 建库 |
| 经验 | 先盘点 |
| 踩过的坑 | 空目录不存 |
| 证据 | README |

| 分类 | 名称 | 内容及附件 | 版本 | 来源 | 可用性 |
| --- | --- | --- | --- | --- | --- |
| 工作流 | 复习法 | docs/WORKFLOW.md | main | Agent-Memory | 可用 |
"""
SUGGEST = "| 编号 | 建议内容 | 建议位置 | 理由 | 重复或冲突 |\n| --- | --- | --- | --- | --- |\n| 1 | 甲 | 乙 | 丙 | 无 |\n"
SAVE = "| 编号 | 操作 | 位置 | 正式版本 | 回读结果或失败原因 |\n| --- | --- | --- | --- | --- |\n| 1 | 新增 | preferences/ | main | 回读一致 |\n"
PICKS_EMPTY = "| 编号 | 名称 | 分类 | 简介 | 保存日期 | 原文或附件 |\n| --- | --- | --- | --- | --- | --- |\n"


class TestCheckResponse(unittest.TestCase):
    def test_full_ok(self):
        self.assertEqual(validate(FULL, "full"), [])

    def test_full_missing_second_table(self):
        self.assertTrue(validate(FULL.split("\n\n")[0], "full"))

    def test_full_no_table(self):
        self.assertTrue(validate("只有文字", "full"))

    def test_full_missing_field(self):
        self.assertTrue(validate(FULL.replace("| 踩过的坑 | 空目录不存 |\n", ""), "full"))

    def test_full_empty_value(self):
        self.assertTrue(validate(FULL.replace("补测试", ""), "full"))

    def test_full_honest_unverified_ok(self):
        self.assertEqual(validate(FULL.replace("补测试", "未验证"), "full"), [])

    def test_resource_missing_column(self):
        self.assertTrue(validate(FULL.replace("可用性", "状态"), "full"))

    def test_lookup_ok_and_missing_column(self):
        ok = "| 对象 | 当前进度或命中项 | 日期 | 来源 | 缺口 |\n| --- | --- | --- | --- | --- |\n| 甲 | 乙 | 2026-12-19 | 丙 | 无 |\n"
        self.assertEqual(validate(ok, "lookup"), [])
        self.assertTrue(validate(ok.replace("缺口", "备注"), "lookup"))

    def test_suggest_duplicate_id(self):
        self.assertEqual(validate(SUGGEST, "suggest"), [])
        self.assertTrue(validate(SUGGEST + "| 1 | 甲 | 乙 | 丙 | 无 |\n", "suggest"))

    def test_save_approved_mismatch(self):
        self.assertEqual(validate(SAVE, "save", approved=["1"]), [])
        self.assertTrue(validate(SAVE, "save", approved=["2"]))

    def test_picks_empty_allowed(self):
        self.assertEqual(validate(PICKS_EMPTY, "picks"), [])

    def test_generic_table(self):
        t = "| 项目 | 进度 |\n| --- | --- |\n| 甲 | 乙 |\n"
        self.assertEqual(validate(t, "table", ["项目", "进度"]), [])
        self.assertTrue(validate(t, "table", ["项目", "待办"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
