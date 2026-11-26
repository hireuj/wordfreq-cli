"""词频统计 CLI 工具。"""

import argparse
import logging
import re
from collections import Counter
from pathlib import Path

EN_WORD = re.compile(r"[A-Za-z']+")
ZH_CHAR = re.compile(r"[\u4e00-\u9fff]")


def parse_args():
    parser = argparse.ArgumentParser(
        description="统计文本文件的词频，输出出现最多的词。"
    )
    parser.add_argument("--file", required=True, help="要统计的文本文件路径")
    parser.add_argument("--top", type=int, default=10, help="显示前 N 个（默认 10）")
    parser.add_argument(
        "--min-len", type=int, default=1, help="过滤长度小于 N 的词（默认 1）"
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    return parser.parse_args()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        logging.error("文件不存在：%s", path.resolve())
        raise SystemExit(1)


def tokenize(text: str, min_len: int) -> list[str]:
    words = EN_WORD.findall(text.lower()) + ZH_CHAR.findall(text)
    return [w for w in words if len(w) >= min_len]


def top_n(freq: Counter, n: int):
    return sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = parse_args()

    path = Path(args.file)
    text = read_text(path)
    words = tokenize(text, args.min_len)

    if not words:
        logging.warning("没有统计到任何词")
        return

    freq = Counter(words)
    logging.info("共 %d 个词，%d 个不同的词", len(words), len(freq))

    print(f"文件：{path.name}")
    print(f"总词数：{len(words)} ｜ 不同词：{len(freq)}\n")
    print(f"{'word':<12}count")
    for word, count in top_n(freq, args.top):
        print(f"{word:<12}{count}")


if __name__ == "__main__":
    main()
