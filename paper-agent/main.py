import json
import os
from datetime import datetime
from pathlib import Path

from openai import OpenAI

from config import (
    BASE_URL,
    INPUT_DIR,
    MODEL_NAME,
    OUTPUT_DIR,
    REPORT_PATH,
    RUN_STATS_PATH,
    SUMMARY_PATH,
)
from prompts import (
    build_analysis_repair_prompt,
    build_global_report_prompt,
    build_global_report_repair_prompt,
    build_prompt,
)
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


def is_string_list(value, expected_length):
    return (
        isinstance(value, list)
        and len(value) == expected_length
        and all(isinstance(item, str) for item in value)
    )


def validate_analysis_result(result):
    return (
        isinstance(result, dict)
        and isinstance(result.get("summary"), str)
        and is_string_list(result.get("keywords"), 4)
        and is_string_list(result.get("questions"), 2)
    )


def validate_global_report(result):
    return (
        isinstance(result, dict)
        and isinstance(result.get("overall_summary"), str)
        and is_string_list(result.get("top_themes"), 5)
        and is_string_list(result.get("future_directions"), 3)
    )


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


def repair_result(result, repair_prompt_builder, validator, result_name):
    if validator(result):
        return result

    print(f"\n{result_name} 结构不符合预期，正在尝试自动修复...")
    repair_prompt = repair_prompt_builder(
        json.dumps(result, ensure_ascii=False, indent=2)
    )
    repaired_result = call_llm(repair_prompt)

    if validator(repaired_result):
        print(f"{result_name} 已自动修复完成。")
        return repaired_result

    raise ValueError(f"{result_name} 修复后仍然不符合预期结构。")


def process_single_file(input_path):
    abstract_text = read_text(input_path)
    prompt = build_prompt(abstract_text)

    print(f"\n正在处理文件: {input_path.name}")
    print("\nPrompt 预览：\n")
    print(prompt)
    print("\n正在生成结果...")

    result = call_llm(prompt)
    result = repair_result(
        result,
        build_analysis_repair_prompt,
        validate_analysis_result,
        "单篇分析结果",
    )
    result["source_file"] = input_path.name

    output_path = Path(OUTPUT_DIR) / f"{input_path.stem}.json"
    save_json(result, output_path)
    print(f"单文件结果已保存到 {output_path}")

    return result


def generate_global_report(all_results):
    print("\n正在生成全局综述报告...")

    prompt = build_global_report_prompt(
        json.dumps(all_results, ensure_ascii=False, indent=2)
    )
    report = call_llm(prompt)
    report = repair_result(
        report,
        build_global_report_repair_prompt,
        validate_global_report,
        "全局综述结果",
    )
    save_json(report, REPORT_PATH)

    print(f"全局综述报告已保存到 {REPORT_PATH}")
    return report


def main():
    started_at = datetime.now()
    input_files = list_text_files(INPUT_DIR)

    if not input_files:
        raise ValueError("输入目录里没有找到 .txt 文件，请先放入摘要文件。")

    all_results = []
    failed_files = []
    global_report_generated = False

    for input_path in input_files:
        try:
            result = process_single_file(input_path)
            all_results.append(result)
        except Exception as exc:
            error_info = {
                "source_file": input_path.name,
                "error": str(exc),
            }
            failed_files.append(error_info)
            print(f"\n处理文件失败: {input_path.name}")
            print(f"错误信息: {exc}")

    save_json(all_results, SUMMARY_PATH)
    print(f"\n单篇结果汇总已保存到 {SUMMARY_PATH}")

    if failed_files:
        failed_path = Path(OUTPUT_DIR) / "failed_files.json"
        save_json(failed_files, failed_path)
        print(f"失败文件信息已保存到 {failed_path}")

    if all_results:
        generate_global_report(all_results)
        global_report_generated = True
    else:
        print("\n没有成功处理的文件，因此跳过全局综述生成。")

    finished_at = datetime.now()
    run_stats = {
        "started_at": started_at.isoformat(timespec="seconds"),
        "finished_at": finished_at.isoformat(timespec="seconds"),
        "duration_seconds": round((finished_at - started_at).total_seconds(), 2),
        "total_files": len(input_files),
        "successful_files": len(all_results),
        "failed_files": len(failed_files),
        "global_report_generated": global_report_generated,
    }
    save_json(run_stats, RUN_STATS_PATH)

    print(f"运行统计已保存到 {RUN_STATS_PATH}")
    print(
        f"本次共处理 {len(input_files)} 篇，成功 {len(all_results)} 篇，失败 {len(failed_files)} 篇。"
    )
    print("\n全部处理完成。")


if __name__ == "__main__":
    main()
