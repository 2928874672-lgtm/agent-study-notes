import json
from pathlib import Path


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"输入文件不存在，请检查路径是否正确: {path}") from exc


def save_json(data, path):
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def list_text_files(directory):
    input_dir = Path(directory)

    if not input_dir.exists():
        raise FileNotFoundError(f"输入目录不存在，请检查路径是否正确: {directory}")

    return sorted(input_dir.glob("*.txt"))
