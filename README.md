# keran · 多项目工作区

[提交任务](https://github.com/cnkeran/keran/issues/new/choose) · [进行中的任务](https://github.com/cnkeran/keran/issues) · [优先处理](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Apriority%3Ahigh) · [等待解决](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Astatus%3Ablocked)

按**主要交付物**选择一个目录。一个项目可以对应多个任务，后续改动放回同一目录。

| 分类 | 适用场景 | 任务 |
| --- | --- | --- |
| [应用](projects/apps/) | 网站、服务、客户端 | [查看](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Aarea%3Aapps) |
| [自动化](projects/automation/) | 文件处理、定时任务、系统集成 | [查看](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Aarea%3Aautomation) |
| [数据](projects/data/) | 数据清洗、分析、可视化 | [查看](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Aarea%3Adata) |
| [研究与内容](projects/research/) | 调研报告、指南、内容创作 | [查看](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Aarea%3Aresearch) |
| [共享资源](shared/) | 跨项目模板、组件和工具 | [查看](https://github.com/cnkeran/keran/issues?q=is%3Aopen+label%3Aarea%3Ashared) |

## 已有项目

[网络热词档案馆](projects/apps/hotwords/) · [在线使用](https://cnkeran.github.io/keran/) · [下载离线版](https://github.com/cnkeran/keran/raw/refs/heads/gh-pages/index.html)

## 从任务到交付

1. 在对话中说明目标、输入和验收要求。需要长期跟踪的公开任务可使用 GitHub Issue，添加一个 `area:*` 标签。紧急任务加 `priority:high`，受阻时加 `status:blocked` 并记录解除条件。
2. 先查看已有项目。只在需要独立交付时新建目录，例如下方的月报分析。每个项目自行管理依赖、测试和文档。
3. 按项目说明验证结果。提交 PR 时写明验证证据、未覆盖情况和关联任务。用 `Closes #编号` 在合并后关闭相应 Issue。

在仓库根目录运行，使用 Python 3.10+，无需安装第三方包。

```sh
python3 tools/workspace.py list
python3 tools/workspace.py new data monthly-report --title '月报分析'
python3 tools/workspace.py check
python3 -m unittest discover -s tools
```

**公开仓库**。仅提交可公开的代码、文档和脱敏样例。不要在 Issue、PR、日志或提交中放入个人资料、客户文件、真实凭据或私有数据。临时输入可放在本地 `private/`，生成文件可放在 `output/`，两者均被 Git 忽略。忽略规则不能加密文件，也不能保护已跟踪的内容。私密项目应使用单独的私有仓库和受控存储。
