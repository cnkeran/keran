# 工作区约定

- 默认使用中文沟通。先看根目录 README 和目标项目说明，检查 Git 状态，保留已有改动。
- 云任务已有隔离环境，使用现有检出。只有用户明确要求时才创建 Git worktree。
- 用 `python3 tools/workspace.py list` 查找项目。复用已有项目，新项目按主要交付物分类。将依赖和锁文件保留在项目内，避免影响其他项目。
- 仓库公开。不要把敏感输入、密钥、含隐私的日志或未授权的交付物写入 GitHub。公开发布、外部发送或创建 Issue 前确认任务授权范围。
- 验证实际交付物，记录运行方法和测试结果。改动工作区工具后执行 `python3 -m unittest discover -s tools`，提交前检查 `python3 tools/workspace.py check` 和暂存差异。结构检查不能替代项目测试。
