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
