# 校验与测试

在本库运行，输入为 UTF-8 Markdown。模式有 lookup、full、resource、suggest、compare、save、picks、table。

```sh
python3 -B scripts/check_response.py full < response.md
python3 -B scripts/check_response.py save --approved 1 2 < receipt.md
python3 -B scripts/check_response.py table --columns 项目,当前进度 < projects.md
python3 -B -m unittest discover -s tests -v
```

接入方仅转发退出码为 0 的标准输出。缺表、缺列、缺字段、空值、重复编号、批准编号不一致会被拦截；空值须如实标注未验证/无权限/未找到/暂无/不适用。picks 模式允许 0 条（只有表头）。无执行接入的聊天客户端无法被脚本强制拦截，须逐列自检并说明未运行。

## 结构维护

[结构维护模板](templates/brain-structure.yml)原样安装到普通项目库、课程库默认分支的 `.github/workflows/brain-structure.yml`。它用仓库运行时令牌读取根目录与 docs 的 Git 树，不检出项目、不执行项目中的脚本；仅在缺标准入口时补齐，不覆盖已有正文，不推断项目进度，不向 Agent-Memory 写入。Agent-Brain 与 Agent-Memory 不安装。执行需要 GitHub Actions 可用，且仓库策略允许内置令牌写入内容；请在默认分支的 Actions 日志中确认运行结果。
