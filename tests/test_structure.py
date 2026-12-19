#!/usr/bin/env python3
"""结构一致性测试：指令表、两张表列定义、模板与旧架构引用清理。"""
import os
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


INSTRUCTIONS = ["检索某项目", "完整检索某项目", "核对某项目", "更新某项目",
                "检索我的个人记忆", "我有哪些 Skill", "这个值得记住吗",
                "帮我记住这个", "帮我收藏这个", "我收藏过什么",
                "我有哪些项目", "新建项目", "新建课程"]


class TestStructure(unittest.TestCase):
    def test_workflow_has_all_instructions(self):
        wf = read("WORKFLOW.md")
        for ins in INSTRUCTIONS:
            self.assertIn(ins, wf)

    def test_readme_has_all_instructions(self):
        rd = read("README.md")
        for ins in INSTRUCTIONS:
            self.assertIn(ins, rd)

    def test_full_table_fields(self):
        idx = read("templates", "INDEX.md")
        for field in ["项目", "当前进度", "待办", "目标", "技术方案",
                      "重要决定", "历史", "经验", "踩过的坑", "证据",
                      "分类", "名称", "内容及附件", "版本", "来源", "可用性"]:
            self.assertIn(field, idx)

    def test_no_legacy_repo_refs(self):
        for name in ["README.md", "WORKFLOW.md", "AGENTS.md", "DEVELOPERS.md"]:
            text = read(name)
            for legacy in ["My-Picks", "study-resources", "personal-skills", "Agent-Toolkit"]:
                self.assertNotIn(legacy, text, f"{name} 仍引用旧库 {legacy}")

    def test_templates_exist(self):
        for rel in [("templates", "INDEX.md"), ("templates", "SETUP.md"),
                    ("templates", "brain-structure.yml"),
                    ("scripts", "check_response.py")]:
            self.assertTrue(os.path.exists(os.path.join(ROOT, *rel)), rel)

    def test_memory_dirs_documented(self):
        wf = read("WORKFLOW.md")
        for d in ["preferences/", "workflows/", "skills/", "tools/",
                  "experiences/", "picks/", "archive/"]:
            self.assertIn(d, wf)


if __name__ == "__main__":
    unittest.main(verbosity=2)
