# Agent-Brain

为 AI 助手提供任务判断、能力库选择和验收流程。根据任务需要，按需读取设计、记忆、研究、编程和审查手册。

## 使用

让可以访问这些 GitHub 仓库或本地副本的 AI 执行下面的指令，再说明任务。

> 读取 X3no-07/Agent-Brain。

助手先读 [PLAYBOOK.md](PLAYBOOK.md) 和 [ROUTES.md](ROUTES.md)。有具体项目任务时，从私有项目索引识别项目、读取档案和相关记忆，再按任务选择专业流程。如果只是加载规则，确认已加载并等待任务。直接在同一句话里加上任务也可以。

如果希望在某个项目的后续会话里自动使用，将这段话加入该项目已有的 `AGENTS.md`。其他助手可通过其支持的项目指令文件，或在对话中直接给出这段话。以助手自身的指令加载方式为准。

AI 需要能访问所引用的文件。Agent-DesignKit 和 Agent-Memory 目前是私有仓库，需要相应读取权限。Agent-Memory 已在私有仓库中设置共享记录，每个助手需单独具备所需权限。看不到手册或记录时，AI 会说明缺少哪一部分，并依据已有能力继续处理。第三方工具需要单独配置。

个人 Skill 的位置由私有 [Agent-Memory Skill 索引](https://github.com/X3no-07/Agent-Memory/blob/main/skills/INDEX.md)登记。需要 Skill 的任务从索引查找并读取实际文件。用户明确要求保存的 Skill 放入 Agent-Memory，AI 新发现的可复用流程先询问是否保存。

## 文件

- [Agent-Runtime](runtime/README.md) 提供本地工具检测、版本核验、已授权的测试调用与执行日志；连接器环境可按文档降级。

- [PLAYBOOK.md](PLAYBOOK.md) 包含从理解任务到交付的执行流程。
- [ROUTES.md](ROUTES.md) 列出何时读取哪本手册，以及访问失败时的做法。
- [MEMORY-PROTOCOL.md](MEMORY-PROTOCOL.md) 说明项目档案读取、任务结束回写和核对。
- [TOOL-SELECTION.md](TOOL-SELECTION.md) 规定成熟工具、Skill 和工作流的选择。
- [DELIVERY.md](DELIVERY.md) 规定验收和交付报告。
- [双 AI 独立审查工作流](workflows/independent-review.md) 自动生成给另一 AI 的审查指令，并在用户批准后合并。
- [WORKFLOWS.md](WORKFLOWS.md) 给出修改代码、扫描 PDF、排查故障、研究实验、方案评审和接力的通用流程。
- [Agent-Learn](agent-learn/SKILL.md) 提供试错、费曼复述、独立变式与课后回测。
- [CHECK.md](CHECK.md) 提供可复用的路由验收案例。
- [TEMPLATE.md](TEMPLATE.md) 是复杂任务的可选记录模板。
- [REFERENCES.md](REFERENCES.md) 记录参考项目和依赖情况。

## 示例

> 使用 Agent-Brain，帮我修复项目中的路线错误，实际验证结果。

AI 会根据具体上下文判断是否需要项目记忆，再读取编程手册，完成后进行适合该改动的验证。需要视觉调整或查证资料时，再读取相应手册。

### 开始学习或继续上次进度

> 读 Agent-Brain 的 agent-learn/SKILL.md，按试错和费曼流程带我学离散数学的握手定理。

能访问 GitHub 的 Codex、Claude Code 等可读取仓库中的文件。网页或移动端助手也可通过明确链接或上传的 Markdown 加载。换 AI 时把课程范围和私有 Agent-Memory 的读取权限一并提供。无法读取私库时粘贴学习接力正文。云端保存需要该连接的写入权限，并沿用用户对项目记忆维护的授权和当次约束。

## 验证

运行 `python3 -m unittest discover -s tests -v` 检查案例、路由清单与项目内链接。测试使用 Python 标准库。自然语言路由还需要按 CHECK.md 对 AI 进行实际演练，当前记录见 [测试记录](tests/RESULTS.md)。
