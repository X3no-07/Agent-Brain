# iAgent-Bot 接入 Agent-Brain 方案（待用户批准，不改 Brain main）

日期：2026-12-09。状态：方案草稿，等批准。Brain main 已合并 PR #1（merge 8973a5da），
本次只做方案，不动 Brain 仓库、不推、不合。

## 1. 查到的 Brain 架构（2026-12-09 读 main）
- Brain 不是可执行程序，是给 AI 编程助手的操作手册 + Runtime v0.2。
  入口：PLAYBOOK.md（执行流程）+ ROUTES.md（按任务选手册）。
- Runtime v0.2：`runtime/runtime.py`（doctor / plan / run-check）、
  `runtime/contracts.py`（任务 JSON、原子保存、版本冲突、批准绑定）、
  `runtime/registry.json`（模块与能力清单）。
- registry.json 现状：
  - 模块：brain / memory / design / code / research / review / learn
  - 能力 active 的只有 local_files、github_read；其余 local_python、git、
    github_write、web、browser、image、independent_review 均为 reserved（只是名字预留，未接入核验，不得当成可用）。
- 任务协议（CONTRACTS.md 读到）：
  - 状态 planned -> running -> review -> passed；失败/阻塞按允许转换记录
  - 原子保存（临时文件 + fsync + os.replace）、版本冲突检查、疑似重复人工决定
  - 批准绑定 validate_approval：须含 approver、approved_head_sha、task_id、artifact 摘要、versions 五项，
    必须传入实际当前 head SHA，缺失直接拒绝；approver 只是自填名字，不是身份认证
  - 事件日志默认在 ~/.agent-runtime/events，每个事件独立 JSON，有唯一 event_id，不存提示原文、文件内容、环境变量、Token
- 六库合并状态：2026-12-09 晚用户已批准按最终清单合并六个 PR，目标冻结 v1.0-beta，
  该合并工作在 brain 分聊进行，本方案不干扰、不重复。

## 2. 接入方式（复用，不重复建设）
不新造一套任务系统，复用 Brain 的任务字段格式 + iAgent 已有的通知模块：

| 已有东西 | 怎么复用 |
|---|---|
| Brain 任务 JSON 格式 | iAgent 任务存储 `~/workspace/iagent-tasks/task_store.py` 按同一字段格式实现（自己写的代码，不是复制 Brain 代码）：task_id、state、versions、artifact、checks、history、next_action、原子保存、版本冲突、疑似重复 |
| Brain registry.json | 提案：在 registry.json 里新增一个模块 `iagent`（entry: 指向本方案文档）和一个能力 `slack_notify`，初始状态 reserved，实测通过后再由用户批准改为 active。改动只在功能分支做，不改 main |
| Brain PLAYBOOK 第 3 步“选工作流和工具” | 提案：在 TOOL-SELECTION.md / ROUTES.md 里加一行：需要发 Slack 通知的任务，选 iAgent 通知模块（slack_notifier.py），频道按 command/research/experiments/results/github/approval/alerts/nas 分 |
| iAgent Slack 通知模块 | 已有 `~/workspace/iagent-slack/slack_notifier.py`，限流/去重/退避/10 分钟节流/防循环已实现，直接复用，不重写 |
| Brain 事件日志 | iAgent 任务事件也写独立 JSON（在 iagent-tasks/tasks/），不写进 Brain 的 ~/.agent-runtime/events，避免混淆 |

## 3. 需要批准的改动（先报批，不擅自做）
1. 在 Agent-Brain 仓库开功能分支，加 `registry.json` 的 iagent 模块 + slack_notify 能力（reserved），加一份 `docs/iagent-slack.md` 说明文档。
2. 改动只动 Brain 仓库的功能分支，不改 main、不合并、不推，除非用户按 Brain 的独立审查流程批准具体 head SHA。
3. 新增 Slack Bot 权限（双向通信用，见 bidirectional-design.md）：channels:history、groups:history、app_mentions:read、im:history。加之前先报批，批了才在 Slack 里重装应用。
4. GitHub 仓库改动（见 github workflow 草稿）：先定仓库，批了才推 workflow 文件。
5. 不涉及付费服务；不涉及新仓库创建。

## 4. 不做的事
- 不把 Slack Token / Webhook URL 写进 Brain 公开库（Brain 是公开库，密钥绝不进）。
- 不把 iAgent 的任务 JSON、私人记录复制进 Brain 公开库。
- 不复制 Brain 的 runtime.py / contracts.py 代码到 iAgent（只按文档格式自己实现，避免许可证/版本漂移）。
- 不在 Brain 里加自动启动多 AI、自动合并等超出本次范围的功能。

## 5. 验收标准
- Brain 功能分支上：registry.json 能被 Brain 自身测试读到，新增模块不破坏原有测试（原有测试不跑 Brain 仓库的代码——本方案阶段只做文档+注册表草稿，测试在用户批准分支后、由另一执行者复核时跑）。
- iAgent 侧：任务创建 -> 运行 -> Slack 通知 -> 状态持久化 -> 模拟 VM 重启（只读任务文件）-> 恢复，端到端通过。
