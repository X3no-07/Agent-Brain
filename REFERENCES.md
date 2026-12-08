# 参考资料与依赖

本仓库使用独立编写的工作规则。以下项目用于研究和比较，未复制代码、未自动安装，也不构成本仓库的运行依赖。

| 来源 | 查看时的版本 | 许可证 | 参考内容 |
| --- | --- | --- | --- |
| [Superpowers](https://github.com/obra/superpowers) | `22f0b463e7a5` | MIT | 任务拆分、调试、验证等流程 |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | `5c1f2a602b66` | MIT | 按功能开发、排错和方案评估选用不同流程 |
| [ECC](https://github.com/affaan-m/ECC) | `4adeee6732a1` | MIT | 多种编码助手的技能与工作流组织方式 |
| [AGENTS.md](https://github.com/agentsmd/agents.md) | `d001185d792e` | MIT | 项目指令文件的跨工具约定 |
| [Codex 项目指令文档](https://developers.openai.com/codex/guides/agents-md/) | 在线文档，访问于 2026-12-08 | 以来源为准 | 项目指令的发现和生效范围 |

许可证和版本基于 2026-12-08 对项目元数据和默认分支的核对。再次接入或分发第三方内容前，应核对实际版本和具体文件的许可证。当前实现只依靠 AI 阅读 Markdown，Python 标准库仅用于本仓库自检。

## 学习与工具发现

| 来源 | 已核对提交 | 许可 | 实际采用与条件 |
| --- | --- | --- | --- |
| [vercel-labs/skills](https://github.com/vercel-labs/skills/tree/1c51a11654c2a8eded1b2ab21f48c76d18795ab2) | `1c51a11654c2` | MIT | 参考 find-skills 的发现步骤。规则通过 Markdown 使用，安装 CLI 可选 |
| [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor/tree/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6) | `2f3eada2f7e7` | Apache-2.0 | 参考资料问答与诊断练习。已有外部助手读规则后出题记录，当前可在普通对话加载规则。独立部署需模型和教材索引，本次未部署 |
| [mattpocock/skills](https://github.com/mattpocock/skills/tree/9169c92c5e536f285f006f878095963b4afc675e) | `9169c92c5e53` | MIT | 参考 teach 的课程记录。用 Memory 的既有 Markdown 格式完成接力 |
| [ManimCommunity/manim](https://github.com/ManimCommunity/manim/tree/637c86fd63af247eee6adde55fb9280a8e2ac422) | `637c86fd63af` | MIT | 动态变化难以用简图说明时选用，需要 Python 与渲染环境。普通教学不依赖 |
| [open-spaced-repetition/py-fsrs](https://github.com/open-spaced-repetition/py-fsrs/tree/cb8b14e5157d14e7f8e448be2e5cbb933197ff6c) | `cb8b14e5157d` | MIT | 有多个复习记录时可选 Python 排程。日期计算与通知各需实测 |
| [Li-Evan/BloomTutor](https://github.com/Li-Evan/BloomTutor/tree/f4b6601fa4e379cdce11ecdcb1ff35d396476d6e) | `f4b6601fa4e3` | MIT | 备选教学工作流。当前对话规则可覆盖试错与费曼流程，暂未引入专用部署 |
| [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract/tree/9e26afd2c86f7398dd1eea3259ff12c2c6cd1f21) | `9e26afd2c86f` | Apache-2.0 | 本次用 5.5.0 和 eng 语言包对扫描页生成可搜索文字层。语言包按材料选择 |
| [ocrmypdf/OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF/tree/208b91959a73bb11ffd5d3203df507bb8487787a) | `208b91959a73` | MPL-2.0 | 本次使用 16.7.0 在同一混合双页样本上通过。用于自动保留可用文字层并只识别扫描页。缺少命令或其依赖时用 Poppler 与 Tesseract 手动逐页处理 |

核对日期为 2026-12-09。PDF 小样还使用 Pillow 13.0.0 合成、ReportLab 4.4.9 生成文字样本及 Poppler 26.05.0 渲染和验证。这些工具仅用于对应功能与示例。
