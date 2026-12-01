# 本地验证记录

- 7 项 CPU unittest 通过：容量公式、粘连 JSON、速度比较、归档哈希（含损坏拒绝）、聚合数据 schema、离线 Demo 结构、Skill 边界。
- 对真实最终私有证据包执行 `verify`：340 members / 339 inventory files / SHA256 全部通过；未验证未包含的模型权重二进制。
- `python heterotrain_explore.py budget`、`compare`、`metrics`、`events` 均通过。
- 浏览器 Demo 为离线 HTML/JS，不连接服务器；单元测试确认其不包含 HTTP 链接。
- 参考历史源码只读、非执行；没有 GPU 编译、训练或回归。
- 目标是两个独立 GitHub 仓库；本地会执行 Git init/add/commit/remote，但没有 push。详见发布报告。
