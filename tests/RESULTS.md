# 测试记录

日期为 2026-12-08。以下记录用于说明这版文件实际检查过的范围。

## 接入检查

通过已有 GitHub 连接读取了下列入口，均返回文件内容。

- Agent-DesignKit 的 `SKILL.md` 与 `routing/ROUTING.md`
- Agent-Memory、Agent-Research、Agent-Code、Agent-Review 的 `PLAYBOOK.md`

以上是第一版时的入口检查，只验证当时连接的读取权限和文件存在。其他助手可能没有私有库权限。

后续接入共享记忆时，已通过当前 GitHub 连接实际读取 Agent-Memory 私有仓库中的全局和项目记录，并在独立目录运行其本地测试。多副本并发测试使用本地 Git 远端，其他 AI 的独立账号尚未验证。具体操作与权限要求见 Agent-Memory 的 STORAGE.md。

## 路由自查

依据本仓库 PLAYBOOK.md 和 ROUTES.md，由编写本版文件的 AI 对 CHECK.md 的案例作路由演练。

| 案例 | 实际选择 | 结果 |
| --- | --- | --- |
| 1 翻译 | 直接回答 | 符合预期 |
| 2 查论文 | Research | 符合预期 |
| 3 网页搜索框 | DesignKit、Code、Review | 符合预期 |
| 4 旧项目修复 | Memory、Code、Review | 符合预期 |
| 5 只审查 | Review，按需参考其他手册 | 符合预期 |
| 6 论文与实验代码 | Research、Code、Review | 符合预期 |
| 7 海报设计 | DesignKit | 符合预期 |
| 8 只生成代码 | Code | 符合预期 |

上述是同一 AI 依据规则的模拟自查，没有对八个案例执行项目改动，也没有进行独立模型盲测。DesignKit 和 Memory 不可访问的情景按 CHECK.md 进行规则演练，未改变真实账号权限。

## 自动检查

在仓库根目录执行 `python3 -m unittest discover -s tests -v`，5 项通过。检查覆盖项目内 Markdown 链接、五个入口和替代办法、八个案例及私有库说明。它不执行 AI 路由。

## 2026-12-09 开工流程演练

六个能力库的 `main` 已从 GitHub 读取到独立本地副本。修改后用 Python 3.12 重跑静态检查，5 项通过。把手册和虚构登录任务交给 Claude Code 实际演练，第一条回复集中确认了目标、范围和验收，未执行项目改动。新加的 OCR 发现和 Agent-Learn 路由规则仍按各自环境的可用工具判断。

按原聊天补齐八种学习模式后，用 DeepTutor 实际读入更新的 Agent-Learn。考前冲刺样例按已知考试范围先出诊断题，等待学生写下答案和理由。Brain 的 5 项检查再次通过。
