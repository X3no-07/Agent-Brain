# 使用与维护

用户指定 Brain 或要求按本库规则检索、整理、保存时，读[操作协议](WORKFLOW.md)和[表格示例](templates/INDEX.md)。先确定目标仓库和分支。本库只保存通用规则，不收录用户的项目清单、私人资料、个人记忆或检索结果；个人内容一律去 Agent-Memory（私有），项目内容留在各自项目库。

整理项目时按[初始化模板](templates/SETUP.md)复用现有文件。修改本协议时同步 README、模板、校验器和测试，运行 `python3 -B -m unittest discover -s tests -v` 并实际校验一份完整检索样例，没跑的如实说明。
