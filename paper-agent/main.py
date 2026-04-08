import json
import os
from pathlib import Path

from openai import OpenAI

from config import BASE_URL, INPUT_DIR, MODEL_NAME, OUTPUT_DIR, SUMMARY_PATH
from prompts import build_prompt
from utils import list_text_files, read_text, save_json


def generate_mock_result():
    return {
        "summary": "这篇论文提出了一种面向科研文献处理的自动化方法，用于提升摘要理解与信息整理效率。",
        "keywords": ["科研文献", "自动化总结", "信息提取", "xxxx"],
        "questions": [
            "这种方法在不同学科论文上的泛化能力如何？",
            "如果加入外部知识库，摘要质量是否还能提升？",
        ],
    }


def clean_json_text(raw_output):
    cleaned = raw_output.strip()

    if cleaned.startswith("```json"):
        cleaned = cleaned.removeprefix("```json").strip()
    elif cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```").strip()

    if cleaned.endswith("```"):
        cleaned = cleaned.removesuffix("```").strip()

    return cleaned


def try_parse_json(raw_output):
    cleaned_output = clean_json_text(raw_output)
    return json.loads(cleaned_output)


def call_llm(prompt):
    api_key = os.environ.get("MOONSHOT_API_KEY")

    if not api_key:
        raise ValueError(
            "未检测到 MOONSHOT_API_KEY。请先在终端设置 API key，再运行程序。"
        )

    client = OpenAI(api_key=api_key, base_url=BASE_URL)

    print(f"\n正在调用模型: {MODEL_NAME}")
    print(f"Prompt 长度: {len(prompt)} 个字符")

    messages = [{"role": "user", "content": prompt}]

    for attempt in range(2):
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=1,
        )

        raw_output = response.choices[0].message.content
        print(f"\n第 {attempt + 1} 次模型原始输出：\n")
        print(raw_output)

        try:
            return try_parse_json(raw_output)
        except json.JSONDecodeError:
            if attempt == 0:
                print("\n返回结果不是合法 JSON，正在自动重试一次...")
                messages.append(
                    {
                        "role": "assistant",
                        "content": raw_output,
                    }
                )
                messages.append(
                    {
                        "role": "user",
                        "content": "请只返回合法 JSON，不要添加代码块、解释或其他多余文本。",
                    }
                )
            else:
                raise ValueError(
                    "模型连续两次都没有返回合法 JSON。请检查 prompt 或手动查看原始输出。"
                )


def process_single_file(input_path):
    abstract_text = read_text(input_path)
    prompt = build_prompt(abstract_text)

    print(f"\n正在处理文件: {input_path.name}")
    print("\nPrompt 预览：\n")
    print(prompt)
    print("\n正在生成结果...")

    result = call_llm(prompt)
    result["source_file"] = input_path.name

    output_path = Path(OUTPUT_DIR) / f"{input_path.stem}.json"
    save_json(result, output_path)
    print(f"单文件结果已保存到 {output_path}")

    return result


def main():
    input_files = list_text_files(INPUT_DIR)

    if not input_files:
        raise ValueError("输入目录里没有找到 .txt 文件，请先放入摘要文件。")

    all_results = []

    for input_path in input_files:
        result = process_single_file(input_path)
        all_results.append(result)

    save_json(all_results, SUMMARY_PATH)
    print(f"\n全部处理完成，汇总结果已保存到 {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
