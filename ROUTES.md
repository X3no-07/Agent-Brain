# 任务分配

先判断用户要求做什么，再选择手册。下表给出判断依据，复杂任务可以组合。先用同级目录的文件，或通过已授权的 GitHub 连接读取对应仓库。两个位置都不可读时，记录未读取并按下方方式继续。

| 能力库 | 何时读取 | 可读取的入口 | 缺失时 |
| --- | --- | --- | --- |
| Agent-DesignKit | 设计、改版、界面视觉、动效或视觉审查 | [SKILL.md](https://github.com/X3no-07/Agent-DesignKit/blob/main/SKILL.md)，再按需读该库的路由和设计原则 | 沿用项目设计规范，检查布局和状态，能运行则查看效果 |
| Agent-Memory | 任务依赖过去的项目决定、偏好或交接记录 | [PLAYBOOK.md](https://github.com/X3no-07/Agent-Memory/blob/main/PLAYBOOK.md)，再读取适用范围中的共享记录 | 查当前对话、项目文档和实际代码，不把猜测当成记忆 |
| Agent-Research | 需要外部查证、论文调研、资料对比或检验来源 | [PLAYBOOK.md](https://github.com/X3no-07/Agent-Research/blob/main/PLAYBOOK.md) | 用可用的搜索和原始资料核实，查不到就说明 |
| Agent-Code | 需要实现、调试、重构、脚本或测试 | [PLAYBOOK.md](https://github.com/X3no-07/Agent-Code/blob/main/PLAYBOOK.md) | 查看项目结构、定位相关代码并运行适当测试 |
| Agent-Review | 用户要求审查、验收，或结果需要对照需求验证 | [PLAYBOOK.md](https://github.com/X3no-07/Agent-Review/blob/main/PLAYBOOK.md) | 按原需求、实际结果和边界条件逐项检查 |
| Agent-Learn | 预习、看图讲课、零基础学习、费曼学习、作业辅导、考前冲刺、错题复盘或长期复习 | [agent-learn/SKILL.md](agent-learn/SKILL.md) 与本课程记录 | 沿用已确认需求，用短题、一次提示和学生复述推进。接力读取失败时用用户提供的记录继续 |

## 组合规则

- 修改现有网页的界面和代码时，通常使用 DesignKit 与 Code。若要求验收或改动需要验证，再用 Review。纯设计建议不必使用 Code。
- 查论文需要 Research。若同时需要修改实验代码，再用 Code。若还要验收实现，再用 Review。
- 接手已有项目且过去的决定会影响本次工作时，先尝试 Memory，再按任务选其他库。不要为了简单问答读取无关记忆。
- 排查项目错误通常使用 Code。涉及用户明确要求的验收或适合的回归检查时使用 Review。实际需要旧决策时才加 Memory。
- 明确要求只审查时使用 Review，根据审查内容选读其他手册，保持只读，除非用户同时要求修改。
- 简单翻译、计算、闲聊和用户明确给出的完整材料，可直接处理。确需外部核实时再选 Research。

这些是按任务语义作出的判断，不使用固定关键词决定结果。用户要求的范围、当前上下文和现有项目规则优先。记录选用原因即可，不强制向用户展示内部判断过程。

## 查找 Skill 和工具

1. 记下任务缺少的方法、数据或执行能力，以及必须通过的样例。
2. 优先核对现有技能、工具和权限。缺工作方法时查 [find-skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) 或维护者仓库。缺执行能力时查现有连接器、[MCP Registry](https://registry.modelcontextprotocol.io/) 和官方项目。
3. 以同一输入比较候选。核对输入格式、环境、权限、维护、许可证和运行成本。安装或连接前核对实际版本及其所需访问。
4. 运行最小有代表性的样例，记录采用或放弃的理由。区分已发现、可调用、样例通过和本任务实际使用。

## 无法访问时

DesignKit 和 Memory 当前是私有库，能否读取取决于当前助手和用户的授权。一个库打不开时继续其他可完成的步骤，在结果中说清楚缺少的手册与受影响部分。若完成目标确实依赖缺失内容，指出具体阻碍。

共享记录位于 Agent-Memory 私有仓库的 `records/global/` 和 `records/<项目范围>/`。选用 Memory 时按其手册读取最新记录、来源、替代关系和冲突提示。即使读到 Memory 手册，也要确认实际记录是否可读。写入需要用户授权和仓库权限，完成后确认云端结果。公开仓库里不要复制私人记录。
