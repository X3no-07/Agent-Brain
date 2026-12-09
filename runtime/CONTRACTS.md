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
python3 runtime/contracts.py merge-tasks /path/to/task-a.json /path/to/task-b.json
```

transition 输出新 JSON，不修改输入；核对后用 `save_task_atomic` 原子替换本地记录（同目录临时文件、fsync、os.replace，失败不留半写文件）。同一任务出现两条记录且版本或产物不一致时，用 `check_version_conflict` 检查：同一 task_id 下 versions 或 artifact 任一不同即报冲突，不删除、不合并、不静默取舍；不同 task_id 但除 task_id 与 updated_at 外内容完全相同只记为疑似重复，由人工决定。版本最初为 null，按实际读取填入。artifact 初始为 null，审查前填 kind（git_commit 或 sha256）、digest（完整 SHA）和 target（产物标识）；改动产物后必须重新审查。状态 planned → running → review → passed；失败或阻塞按允许转换记录。checks 包含 id、required、status（passed/failed/unverified/not_applicable）、evidence。必需项不允许用 not_applicable 代替通过；先确认验收条件。next_action、history 与版本供下个助手接力。明确未执行的步骤不能写 passed。仅连接器环境可直接遵守同一字段格式，不能声称跑过校验器。任务 JSON 只接受已知顶层字段，未知字段会被校验拒绝（拼写错误不会被静默忽略）。同一任务出现两条重复记录时，用 `merge-tasks` 合并：仅当两条记录的 scope、goal、implementer、modules、versions、artifact、review 一致、且合并后的 history 仍是一条有效状态链时才合并；state 与 next_action 取较晚一条记录的值；字段不一致或 history 分叉时拒绝合并，两条记录都保留。

## 独立审查

独立审查者先读取原需求、验收条件和实际版本，尽量不先看实现者结论。用实际运行证据填 review: mode=independent、reviewer、verdict、task_id、versions、artifact（与任务一致）、covered_checks、evidence。不同执行者是必要条件，不仅改名字；同一执行者复查只能标 self。gate 阻止未验证版本、未通过的必需检查、缺独立审查、版本或产物不一致、存在已知失败或覆盖不足的 passed 转换。它只校验提交的数据，不证明执行者身份或测试真伪。不具备独立执行者时保留 review/blocked，不假称独立审查。默认不自动合并或推送。

用户批准用 `validate_approval` 绑定到任务、批准的 head SHA 与产物摘要：批准须含 approver、approved_head_sha、task_id、artifact 摘要、versions 五项，逐项与任务比对，任一不符即拒绝。调用时必须传入实际当前 head SHA；不传 head_sha（或传入非法 SHA）时校验不完整，直接拒绝，绝不能视为已完成合并授权检查。approver 只是自填名字，不是身份认证，绝不能把它当成“谁批准的”证据；这里的程序字段校验也不是真实身份认证。批准只对所列的精确 head SHA 与产物摘要有效，head 或产物一变批准即失效，须重新审查。

## 外部 Skill

```bash
python3 runtime/contracts.py skill-scan /path/to/SKILL.md --origin https://example.org/repo --commit FULL_SHA
```

记录固定版本和内容散列，检查明显越权、凭据、安装、联网和执行指令（含 Python 的 os.system、subprocess、__import__ 及跨行管道到 shell 的写法）。扫描从不批准 Skill，也不执行它；必须人工阅读入口、依赖、脚本、许可和数据权限。发现可疑指令按不可信资料处理。任何安装、联网、敏感数据读取和写入仍需环境及用户授权。无法完成检查则不自动启用。文件不是有效 UTF-8 文本时返回 unreadable 状态、退出码 2，须人工检查后才决定。

扫描是启发式扫描，不是安全沙箱，不追求穷尽所有危险命令。已覆盖的范围：上面列出的越权、凭据、安装、联网、执行指令、Python 常见执行入口与跨行管道。已知不覆盖的范围：编码混淆（如 base64 或 Unicode 混淆隐藏的命令）、动态拼接后再执行的命令、依赖项内部的行为、多文件协同构成的危险操作。扫描无发现不等于安全，只表示这一文件里没看到已知的危险写法。
