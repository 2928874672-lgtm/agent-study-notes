# paper-agent

这是一个面向初学者的最小 Agent 项目。

当前版本已经接入 Kimi API，完成的闭环是：

1. 读取 `data/inputs/` 里的多个摘要文件
2. 为每篇摘要构造 Prompt
3. 调用 Kimi 生成结构化结果
4. 保存单篇结果到 `data/outputs/`
5. 保存单篇结果汇总到 `data/summary.json`
6. 基于所有单篇结果生成全局综述报告
7. 保存全局综述到 `data/global_report.json`
8. 如果结果结构不符合预期，自动尝试修复一次
9. 保存本次运行统计到 `data/run_stats.json`

## 当前文件结构

- `main.py`：主流程入口
- `prompts.py`：Prompt 模板
- `utils.py`：工具函数
- `config.py`：配置项
- `data/inputs/`：输入摘要目录
- `data/outputs/`：单篇输出目录
- `data/summary.json`：汇总结果
- `data/global_report.json`：全局综述报告
- `data/run_stats.json`：运行统计

## 运行方式

先创建并激活虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

设置 Kimi API key：

```bash
export MOONSHOT_API_KEY="你的_api_key"
```

然后运行项目：

```bash
python main.py
```

如果当前还没有激活虚拟环境，也可以用：

```bash
python3 main.py
```

## 当前学习重点

- 看懂 `main.py` 的主流程
- 理解 `prompts.py` 如何组织提示词
- 理解 `utils.py` 的文件读取和 JSON 保存
- 理解 `call_llm()` 如何调用模型并解析 JSON
- 理解如何批量处理多个文件
- 理解两阶段工作流：单篇分析 -> 全局综述
- 理解结果校验与自动修复
- 理解轻量日志和运行统计
- 学会检查 `data/outputs/`、`data/summary.json`、`data/global_report.json` 和 `data/run_stats.json`

## 下一步计划

下一步可以继续扩展：

- 增强错误处理
- 调整 Prompt 提升输出稳定性
- 增强单文件失败时的容错能力
- 继续向更完整的 Agent workflow 升级
