# 校验与测试

在本库运行，输入为 UTF-8 Markdown。模式有 lookup、full、resource、suggest、compare、save。

```sh
python -B scripts/check_response.py full < response.md
python -B scripts/check_response.py save --approved 1 2 < receipt.md
python -B -m unittest discover -s tests -v
```

接入方仅转发退出码为 0 的标准输出。缺表、列错、空值、重复建议、批准编号不一致等会被拦截。旧版 --latest 已移除。无执行接入的聊天客户端无法被脚本强制拦截。仓库配置示例仅供调用方指定目标，不存凭据。
