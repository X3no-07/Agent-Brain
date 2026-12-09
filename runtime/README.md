# Agent-Runtime v0.2

Brain 负责理解任务和选择模块；Runtime 负责将已选择的模块与本地工具、实际仓库版本、执行许可和测试结果对应。不是新的 AI 模型，也不是自动启动多个 AI 的框架。

## 使用方式

需要 Python 3.10+；本地版本检查需要 Git。将已有授权的仓库放在同一父目录，目录名与 registry.json 一致。不自动克隆、安装、联网、申请权限或推送。

```bash
python3 runtime/runtime.py doctor
python3 runtime/runtime.py --root /path/to/repos plan memory code review
python3 runtime/runtime.py --root /path/to/repos run-check code --approve-local-execution
```

doctor 只探测本机命令是否存在；连接器权限、浏览器实际可用性需要真实检查。plan 接受 Brain 已选择的模块，不根据关键词自行推断任务。检查入口、origin、工作区、提交 SHA；仅 ready 表示本地干净副本与指定版本匹配，不代表模块能力或远端权限已验证。plan 任一模块不是 ready 时退出码为 1（须读 JSON 看各模块状态，不能只凭退出码 0 判定就绪）。

公开模块的基准版本见 [registry.json](registry.json)。Brain、Learn（同仓库）和私有库默认不固定。registry.json 里 status 为 reserved 的能力只是名称预留，未接入任何核验逻辑，不得当成可用能力；profile 报告里永远不会出现 reserved 能力。需要运行检查时，在仓库外建立本地 JSON 锁，键为模块名、值为你核对的完整 40 位 commit SHA；使用 --lock /path/to/local-lock.json。禁止把私有提交信息、凭据、记忆内容和锁上传至公开 Brain。更新锁须重新核验入口与相关回归。

run-check 只运行登记的 unittest 测试入口（Brain、Memory、Code），不运行来自文档的任意命令；必须显式允许执行且版本检查通过。测试代码本身仍可能访问本机或联网，须仅对可信仓库授权；此工具不是安全沙箱。执行结果用真实退出码判定，超时和未执行分别标记。没有测试入口的模块采用人工或平台工具验收。

## 日志与状态

默认保存至 ~/.agent-runtime/events，每个事件独立 JSON 文件；包含唯一事件标识 event_id（与文件同名，可追溯）、任务 ID、模块、时间、状态以及必要的退出码或原因。planned → running → passed/failed；缺条件时 blocked。日志不保存原始提示、文件内容、环境变量、令牌或测试输出。控制台测试输出仍可能包含项目数据；不要直接上传。日志不自动同步，不代表完整的项目任务状态。

## 仅 GitHub 连接器的环境

按 Brain 路由读取对应文件，实际核对连接器读写权限与可用工具；无法运行本地 Runtime 时标记 manual/未运行。不要宣称完成了本地检查、独立审查或测试。对写入仍使用当前用户授权。简单任务直接回答，无需 Runtime。

## 验收

在 Agent-Brain 根目录运行 `python3 -m unittest discover -s tests -v`。Runtime 的自动测试覆盖锁格式、缺失模块、版本与脏工作区判定、审批阻断及测试退出码传播。真实多平台连接器、私有库访问与独立 AI 调度不在当前版本自动化范围内。

## 可移植协议

见 [CONTRACTS.md](CONTRACTS.md)：实际能力声明、平台适配、统一任务状态和交接、独立审查准入及外部 Skill 风险扫描。它们不自动赋予工具权限。
