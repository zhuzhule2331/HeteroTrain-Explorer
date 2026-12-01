# HeteroTrain Explorer

**面向分布式 LLM 训练的证据驱动 AI Infra 工具包。**

本仓库来自 TianBao 双 RTX 3090 异构训练研究，提供容量规划、性能归因、分布式事件解析、证据归档校验和 Agent Skill。所有工具都在本地 CPU 运行，不需要 GPU、模型权重或网络。

## 可以做什么

| 工具 | 用途 |
|---|---|
| 容量探索 | 训练态与推理 KV Cache 的静态 CPU/GPU 账本 |
| Benchmark 对照 | 同工作量下的加速比与延迟下降 |
| 事件检查 | 双 rank/step 覆盖与拼接 JSON 日志解析 |
| 证据校验 | 私有归档的只读 inventory、大小和 SHA256 检查 |
| Agent Skill | 证据优先的诊断、分析和 claim 审查 |
| 浏览器 Demo | 离线交互式容量和已记录指标探索 |

## 研究证据

| 观察 | 范围 |
|---|---|
| 2,516 步 | 8.19B 语言骨干；最大真实序列 7,939 tokens |
| 141.65 → 265.39 input tok/s | 历史固定样本 8K ABBA；不是真实语料端到端加速 |
| 32K 训练容量 | 合成单步，重置 BF16 AdamW，Activation Offload |
| 40K 推理容量 | 合成 BF16 分层 KV Cache，8 个 decode 步 |
| 1.915× 评测加速 | 189 个短文本，DP1→DP2；189/189 答案一致，NLL 和差 0 |

真实长语料实验在 PREFLIGHT 终止；不宣称 32K/40K 真实训练完成，不宣称生产模型晋升。详见 [`references/FACTS.md`](references/FACTS.md) 和 [`data/recorded_metrics.json`](data/recorded_metrics.json)。

## 快速开始

### v0.2 一键启动研究工作台

```bash
python launch_demo.py
```

自动寻找空闲本机端口、输出可点击网址，并尝试打开默认浏览器。WSL 自动打开失败时直接点击输出网址，按 Ctrl+C 退出。可选 `--no-browser`、`--port 0`（系统分配）、`--port 9000`（指定端口）。

新版工作台包含训练状态逐项账本、KV Cache、DP/FSDP/TP/PP/CP 通信估算、异构优化器重叠、性能统计、多 Rank 日志、本机证据校验和项目案例。新增通信/调度公式仅是教学模型，并非原项目实际实现或新 GPU 实测。原 CLI 保持兼容。网页证据校验需要本机启动器，其他工具仍可直接打开 HTML 使用。详见 [v0.2 使用说明](docs/EXPLORER_V02.md)。

### 原 CLI（兼容）


Python 3.10+，只用标准库。

```bash
python heterotrain_explore.py budget
python heterotrain_explore.py budget --resident 964732160 --no-master --context 32768
python heterotrain_explore.py compare 216.85394798405468 113.24716718296986
python heterotrain_explore.py events examples/interleaved_demo.log
python heterotrain_explore.py metrics
python -m unittest discover -s tests -v
```

直接用浏览器打开 [`demo/index.html`](demo/index.html)，不需要服务器或网络。私有归档校验：

```bash
python heterotrain_explore.py verify /path/to/private.tar.gz
```

校验只覆盖归档内 inventory 的字节和哈希，不验证未包含的模型权重。

## Agent Skill

[`skills/heterotrain-explorer/SKILL.md`](skills/heterotrain-explorer/SKILL.md) 定义证据优先的工作流。它不授权 GPU 执行、服务器访问或发布操作。证据包应留在仓库之外。

## 边界

静态预算不含激活、通信缓冲、allocator 和 CUDA context；allocated/reserved 不等于物理驻留；事件覆盖不等于训练成功。工具不会 launch、resume、kill 或 publish 训练任务，也不是可移植训练引擎。

训练系统源码、历史参考源和训练文档在独立仓库 [TianBao-HeteroTrain](https://github.com/zhuzhule2331/TianBao-HeteroTrain)。本仓库不复制私有源码、模型权重、原始日志、prompt、token 数组或语料。

## 许可证

原创代码和文档使用 Non-Commercial Research and Portfolio License（`LicenseRef-NC-Research-1.0`）；第三方组件保持各自条款。详见 `LICENSE` 与 `NOTICE`。
