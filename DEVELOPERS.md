# 校验与测试

在本库运行，输入为 UTF-8 Markdown。模式有 lookup、full、resource、suggest、compare、save。

```sh
python -B scripts/check_response.py full < response.md
python -B scripts/check_response.py save --approved 1 2 < receipt.md
python -B -m unittest discover -s tests -v
```

接入方仅转发退出码为 0 的标准输出。缺表、列错、空值、重复建议、批准编号不一致等会被拦截。旧版 --latest 已移除。无执行接入的聊天客户端无法被脚本强制拦截。仓库配置示例仅供调用方指定目标，不存凭据。

## 结构维护测试

同一条 unittest 命令会加载 [Brain structure](templates/brain-structure.yml) 中的 Python 段，使用模拟的 Git 数据接口测试补缺、冲突、并发与重复运行。回复校验与结构维护互相独立。

工作流用本仓库运行时令牌读取根目录与 docs 的 Git 树，不检出项目，不执行项目中的脚本。仅在缺项时以上次读取的提交为父提交，合并为一个补缺提交。写前重新核对分支，禁止强推，写后回读。请在默认分支的 Actions 日志中确认运行结果。执行需要 GitHub Actions 可用，且仓库策略允许内置令牌写入内容。
