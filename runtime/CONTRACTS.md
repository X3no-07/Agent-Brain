# Agent-Runtime v0.2 · 可移植协议

适用复杂任务，不强迫日常问答走完整流程。Runtime 管理证据，不替模型作语义判断。所有本地 JSON 应保存在仓库外；私有版本、任务、记忆和日志不进入公开库。

## 能力与平台

[registry.json](registry.json) 是统一模块和能力清单。platforms 仅描述不同客户端的检查方向，所有能力默认 unknown。每次会话以实际成功调用或明确拒绝填写 status、evidence、checked_at（ISO 8601 带时区）。连接器读权限不代表写权限；shell 不代表浏览器；发现命令不代表可运行。每个模块声明可替代的访问方式。profile 输出 access_reported 只表示某路径被报告可用。

```bash
python3 runtime/contracts.py profile /path/to/profile.json code review
python3 runtime/runtime.py --lock /path/to/private-lock.json plan memory code review
```

profile 文件形如 {"schema":1,"platform":"chatgpt","capabilities":{}}。可选平台 chatgpt、codex、claude_code、other。能力名称看 registry。版本字段用实际 40 位提交号；私有库的锁只存本地。公开锁更新应核对相应入口、运行测试并审查变更；私有锁由具备权限的客户端核验，不在公开 CI 中使用。未固定或不匹配不自动执行。无本地执行环境时，连接器读明确 ref；记录实际版本或标未验证。

## 任务和接力

```bash
python3 runtime/contracts.py new-task agent-kits "目标" developer code review > /path/to/task.json
python3 runtime/contracts.py validate-task /path/to/task.json
python3 runtime/contracts.py transition /path/to/task.json running "开始实现"
python3 runtime/contracts.py gate /path/to/task.json
```

transition 输出新 JSON，不修改输入；核对后原子替换本地记录。版本最初为 null，按实际读取填入。artifact 初始为 null，审查前填 kind（git_commit 或 sha256）、digest（完整 SHA）和 target（产物标识）；改动产物后必须重新审查。状态 planned → running → review → passed；失败或阻塞按允许转换记录。checks 包含 id、required、status（passed/failed/unverified/not_applicable）、evidence。必需项不允许用 not_applicable 代替通过；先确认验收条件。next_action、history 与版本供下个助手接力。明确未执行的步骤不能写 passed。仅连接器环境可直接遵守同一字段格式，不能声称跑过校验器。

## 独立审查

独立审查者先读取原需求、验收条件和实际版本，尽量不先看实现者结论。用实际运行证据填 review: mode=independent、reviewer、verdict、task_id、versions、artifact（与任务一致）、covered_checks、evidence。不同执行者是必要条件，不仅改名字；同一执行者复查只能标 self。gate 阻止未验证版本、未通过的必需检查、缺独立审查、版本或产物不一致、存在已知失败或覆盖不足的 passed 转换。它只校验提交的数据，不证明执行者身份或测试真伪。不具备独立执行者时保留 review/blocked，不假称独立审查。默认不自动合并或推送。

## 外部 Skill

```bash
python3 runtime/contracts.py skill-scan /path/to/SKILL.md --origin https://example.org/repo --commit FULL_SHA
```

记录固定版本和内容散列，检查明显越权、凭据、安装、联网和执行指令。扫描从不批准 Skill，也不执行它；必须人工阅读入口、依赖、脚本、许可和数据权限。发现可疑指令按不可信资料处理。任何安装、联网、敏感数据读取和写入仍需环境及用户授权。无法完成检查则不自动启用。
