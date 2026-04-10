def build_prompt(abstract_text):
    return f"""
你是一名科研助手。请基于下面的论文摘要，完成以下任务：
1. 用中文写一段简洁总结
2. 给出 4 个关键词
3. 提出 2 个值得进一步研究的问题

请严格按照 JSON 格式返回：
{{
  "summary": "总结内容",
  "keywords": ["关键词1", "关键词2", "关键词3", "关键词4"],
  "questions": ["问题1", "问题2"]
}}

论文摘要如下：
{abstract_text}
""".strip()


def build_global_report_prompt(results):
    return f"""
你是一名科研综述助手。下面是多篇论文摘要的结构化分析结果，请完成以下任务：
1. 给出一段整体综述
2. 总结 5 个高频主题或关键词
3. 提出 3 个值得进一步关注的研究方向

请严格按照 JSON 格式返回：
{{
  "overall_summary": "整体综述",
  "top_themes": ["主题1", "主题2", "主题3", "主题4", "主题5"],
  "future_directions": ["方向1", "方向2", "方向3"]
}}

结构化分析结果如下：
{results}
""".strip()


def build_analysis_repair_prompt(broken_result):
    return f"""
你是一名科研助手。下面是一个格式不完全符合要求的结果，请你修正它。

要求：
1. 保留原结果的核心语义
2. 严格返回合法 JSON
3. 必须包含以下字段：
   - "summary"：字符串
   - "keywords"：长度为 4 的字符串列表
   - "questions"：长度为 2 的字符串列表
4. 不要添加代码块、解释或其他多余文本

待修正结果如下：
{broken_result}
""".strip()


def build_global_report_repair_prompt(broken_result):
    return f"""
你是一名科研综述助手。下面是一个格式不完全符合要求的全局综述结果，请你修正它。

要求：
1. 保留原结果的核心语义
2. 严格返回合法 JSON
3. 必须包含以下字段：
   - "overall_summary"：字符串
   - "top_themes"：长度为 5 的字符串列表
   - "future_directions"：长度为 3 的字符串列表
4. 不要添加代码块、解释或其他多余文本

待修正结果如下：
{broken_result}
""".strip()
